package privyoverlay

// B287's tests, on the hub, no device: the forwarders on loopback with a made-up peer; start and stop
// twice; a refused sign-in. The made-up node's "overlay address" is 127.0.0.2 and the made-up hub's is
// 127.0.0.1 (both on the hub's loopback); nothing leaves the machine.

import (
	"bufio"
	"context"
	"encoding/json"
	"errors"
	"net"
	"net/netip"
	"os"
	"path/filepath"
	"strings"
	"sync"
	"testing"
	"time"

	"tailscale.com/net/netmon"
)

type fakeBackend struct {
	mu      sync.Mutex
	st      nodeState
	started bool
	closed  bool
	failAt  string
}

var fakeSelf = netip.MustParseAddr("127.0.0.2")
var fakeHub = netip.MustParseAddr("127.0.0.1")

func (f *fakeBackend) start(cfg config) error {
	if f.failAt == "start" {
		return errors.New("dial tcp 192.0.2.7:443: refused, see https://login.example/a/abc")
	}
	f.mu.Lock()
	defer f.mu.Unlock()
	f.started = true
	return nil
}
func (f *fakeBackend) state(ctx context.Context) (nodeState, error) {
	f.mu.Lock()
	defer f.mu.Unlock()
	if f.closed {
		return nodeState{}, ErrNotStarted
	}
	return f.st, nil
}
func (f *fakeBackend) set(st nodeState) { f.mu.Lock(); f.st = st; f.mu.Unlock() }
func (f *fakeBackend) listenPacket(port int) (net.PacketConn, error) {
	return net.ListenUDP("udp4", net.UDPAddrFromAddrPort(netip.AddrPortFrom(fakeSelf, uint16(port))))
}
func (f *fakeBackend) dial(ctx context.Context, network, addr string) (net.Conn, error) {
	var d net.Dialer
	return d.DialContext(ctx, network, addr)
}
func (f *fakeBackend) close() error {
	f.mu.Lock()
	defer f.mu.Unlock()
	f.closed = true
	return nil
}

func running(hubConn string) nodeState {
	p := peerState{hostName: "privyhub", dnsName: "privyhub.example-tailnet.ts.net.", ip: fakeHub, online: true}
	switch hubConn {
	case "direct":
		p.curAddr = "198.51.100.4:41641"
	case "relayed":
		p.relay = "ord"
	}
	return nodeState{backend: stateRunning, selfIP: fakeSelf, peers: []peerState{
		{hostName: "phone", ip: netip.MustParseAddr("127.0.0.9"), online: true}, p}}
}

func newFakeNode(t *testing.T) (*Node, *[]*fakeBackend) {
	t.Helper()
	var made []*fakeBackend
	n := newNodeWith(func() backend { f := &fakeBackend{}; made = append(made, f); return f })
	t.Cleanup(func() { _ = n.Stop() })
	return n, &made
}

func startUp(t *testing.T, n *Node, made *[]*fakeBackend, conn string) *fakeBackend {
	t.Helper()
	if err := n.Start(t.TempDir(), "", "privyhub-app", "privyhub"); err != nil {
		t.Fatal(err)
	}
	f := (*made)[len(*made)-1]
	f.set(running(conn))
	if err := n.WaitUp(2000); err != nil {
		t.Fatal(err)
	}
	return f
}

func readStatus(t *testing.T, n *Node) status {
	t.Helper()
	var s status
	if err := json.Unmarshal([]byte(n.Status()), &s); err != nil {
		t.Fatal(err)
	}
	return s
}

func TestStartStopTwice(t *testing.T) {
	n, made := newFakeNode(t)
	for i := 0; i < 2; i++ {
		startUp(t, n, made, "direct")
		if err := n.Start(t.TempDir(), "", "x", "privyhub"); !errors.Is(err, ErrAlreadyStarted) {
			t.Fatalf("second Start while running: %v", err)
		}
		if err := n.ForwardIn(freeUDPPort(t)); err != nil {
			t.Fatal(err)
		}
		if _, err := n.ForwardTCPOut(80, 0); err != nil {
			t.Fatal(err)
		}
		if s := readStatus(t, n); !s.Up || !s.HubFound || s.Conn != "direct" || s.Forwarders != 2 {
			t.Fatalf("round %d status %+v", i, s)
		}
		if err := n.Stop(); err != nil {
			t.Fatal(err)
		}
		if err := n.Stop(); err != nil {
			t.Fatalf("second Stop: %v", err)
		}
		if s := readStatus(t, n); s.Started || s.Up || s.Forwarders != 0 {
			t.Fatalf("after stop %+v", s)
		}
		if !(*made)[i].closed {
			t.Fatal("backend not closed")
		}
	}
	if len(*made) != 2 {
		t.Fatalf("backends made %d, want 2", len(*made))
	}
}

func TestBadArgumentsAndNotStarted(t *testing.T) {
	n, _ := newFakeNode(t)
	if err := n.Start("", "", "a", "b"); !errors.Is(err, ErrBadArgument) {
		t.Fatal(err)
	}
	if err := n.ForwardIn(5004); !errors.Is(err, ErrNotStarted) {
		t.Fatal(err)
	}
	if _, err := n.ForwardTCPOut(8765, 0); !errors.Is(err, ErrNotStarted) {
		t.Fatal(err)
	}
	if n.SignInLink() != "" {
		t.Fatal("link while not started")
	}
	if err := n.WaitUp(10); !errors.Is(err, ErrNotStarted) {
		t.Fatal(err)
	}
}

func TestStartErrorTextWithheld(t *testing.T) {
	n := newNodeWith(func() backend { return &fakeBackend{failAt: "start"} })
	err := n.Start(t.TempDir(), "", "a", "privyhub")
	if err == nil || strings.Contains(err.Error(), "192.0.2.7") || strings.Contains(err.Error(), "https://") {
		t.Fatalf("start error leaks: %v", err)
	}
}

// B297: the node's own overlay address only once it runs (the app declares it as its media endpoint).
func TestOverlayAddressOnlyWhenRunning(t *testing.T) {
	n, made := newFakeNode(t)
	if got := n.OverlayAddress(); got != "" {
		t.Fatalf("before start: %q", got)
	}
	if err := n.Start(t.TempDir(), "", "privyhub-app", "privyhub"); err != nil {
		t.Fatal(err)
	}
	(*made)[0].set(nodeState{backend: stateNeedsLogin, authURL: "https://login.example/a/0123456789"})
	if got := n.OverlayAddress(); got != "" {
		t.Fatalf("before the sign-in: %q", got)
	}
	(*made)[0].set(running("direct"))
	if got := n.OverlayAddress(); got != fakeSelf.String() {
		t.Fatalf("running: %q", got)
	}
	_ = n.Stop()
	if got := n.OverlayAddress(); got != "" {
		t.Fatalf("after stop: %q", got)
	}
}

// B293: a sign-in wanted but no link from the coordination server is a code, never an empty sign-in screen.
func TestNoSignInCodeIsACode(t *testing.T) {
	n, made := newFakeNode(t)
	if err := n.Start(t.TempDir(), "", "privyhub-app", "privyhub"); err != nil {
		t.Fatal(err)
	}
	(*made)[0].set(nodeState{backend: stateNeedsLogin})
	err := n.WaitUp(100)
	if !errors.Is(err, ErrNoSignInCode) || !strings.Contains(err.Error(), "[control_unreachable]") {
		t.Fatalf("want no sign-in code, got %v", err)
	}
	if n.SignInLink() != "" {
		t.Fatal("a link from nowhere")
	}
	// the link arrives late: sign-in needed as before
	(*made)[0].set(nodeState{backend: stateNeedsLogin, authURL: "https://login.example/a/0123456789"})
	if err := n.WaitUp(100); !errors.Is(err, ErrSignInNeeded) {
		t.Fatalf("want sign-in needed, got %v", err)
	}
	_ = n.Stop()
}

func TestSignInNeededThenRefused(t *testing.T) {
	n, made := newFakeNode(t)
	if err := n.Start(t.TempDir(), "", "privyhub-app", "privyhub"); err != nil {
		t.Fatal(err)
	}
	f := (*made)[0]
	link := "https://login.example/a/0123456789"
	f.set(nodeState{backend: stateNeedsLogin, authURL: link})
	if got := n.SignInLink(); got != link {
		t.Fatalf("link %q", got)
	}
	if err := n.WaitUp(100); !errors.Is(err, ErrSignInNeeded) {
		t.Fatalf("want sign-in needed, got %v", err)
	}
	s := n.Status()
	if strings.Contains(s, "login.example") || !strings.Contains(s, `"needs_sign_in":true`) {
		t.Fatalf("status %s", s)
	}
	// The coordination server refuses the sign-in.
	f.set(nodeState{backend: stateNeedsLogin, authURL: link, errMsg: "refused by the control server"})
	err := n.WaitUp(2000)
	if !errors.Is(err, ErrSignInRefused) || strings.Contains(err.Error(), "login.example") {
		t.Fatalf("want refused, got %v", err)
	}
	if st := readStatus(t, n); !st.SignInError || st.Up {
		t.Fatalf("status after refusal %+v", st)
	}
	if _, err := n.ForwardTCPOut(8765, 0); !errors.Is(err, ErrHubNotFound) {
		t.Fatalf("forwarder before the hub is found: %v", err)
	}
	// Once running, the link is gone.
	f.set(running("relayed"))
	if n.SignInLink() != "" {
		t.Fatal("link while running")
	}
	if err := n.WaitUp(2000); err != nil {
		t.Fatal(err)
	}
	if st := readStatus(t, n); st.Conn != "relayed" {
		t.Fatalf("conn %q", st.Conn)
	}
}

func TestHubNotFound(t *testing.T) {
	n, made := newFakeNode(t)
	if err := n.Start(t.TempDir(), "", "app", "some-other-hub"); err != nil {
		t.Fatal(err)
	}
	(*made)[0].set(running("direct"))
	if err := n.WaitUp(100); !errors.Is(err, ErrHubNotFound) {
		t.Fatal(err)
	}
	if s := readStatus(t, n); s.HubFound || !s.Up {
		t.Fatalf("%+v", s)
	}
}

func freeTCPPort(t *testing.T) int {
	t.Helper()
	l, err := net.ListenTCP("tcp4", &net.TCPAddr{IP: net.IPv4(127, 0, 0, 1)})
	if err != nil {
		t.Fatal(err)
	}
	p := l.Addr().(*net.TCPAddr).Port
	l.Close()
	return p
}

func freeUDPPort(t *testing.T) int {
	t.Helper()
	c, err := net.ListenUDP("udp4", &net.UDPAddr{IP: net.IPv4(127, 0, 0, 1)})
	if err != nil {
		t.Fatal(err)
	}
	p := c.LocalAddr().(*net.UDPAddr).Port
	c.Close()
	return p
}

// The hub's video datagrams in: the made-up hub sends to the node's overlay address; the app's own socket
// on loopback receives them in order, byte for byte; the app's reply goes back to the hub.
func TestForwardInDatagrams(t *testing.T) {
	n, made := newFakeNode(t)
	startUp(t, n, made, "direct")
	port := freeUDPPort(t)
	app, err := net.ListenUDP("udp4", &net.UDPAddr{IP: net.IPv4(127, 0, 0, 1), Port: port})
	if err != nil {
		t.Fatal(err)
	}
	defer app.Close()
	if err := n.ForwardIn(port); err != nil {
		t.Fatal(err)
	}
	hub, err := net.ListenUDP("udp4", &net.UDPAddr{IP: net.IPv4(127, 0, 0, 1)})
	if err != nil {
		t.Fatal(err)
	}
	defer hub.Close()
	to := &net.UDPAddr{IP: net.IPv4(127, 0, 0, 2), Port: port}
	const count = 200
	for i := 0; i < count; i++ {
		pkt := make([]byte, 1200)
		pkt[0], pkt[1] = byte(i), byte(i>>8)
		if _, err := hub.WriteToUDP(pkt, to); err != nil {
			t.Fatal(err)
		}
		app.SetReadDeadline(time.Now().Add(2 * time.Second))
		buf := make([]byte, 2000)
		k, from, err := app.ReadFromUDP(buf)
		if err != nil {
			t.Fatalf("datagram %d: %v", i, err)
		}
		if k != 1200 || buf[0] != byte(i) || buf[1] != byte(i>>8) {
			t.Fatalf("datagram %d wrong (%d bytes)", i, k)
		}
		if i == 0 {
			if !from.IP.IsLoopback() {
				t.Fatal("not from loopback")
			}
			// The app answers on the same socket, to the forwarder: it reaches the hub.
			if _, err := app.WriteToUDP([]byte("ack"), from); err != nil {
				t.Fatal(err)
			}
			hub.SetReadDeadline(time.Now().Add(2 * time.Second))
			k, _, err := hub.ReadFromUDP(buf)
			if err != nil || string(buf[:k]) != "ack" {
				t.Fatalf("answer to the hub: %v %q", err, buf[:k])
			}
		}
	}
	if s := readStatus(t, n); s.PktIn < count || s.PktOut != 1 {
		t.Fatalf("counters %+v", s)
	}
}

// The app's control calls out: HTTP-like request and answer through the TCP forwarder; two connections.
func TestForwardTCPOut(t *testing.T) {
	n, made := newFakeNode(t)
	startUp(t, n, made, "direct")
	ln, err := net.ListenTCP("tcp4", &net.TCPAddr{IP: net.IPv4(127, 0, 0, 1)})
	if err != nil {
		t.Fatal(err)
	}
	defer ln.Close()
	go func() {
		for {
			c, err := ln.Accept()
			if err != nil {
				return
			}
			go func(c net.Conn) {
				defer c.Close()
				r := bufio.NewReader(c)
				line, _ := r.ReadString('\n')
				c.Write([]byte("echo " + line))
			}(c)
		}
	}()
	want := freeTCPPort(t)
	lp, err := n.ForwardTCPOut(ln.Addr().(*net.TCPAddr).Port, want)
	if err == nil && lp != want {
		t.Fatalf("loopback port %d, asked %d", lp, want)
	}
	if err != nil {
		t.Fatal(err)
	}
	for i := 0; i < 2; i++ {
		c, err := net.DialTimeout("tcp4", netip.AddrPortFrom(loopback4, uint16(lp)).String(), time.Second)
		if err != nil {
			t.Fatal(err)
		}
		c.SetDeadline(time.Now().Add(2 * time.Second))
		c.Write([]byte("POST /stream/start\n"))
		got, err := bufio.NewReader(c).ReadString('\n')
		c.Close()
		if err != nil || got != "echo POST /stream/start\n" {
			t.Fatalf("conn %d: %v %q", i, err, got)
		}
	}
	// After Stop the loopback port no longer answers.
	n.Stop()
	if c, err := net.DialTimeout("tcp4", netip.AddrPortFrom(loopback4, uint16(lp)).String(), 300*time.Millisecond); err == nil {
		c.Close()
		t.Fatal("forwarder still listening after Stop")
	}
}

// The pad's datagrams out, and the hub's answers (tags, keyframe datagrams) back to the app's socket.
// A datagram from anyone but the hub is dropped.
func TestForwardUDPOutAndAnswers(t *testing.T) {
	n, made := newFakeNode(t)
	startUp(t, n, made, "direct")
	hub, err := net.ListenUDP("udp4", &net.UDPAddr{IP: net.IPv4(127, 0, 0, 1)})
	if err != nil {
		t.Fatal(err)
	}
	defer hub.Close()
	want := freeUDPPort(t)
	lp, err := n.ForwardUDPOut(hub.LocalAddr().(*net.UDPAddr).Port, want)
	if err == nil && lp != want {
		t.Fatalf("loopback port %d, asked %d", lp, want)
	}
	if err != nil {
		t.Fatal(err)
	}
	pad, err := net.DialUDP("udp4", nil, &net.UDPAddr{IP: net.IPv4(127, 0, 0, 1), Port: lp})
	if err != nil {
		t.Fatal(err)
	}
	defer pad.Close()
	buf := make([]byte, 2000)
	for i := 0; i < 50; i++ {
		pad.Write([]byte{'P', 'H', 'I', '1', byte(i)})
		hub.SetReadDeadline(time.Now().Add(2 * time.Second))
		k, from, err := hub.ReadFromUDP(buf)
		if err != nil || k != 5 || buf[4] != byte(i) {
			t.Fatalf("pad %d: %v", i, err)
		}
		if !from.IP.Equal(net.IPv4(127, 0, 0, 2)) {
			t.Fatal("hub saw a source other than the node's overlay address")
		}
		if i == 49 {
			// A stranger writes to the node's pad socket first: dropped. Then the hub answers: delivered.
			stranger, _ := net.ListenUDP("udp4", &net.UDPAddr{IP: net.IPv4(127, 0, 0, 3)})
			if stranger != nil {
				stranger.WriteToUDP([]byte("nope"), from)
				stranger.Close()
			}
			hub.WriteToUDP([]byte("PHF1"), from)
			pad.SetReadDeadline(time.Now().Add(2 * time.Second))
			k, err := pad.Read(buf)
			if err != nil || string(buf[:k]) != "PHF1" {
				t.Fatalf("answer: %v %q", err, buf[:k])
			}
		}
	}
}

func TestRedacted(t *testing.T) {
	in := "peer 100.101.102.103:41641 via [fd7a:115c:a1e0::1]:5 see https://login.tailscale.com/a/xyz ok"
	out := Redacted(in)
	for _, bad := range []string{"100.101", "fd7a", "login.tailscale", "/a/xyz"} {
		if strings.Contains(out, bad) {
			t.Fatalf("%q left in %q", bad, out)
		}
	}
	if !strings.HasSuffix(out, " ok") {
		t.Fatalf("over-masked: %q", out)
	}
}

func TestSignInQR(t *testing.T) {
	n, made := newFakeNode(t)
	if err := n.Start(t.TempDir(), "", "app", "privyhub"); err != nil {
		t.Fatal(err)
	}
	if b := n.SignInQR(256); b != nil {
		t.Fatal("a code with no link")
	}
	(*made)[0].set(nodeState{backend: stateNeedsLogin, authURL: "https://login.example/a/0123456789"})
	b := n.SignInQR(256)
	if len(b) < 8 || string(b[1:4]) != "PNG" {
		t.Fatalf("not a PNG (%d bytes)", len(b))
	}
}

func TestParseInterfaces(t *testing.T) {
	js := `[{"name":"wlan0","index":3,"mtu":1500,"up":true,"broadcast":true,"multicast":true,
	  "addrs":[{"ip":"192.0.2.10","prefixLen":24},{"ip":"fe80::1%wlan0","prefixLen":64},{"ip":"bad","prefixLen":1}]},
	 {"name":"lo","index":1,"mtu":65536,"up":true,"loopback":true,"addrs":[{"ip":"127.0.0.1","prefixLen":99}]},
	 {"name":"","index":9}]`
	list, err := parseInterfaces(js)
	if err != nil || len(list) != 2 {
		t.Fatalf("%v %d", err, len(list))
	}
	w := list[0]
	if w.Name != "wlan0" || w.Index != 3 || w.MTU != 1500 || w.Flags&net.FlagUp == 0 || w.Flags&net.FlagLoopback != 0 {
		t.Fatalf("wlan0 %+v", w.Interface)
	}
	if len(w.AltAddrs) != 2 {
		t.Fatalf("addrs %v", w.AltAddrs)
	}
	if n, ok := w.AltAddrs[0].(*net.IPNet); !ok || n.String() != "192.0.2.10/24" {
		t.Fatalf("ipnet %v", w.AltAddrs[0])
	}
	if a, ok := w.AltAddrs[1].(*net.IPAddr); !ok || a.Zone != "wlan0" {
		t.Fatalf("zoned %v", w.AltAddrs[1])
	}
	if a, ok := list[1].AltAddrs[0].(*net.IPAddr); !ok || list[1].Flags&net.FlagLoopback == 0 || a.IP.String() != "127.0.0.1" {
		t.Fatalf("lo %v", list[1].AltAddrs)
	}
	if l, err := parseInterfaces("  "); err != nil || l != nil {
		t.Fatal("empty")
	}
	for _, bad := range []string{"wlan0", "{", "[1,2"} {
		if _, err := parseInterfaces(bad); err == nil {
			t.Fatalf("%q accepted", bad)
		}
	}
}

func TestSetInterfacesFeedsTheMonitor(t *testing.T) {
	n, err := SetInterfaces(`[{"name":"wlan0","index":3,"mtu":1500,"up":true,"addrs":[{"ip":"192.0.2.10","prefixLen":24}]}]`)
	if err != nil || n != 1 || !InterfacesGiven() {
		t.Fatal(n, err)
	}
	got, err := netmon.GetInterfaceList()
	if err != nil || len(got) != 1 || got[0].Name != "wlan0" {
		t.Fatalf("the monitor's list %v %v", got, err)
	}
	if _, err := SetInterfaces("nope"); err == nil {
		t.Fatal("bad json accepted")
	}
	if got, _ := netmon.GetInterfaceList(); len(got) != 1 {
		t.Fatal("a bad list replaced the good one")
	}
}

func TestPrepareFolders(t *testing.T) {
	for _, k := range []string{"HOME", "XDG_CONFIG_HOME", "XDG_CACHE_HOME", "TMPDIR"} {
		t.Setenv(k, os.Getenv(k)) // restored after the test
	}
	dir := t.TempDir()
	base, err := Prepare(dir)
	if err != nil || base != filepath.Join(dir, "overlay") {
		t.Fatal(base, err)
	}
	for k, sub := range map[string]string{"HOME": "home", "XDG_CONFIG_HOME": "config", "XDG_CACHE_HOME": "cache", "TMPDIR": "tmp"} {
		if os.Getenv(k) != filepath.Join(base, sub) {
			t.Fatalf("%s = %q", k, os.Getenv(k))
		}
		if st, err := os.Stat(filepath.Join(base, sub)); err != nil || !st.IsDir() || st.Mode().Perm() != 0o700 {
			t.Fatalf("%s folder %v", sub, err)
		}
	}
	if d, _ := os.UserCacheDir(); d != filepath.Join(base, "cache") {
		t.Fatalf("cache dir %q", d)
	}
	if _, err := Prepare(" "); err == nil {
		t.Fatal("empty accepted")
	}
}

func TestStartCodes(t *testing.T) {
	for in, want := range map[string]string{
		"netlinkrib: permission denied":                            "netlink_denied",
		"route ip+net: netlinkrib: permission denied":              "netlink_denied",
		"mkdir /data/x: permission denied":                         "state_dir",
		"open /x/tailscaled.state: read-only file system":          "state_dir",
		"listen udp 192.0.2.1:41641: bind: address already in use": "port_in_use",
		"something odd at 192.0.2.1":                               "start_other",
	} {
		if got := startCode(errors.New(in)); got != want {
			t.Fatalf("%q -> %q, want %q", in, got, want)
		}
	}
	n := newNodeWith(func() backend { return &fakeBackend{failAt: "start"} })
	err := n.Start(t.TempDir(), "", "a", "privyhub")
	if err == nil || err.Error() != "overlay: start failed [start_other]" {
		t.Fatalf("%v", err)
	}
}
