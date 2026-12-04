package privyoverlay

import (
	"context"
	"errors"
	"net"
	"net/netip"
	"sync"

	"tailscale.com/envknob"
	"tailscale.com/ipn"
	"tailscale.com/tailcfg"
	"tailscale.com/tsnet"
)

// tsnetBackend is the overlay's embedded node (tsnet: a userspace node, no VPN slot, no root).
type tsnetBackend struct {
	mu     sync.Mutex
	srv    *tsnet.Server
	errMsg string
	cancel context.CancelFunc
}

func newTsnetBackend() backend { return &tsnetBackend{} }

func discard(string, ...any) {}

func (b *tsnetBackend) start(cfg config) error {
	// No log upload, no support logs: the node's state is never logged (design §2).
	envknob.SetNoLogsNoSupport()
	srv := &tsnet.Server{
		Dir:        cfg.stateDir, // the app's private files; the key is kept in its state file there
		Hostname:   cfg.nodeName,
		ControlURL: cfg.controlURL, // empty = the hosted coordination server
		Logf:       discard,        // the node's own lines hold addresses and endpoints
		UserLogf:   discard,        // it would print the sign-in link
	}
	if err := srv.Start(); err != nil {
		return err
	}
	lc, err := srv.LocalClient()
	if err != nil {
		_ = srv.Close()
		return err
	}
	ctx, cancel := context.WithCancel(context.Background())
	b.mu.Lock()
	b.srv, b.cancel = srv, cancel
	b.mu.Unlock()
	// Watch the node's bus for the coordination server's error (a refused sign-in), kept in memory only.
	go func() {
		w, err := lc.WatchIPNBus(ctx, ipn.NotifyInitialState)
		if err != nil {
			return
		}
		defer w.Close()
		for {
			nt, err := w.Next()
			if err != nil {
				return
			}
			if nt.ErrMessage != nil {
				b.mu.Lock()
				b.errMsg = *nt.ErrMessage
				b.mu.Unlock()
			}
			if nt.State != nil && *nt.State == ipn.Running {
				b.mu.Lock()
				b.errMsg = ""
				b.mu.Unlock()
			}
		}
	}()
	return nil
}

func (b *tsnetBackend) server() (*tsnet.Server, error) {
	b.mu.Lock()
	defer b.mu.Unlock()
	if b.srv == nil {
		return nil, ErrNotStarted
	}
	return b.srv, nil
}

func (b *tsnetBackend) state(ctx context.Context) (nodeState, error) {
	srv, err := b.server()
	if err != nil {
		return nodeState{}, err
	}
	lc, err := srv.LocalClient()
	if err != nil {
		return nodeState{}, err
	}
	st, err := lc.Status(ctx)
	if err != nil {
		return nodeState{}, err
	}
	out := nodeState{backend: st.BackendState, authURL: st.AuthURL}
	b.mu.Lock()
	out.errMsg = b.errMsg
	b.mu.Unlock()
	if len(st.TailscaleIPs) > 0 {
		out.selfIP = st.TailscaleIPs[0]
	}
	for _, p := range st.Peer {
		ps := peerState{hostName: p.HostName, dnsName: p.DNSName, online: p.Online,
			curAddr: p.CurAddr, relay: p.Relay, peerRelay: p.PeerRelay}
		for _, ip := range p.TailscaleIPs {
			if ip.Is4() {
				ps.ip = ip
				break
			}
		}
		if !ps.ip.IsValid() && len(p.TailscaleIPs) > 0 {
			ps.ip = p.TailscaleIPs[0]
		}
		out.peers = append(out.peers, ps)
	}
	return out, nil
}

func (b *tsnetBackend) listenPacket(port int) (net.PacketConn, error) {
	srv, err := b.server()
	if err != nil {
		return nil, err
	}
	ip4, _ := srv.TailscaleIPs()
	if !ip4.IsValid() {
		return nil, errors.New("overlay: no overlay address yet")
	}
	return srv.ListenPacket("udp4", netip.AddrPortFrom(ip4, uint16(port)).String())
}

func (b *tsnetBackend) dial(ctx context.Context, network, addr string) (net.Conn, error) {
	srv, err := b.server()
	if err != nil {
		return nil, err
	}
	return srv.Dial(ctx, network, addr)
}

func (b *tsnetBackend) close() error {
	b.mu.Lock()
	srv, cancel := b.srv, b.cancel
	b.srv, b.cancel = nil, nil
	b.mu.Unlock()
	if cancel != nil {
		cancel()
	}
	if srv == nil {
		return nil
	}
	return srv.Close()
}

// netChanged (B329): the node's monitor looks again at once, as the overlay's Android client's NetworkChanged does.
func (b *tsnetBackend) netChanged() bool {
	srv, err := b.server()
	if err != nil || srv.Sys() == nil {
		return false
	}
	nm, ok := srv.Sys().NetMon.GetOK()
	if !ok || nm == nil {
		return false
	}
	nm.InjectEvent()
	return true
}

// ping (B329): one disco ping to a peer (the overlay's own layer, no IP at either end).
func (b *tsnetBackend) ping(ctx context.Context, ip netip.Addr) error {
	srv, err := b.server()
	if err != nil {
		return err
	}
	lc, err := srv.LocalClient()
	if err != nil {
		return err
	}
	res, err := lc.Ping(ctx, ip, tailcfg.PingDisco)
	if err != nil {
		return err
	}
	if res != nil && res.Err != "" {
		return errors.New("overlay: ping failed")
	}
	return nil
}
