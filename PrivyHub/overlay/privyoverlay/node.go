// Package privyoverlay is PrivyHub's own small wrapper around the overlay's embedded node (tsnet),
// bound for Android with gomobile (B287, design APP_OVERLAY_DESIGN.md §2).
//
// What it offers the app: Start, the sign-in link when one is needed, Status, the loopback forwarders
// (the hub's video and audio datagrams in; the app's control calls and the pad's datagrams out), Stop.
//
// Logging rule: nothing in this package writes an address, endpoint, key, node name or sign-in link to
// any log. The node's own log lines are discarded and its log upload is off (the ts_omit_logtail build tag
// and TS_NO_LOGS_NO_SUPPORT). Status says only up / found / direct or relayed.
package privyoverlay

import (
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"net"
	"net/netip"
	"strings"
	"sync"
	"sync/atomic"
	"time"

	qrcode "github.com/skip2/go-qrcode"
)

// Errors the app may see. None carries an address or a link.
var (
	ErrNotStarted     = errors.New("overlay: not started")
	ErrAlreadyStarted = errors.New("overlay: already started")
	ErrSignInNeeded   = errors.New("overlay: sign-in needed")
	ErrSignInRefused  = errors.New("overlay: sign-in refused")
	ErrHubNotFound    = errors.New("overlay: hub node not found")
	ErrTimeout        = errors.New("overlay: not up in time")
	ErrBadArgument    = errors.New("overlay: bad argument")
	// ErrNoSignInCode: the node wants a sign-in but the coordination server never gave it a link (unreached, or
	// refused without a word): the TV would show a sign-in with no code (B293 in the emulator, the server unreached).
	ErrNoSignInCode = errors.New("overlay: no sign-in code from the coordination server [control_unreachable]")
)

// The backend states this package reads (the overlay's own ipn.State names).
const (
	stateNeedsLogin       = "NeedsLogin"
	stateNeedsMachineAuth = "NeedsMachineAuth"
	stateRunning          = "Running"
	stateStarting         = "Starting"
	stateStopped          = "Stopped"
)

type config struct {
	stateDir   string
	controlURL string // empty = the hosted coordination server
	nodeName   string
}

// peerState is what the node knows of one peer. curAddr / relay are read, never logged.
type peerState struct {
	hostName  string
	dnsName   string
	ip        netip.Addr
	online    bool
	curAddr   string // the direct endpoint, "" when not direct
	relay     string // the relay region, "" when none
	peerRelay string // a peer relay, "" when none
}

type nodeState struct {
	backend string // one of the state* names
	authURL string
	errMsg  string // the coordination server's error, if any (refused sign-in)
	selfIP  netip.Addr
	peers   []peerState
}

// backend is the node underneath: the overlay's tsnet in the app, a made-up one in tests.
type backend interface {
	start(cfg config) error
	state(ctx context.Context) (nodeState, error)
	// listenPacket listens for datagrams on the node's own overlay address (port 0 = any).
	listenPacket(port int) (net.PacketConn, error)
	// dial opens a connection through the node to an overlay address.
	dial(ctx context.Context, network, addr string) (net.Conn, error)
	close() error
}

// Node is the app's handle. One per process; Start / Stop may repeat.
type Node struct {
	newBackend func() backend

	mu        sync.Mutex
	be        backend
	hubName   string
	hubIP     netip.Addr
	fwds      []forwarder
	started   bool
	lastError string

	pktIn, pktOut, bytesIn, bytesOut, drops atomic.Uint64

	net netCounters // B329: network changes told, the path held awake
}

// NewNode returns a node backed by the overlay's embedded client.
func NewNode() *Node { return &Node{newBackend: newTsnetBackend} }

func newNodeWith(f func() backend) *Node { return &Node{newBackend: f} }

// Start begins the node and returns at once. stateDir: the app's private folder for the node's state
// (its key); controlURL: the coordination server, empty = the hosted one; nodeName: this node's name;
// hubName: the hub node's name on the overlay (its host name), used to find the hub among the peers.
func (n *Node) Start(stateDir, controlURL, nodeName, hubName string) error {
	if strings.TrimSpace(stateDir) == "" || strings.TrimSpace(nodeName) == "" || strings.TrimSpace(hubName) == "" {
		return ErrBadArgument
	}
	n.mu.Lock()
	defer n.mu.Unlock()
	if n.started {
		return ErrAlreadyStarted
	}
	// B292: on Android the node must be given the interfaces first (no netlink for apps), never left to fail there.
	if OnAndroid() && !InterfacesGiven() {
		return errors.New("overlay: start failed [no_interfaces]")
	}
	be := n.newBackend()
	if err := be.start(config{stateDir: stateDir, controlURL: controlURL, nodeName: nodeName}); err != nil {
		_ = be.close()
		// B292: a short reason code in brackets, never the error's own text (it can hold an address or a path)
		return fmt.Errorf("overlay: start failed [%s]", startCode(err))
	}
	n.be, n.hubName, n.hubIP, n.started, n.lastError = be, hubName, netip.Addr{}, true, ""
	return nil
}

// SignInLink is the node's own sign-in link while one is needed, else "". For the TV's QR code only:
// the app must never log it.
func (n *Node) SignInLink() string {
	st, err := n.read()
	if err != nil {
		return ""
	}
	if st.backend == stateNeedsLogin || st.backend == stateNeedsMachineAuth {
		return st.authURL
	}
	return ""
}

// status is the JSON shape of Status. No address in it.
type status struct {
	Started     bool   `json:"started"`
	State       string `json:"state"`
	Up          bool   `json:"up"`
	NeedsSignIn bool   `json:"needs_sign_in"`
	SignInError bool   `json:"sign_in_refused"`
	HubFound    bool   `json:"hub_found"`
	HubOnline   bool   `json:"hub_online"`
	Conn        string `json:"conn"` // direct | relayed | none
	Forwarders  int    `json:"forwarders"`
	PktIn       uint64 `json:"pkt_in"`
	PktOut      uint64 `json:"pkt_out"`
	Drops       uint64 `json:"drops"`
	// B329: changes told / injected into the node's monitor; the path's pings while held (ok / failed)
	NetChanges  uint64 `json:"net_changes"`
	NetInjected uint64 `json:"net_injected"`
	PathHeld    bool   `json:"path_held"`
	PathPings   uint64 `json:"path_pings"`
	PathFails   uint64 `json:"path_ping_fails"`
}

// OverlayAddress is the node's own overlay IPv4 once it is running, "" before (B297). The app declares it to the
// hub as its media endpoint at the session's setup, so the hub sends the stream to this node and not to another
// overlay client on the same device. Never logged or shown by the app.
func (n *Node) OverlayAddress() string {
	st, err := n.read()
	if err != nil || st.backend != stateRunning || !st.selfIP.Is4() {
		return ""
	}
	return st.selfIP.String()
}

// Status returns a small JSON object: up or not, the hub's node found or not, direct or relayed.
func (n *Node) Status() string {
	s := status{Conn: "none"}
	n.mu.Lock()
	s.Started, s.Forwarders = n.started, len(n.fwds)
	n.mu.Unlock()
	s.PktIn, s.PktOut, s.Drops = n.pktIn.Load(), n.pktOut.Load(), n.drops.Load()
	s.NetChanges, s.NetInjected = n.net.changes.Load(), n.net.injected.Load()
	s.PathHeld, s.PathPings, s.PathFails = n.Holding(), n.net.pings.Load(), n.net.pingFails.Load()
	if st, err := n.read(); err == nil {
		s.State = st.backend
		s.Up = st.backend == stateRunning
		s.NeedsSignIn = st.backend == stateNeedsLogin || st.backend == stateNeedsMachineAuth
		s.SignInError = st.errMsg != ""
		if p, ok := n.findHub(st); ok {
			s.HubFound, s.HubOnline, s.Conn = true, p.online, connOf(p)
		}
	} else if !errors.Is(err, ErrNotStarted) {
		s.State = "error"
	}
	b, _ := json.Marshal(s)
	return string(b)
}

func connOf(p peerState) string {
	switch {
	case p.curAddr != "":
		return "direct"
	case p.relay != "" || p.peerRelay != "":
		return "relayed"
	}
	return "none"
}

// WaitUp waits up to timeoutMs for the node to run and the hub's node to be found.
// It returns ErrSignInNeeded while the node waits for a sign-in, ErrSignInRefused when the coordination
// server refused it, ErrHubNotFound when up but no hub peer is known.
func (n *Node) WaitUp(timeoutMs int) error {
	deadline := time.Now().Add(time.Duration(timeoutMs) * time.Millisecond)
	for {
		st, err := n.read()
		if err != nil {
			return err
		}
		if st.errMsg != "" {
			return ErrSignInRefused
		}
		if st.backend == stateRunning {
			if p, ok := n.findHub(st); ok && p.ip.IsValid() {
				n.mu.Lock()
				n.hubIP = p.ip
				n.mu.Unlock()
				return nil
			}
		}
		if time.Now().After(deadline) {
			switch {
			case st.backend == stateNeedsLogin && st.authURL == "":
				return ErrNoSignInCode
			case st.backend == stateNeedsLogin || st.backend == stateNeedsMachineAuth:
				return ErrSignInNeeded
			case st.backend == stateRunning:
				return ErrHubNotFound
			}
			return ErrTimeout
		}
		time.Sleep(50 * time.Millisecond)
	}
}

// Stop closes every forwarder and the node. Safe to call twice; Start may follow.
func (n *Node) Stop() error {
	n.HoldPath(false, 0)
	n.mu.Lock()
	fwds, be := n.fwds, n.be
	n.fwds, n.be, n.started, n.hubIP = nil, nil, false, netip.Addr{}
	n.mu.Unlock()
	for _, f := range fwds {
		f.close()
	}
	if be != nil {
		return scrub(be.close())
	}
	return nil
}

func (n *Node) read() (nodeState, error) {
	n.mu.Lock()
	be := n.be
	n.mu.Unlock()
	if be == nil {
		return nodeState{}, ErrNotStarted
	}
	ctx, cancel := context.WithTimeout(context.Background(), 2*time.Second)
	defer cancel()
	st, err := be.state(ctx)
	return st, scrub(err)
}

func (n *Node) findHub(st nodeState) (peerState, bool) {
	n.mu.Lock()
	want := strings.ToLower(n.hubName)
	n.mu.Unlock()
	for _, p := range st.peers {
		dns := strings.ToLower(strings.TrimSuffix(p.dnsName, "."))
		if strings.ToLower(p.hostName) == want || dns == want || strings.HasPrefix(dns, want+".") {
			return p, true
		}
	}
	return peerState{}, false
}

// hub returns the hub's overlay address once WaitUp has found it.
func (n *Node) hub() (backend, netip.Addr, error) {
	n.mu.Lock()
	defer n.mu.Unlock()
	if !n.started || n.be == nil {
		return nil, netip.Addr{}, ErrNotStarted
	}
	if !n.hubIP.IsValid() {
		return nil, netip.Addr{}, ErrHubNotFound
	}
	return n.be, n.hubIP, nil
}

// scrub keeps an error's kind and drops its text when the text could hold an address or a link.
func scrub(err error) error {
	if err == nil {
		return nil
	}
	for _, e := range []error{ErrNotStarted, ErrAlreadyStarted, ErrSignInNeeded, ErrSignInRefused, ErrHubNotFound, ErrTimeout, ErrBadArgument, net.ErrClosed} {
		if errors.Is(err, e) {
			return e
		}
	}
	if Redacted(err.Error()) != err.Error() {
		return errors.New("overlay: error (text withheld: it held an address or a link)")
	}
	return err
}

// SignInQR is the sign-in link as a PNG QR code of about px pixels, for the TV; nil when no link is needed.
func (n *Node) SignInQR(px int) []byte {
	link := n.SignInLink()
	if link == "" {
		return nil
	}
	if px < 64 || px > 2048 {
		px = 512
	}
	png, err := qrcode.Encode(link, qrcode.Medium, px)
	if err != nil {
		return nil
	}
	return png
}
