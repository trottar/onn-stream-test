package privyoverlay

import (
	"context"
	"io"
	"net"
	"net/netip"
	"regexp"
	"sync"
	"sync/atomic"
	"time"
)

// The loopback forwarders (design §2): today's Kotlin sockets stay as they are; only the host they dial
// changes, to loopback, when the in-app overlay is chosen.
//
//   ForwardIn(port):       overlay <node>:port  ->  127.0.0.1:port   (the hub's video / audio datagrams)
//                          and back: what the app's socket sends to the forwarder goes to the last overlay sender.
//   ForwardTCPOut(port, local):  127.0.0.1:local -> <hub>:port  (the app's control and media calls: HTTP over TCP)
//   ForwardUDPOut(port, local):  127.0.0.1:local -> <hub>:port  (the pad's datagrams; the hub's answers back)
//   local = 0: any free loopback port (returned). The app passes the hub's own port number, so its URLs keep
//   their ports and only the host changes to 127.0.0.1.

const maxDatagram = 65535

type forwarder interface{ close() }

type closers struct {
	once sync.Once
	cs   []io.Closer
	done chan struct{}
}

func newClosers(cs ...io.Closer) *closers { return &closers{cs: cs, done: make(chan struct{})} }

func (c *closers) close() {
	c.once.Do(func() {
		close(c.done)
		for _, x := range c.cs {
			_ = x.Close()
		}
	})
}

func (n *Node) addForwarder(f forwarder) error {
	n.mu.Lock()
	defer n.mu.Unlock()
	if !n.started {
		f.close()
		return ErrNotStarted
	}
	n.fwds = append(n.fwds, f)
	return nil
}

func validPort(p int) bool { return p > 0 && p < 65536 }

var loopback4 = netip.MustParseAddr("127.0.0.1")

// ForwardIn listens on the node's overlay address at port and hands each datagram to the app's socket at
// 127.0.0.1:port. A datagram the app sends back to the forwarder's loopback socket goes to the last overlay
// sender. Needs the node started (the hub need not be found yet).
func (n *Node) ForwardIn(port int) error {
	if !validPort(port) {
		return ErrBadArgument
	}
	n.mu.Lock()
	be := n.be
	n.mu.Unlock()
	if be == nil {
		return ErrNotStarted
	}
	ov, err := be.listenPacket(port)
	if err != nil {
		return scrub(err)
	}
	lo, err := net.ListenUDP("udp4", &net.UDPAddr{IP: net.IPv4(127, 0, 0, 1)})
	if err != nil {
		_ = ov.Close()
		return scrub(err)
	}
	app := net.UDPAddrFromAddrPort(netip.AddrPortFrom(loopback4, uint16(port)))
	c := newClosers(ov, lo)
	var last atomic.Pointer[net.Addr]
	go func() { // overlay -> app
		buf := make([]byte, maxDatagram)
		for {
			k, from, err := ov.ReadFrom(buf)
			if err != nil {
				c.close()
				return
			}
			last.Store(&from)
			if _, err := lo.WriteToUDP(buf[:k], app); err != nil {
				n.drops.Add(1)
				continue
			}
			n.pktIn.Add(1)
			n.bytesIn.Add(uint64(k))
		}
	}()
	go func() { // app -> last overlay sender
		buf := make([]byte, maxDatagram)
		for {
			k, _, err := lo.ReadFromUDP(buf)
			if err != nil {
				c.close()
				return
			}
			to := last.Load()
			if to == nil {
				n.drops.Add(1)
				continue
			}
			if _, err := ov.WriteTo(buf[:k], *to); err != nil {
				n.drops.Add(1)
				continue
			}
			n.pktOut.Add(1)
			n.bytesOut.Add(uint64(k))
		}
	}()
	return n.addForwarder(c)
}

// ForwardTCPOut listens on a loopback port and joins each connection to the hub's port through the node.
// Returns the loopback port. Needs WaitUp to have found the hub.
func (n *Node) ForwardTCPOut(hubPort, localPort int) (int, error) {
	if !validPort(hubPort) || (localPort != 0 && !validPort(localPort)) {
		return 0, ErrBadArgument
	}
	be, hubIP, err := n.hub()
	if err != nil {
		return 0, err
	}
	ln, err := net.ListenTCP("tcp4", &net.TCPAddr{IP: net.IPv4(127, 0, 0, 1), Port: localPort})
	if err != nil {
		return 0, scrub(err)
	}
	target := netip.AddrPortFrom(hubIP, uint16(hubPort)).String()
	c := newClosers(ln)
	var mu sync.Mutex
	conns := map[net.Conn]struct{}{}
	c.cs = append(c.cs, closerFunc(func() error {
		mu.Lock()
		defer mu.Unlock()
		for x := range conns {
			_ = x.Close()
		}
		return nil
	}))
	go func() {
		for {
			a, err := ln.Accept()
			if err != nil {
				c.close()
				return
			}
			go func() {
				ctx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
				b, err := be.dial(ctx, "tcp", target)
				cancel()
				if err != nil {
					n.drops.Add(1)
					_ = a.Close()
					return
				}
				mu.Lock()
				select {
				case <-c.done:
					mu.Unlock()
					_ = a.Close()
					_ = b.Close()
					return
				default:
				}
				conns[a], conns[b] = struct{}{}, struct{}{}
				mu.Unlock()
				var wg sync.WaitGroup
				wg.Add(2)
				pipe := func(dst, src net.Conn, ctr *atomic.Uint64) {
					defer wg.Done()
					k, _ := io.Copy(dst, src)
					ctr.Add(uint64(k))
					if cw, ok := dst.(interface{ CloseWrite() error }); ok {
						_ = cw.CloseWrite()
					} else {
						_ = dst.Close()
					}
				}
				go pipe(b, a, &n.bytesOut)
				go pipe(a, b, &n.bytesIn)
				wg.Wait()
				_ = a.Close()
				_ = b.Close()
				mu.Lock()
				delete(conns, a)
				delete(conns, b)
				mu.Unlock()
			}()
		}
	}()
	if err := n.addForwarder(c); err != nil {
		return 0, err
	}
	return ln.Addr().(*net.TCPAddr).Port, nil
}

// ForwardUDPOut listens on a loopback port; each datagram from the app goes to the hub's port through the
// node, from one overlay socket, and the hub's answers come back to the app's last loopback sender.
// Returns the loopback port. Needs WaitUp to have found the hub.
func (n *Node) ForwardUDPOut(hubPort, localPort int) (int, error) {
	if !validPort(hubPort) || (localPort != 0 && !validPort(localPort)) {
		return 0, ErrBadArgument
	}
	be, hubIP, err := n.hub()
	if err != nil {
		return 0, err
	}
	ov, err := be.listenPacket(0)
	if err != nil {
		return 0, scrub(err)
	}
	lo, err := net.ListenUDP("udp4", &net.UDPAddr{IP: net.IPv4(127, 0, 0, 1), Port: localPort})
	if err != nil {
		_ = ov.Close()
		return 0, scrub(err)
	}
	hub := net.UDPAddrFromAddrPort(netip.AddrPortFrom(hubIP, uint16(hubPort)))
	c := newClosers(ov, lo)
	var app atomic.Pointer[net.UDPAddr]
	go func() { // app -> hub
		buf := make([]byte, maxDatagram)
		for {
			k, from, err := lo.ReadFromUDP(buf)
			if err != nil {
				c.close()
				return
			}
			app.Store(from)
			if _, err := ov.WriteTo(buf[:k], hub); err != nil {
				n.drops.Add(1)
				continue
			}
			n.pktOut.Add(1)
			n.bytesOut.Add(uint64(k))
		}
	}()
	go func() { // hub -> app
		buf := make([]byte, maxDatagram)
		for {
			k, from, err := ov.ReadFrom(buf)
			if err != nil {
				c.close()
				return
			}
			if !sameAddr(from, hub) {
				n.drops.Add(1) // only the hub's answers come back
				continue
			}
			to := app.Load()
			if to == nil {
				n.drops.Add(1)
				continue
			}
			if _, err := lo.WriteToUDP(buf[:k], to); err != nil {
				n.drops.Add(1)
				continue
			}
			n.pktIn.Add(1)
			n.bytesIn.Add(uint64(k))
		}
	}()
	if err := n.addForwarder(c); err != nil {
		return 0, err
	}
	return lo.LocalAddr().(*net.UDPAddr).Port, nil
}

func sameAddr(a net.Addr, b *net.UDPAddr) bool {
	ap, err := netip.ParseAddrPort(a.String())
	if err != nil {
		return false
	}
	return ap.Addr().Unmap() == b.AddrPort().Addr().Unmap() && ap.Port() == b.AddrPort().Port()
}

type closerFunc func() error

func (f closerFunc) Close() error { return f() }

var (
	reIPv4 = regexp.MustCompile(`\b\d{1,3}(\.\d{1,3}){3}(:\d+)?\b`)
	reIPv6 = regexp.MustCompile(`\[?\b[0-9a-fA-F]{1,4}(:[0-9a-fA-F]{0,4}){2,7}\]?(:\d+)?`)
	reURL  = regexp.MustCompile(`https?://\S+`)
)

// Redacted returns s with every IPv4 / IPv6 address and every link masked. The package runs its own error
// texts through it; the app may use it on anything it is about to log.
func Redacted(s string) string {
	s = reURL.ReplaceAllString(s, "<link>")
	s = reIPv4.ReplaceAllString(s, "<addr>")
	s = reIPv6.ReplaceAllStringFunc(s, func(m string) string {
		if len(m) < 6 { // short hex-colon runs such as "a:b:c" are not addresses worth masking
			return m
		}
		return "<addr>"
	})
	return s
}

