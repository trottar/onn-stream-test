package privyoverlay

// B329: the network changing under the node, told at once; the path held awake while a stream is up.
//
// What the overlay's own Android client does (tailscale-android at tag 1.106.3-tcd47bbd27-gec244c7a1, our pin):
// NetworkChangeCallback.kt registers ConnectivityManager.registerNetworkCallback (INTERNET + NOT_VPN) and on every
// onAvailable / onCapabilitiesChanged / onLinkPropertiesChanged / onLost picks the default network again and calls
// Libtailscale.onAndroidNetworkChanged(ifname, handle, gateway, dns); the Go side (libtailscale backend.go
// applyAndroidNetworkChange, net.go NetworkChanged) sets the default gateway and route interface on the monitor and
// calls netMon.InjectEvent() — the monitor then re-reads the interfaces and, on a major change, the engine rebinds
// its sockets and re-finds every peer's path (magicsock: ReSTUN + Rebind). Nothing else keeps it: on GOOS=android
// the monitor's own poll runs only every 10 minutes (net/netmon/polling.go: "We'll have Android notify the link
// monitor to wake up earlier"). Before B329 our app gave the node its interfaces and route once, before the start,
// and never told it again: a new address or another access point went unseen by the node for up to 10 minutes,
// and the path came back only when the far end's own probing or the relay found it.
//
// The path's mapping between packets: on both, the engine's own disco heartbeat (every 3 s while the peer's
// session is active, 45 s idle timeout) keeps a direct path's NAT mapping alive while traffic flows; the upstream
// client adds no keep-alive of its own (no wake lock, no Wi-Fi lock), its VPN service keeps the process running.
// HoldPath below asks the node for a disco ping to the hub every few seconds while a stream is up, so the path is
// probed (and a dead one noticed) even in the moments the video stops, instead of waiting for the session's timers.

import (
	"context"
	"net/netip"
	"sync"
	"sync/atomic"
	"time"
)

// netChanger is a backend that can be told the network changed (the real node: the monitor's InjectEvent).
type netChanger interface{ netChanged() bool }

// pinger is a backend that can ping a peer at the overlay's own (disco) layer.
type pinger interface {
	ping(ctx context.Context, ip netip.Addr) error
}

type netCounters struct {
	changes, injected, pings, pingFails atomic.Uint64
	holdMu                              sync.Mutex
	holdStop                            chan struct{}
}

// NetworkChanged tells the node the device's network changed (B329): the interfaces again (Java's NetworkInterface
// list as JSON; "" keeps the last list), the default route's interface and gateway ("" when the network is lost),
// then the node's monitor is asked to look again at once. Safe before Start (the facts are kept for it).
// Returns how many changes have been told since the process began.
func (n *Node) NetworkChanged(interfacesJSON, ifName, gateway string) (int, error) {
	if interfacesJSON != "" {
		if _, err := SetInterfaces(interfacesJSON); err != nil {
			return int(n.net.changes.Load()), err
		}
	}
	SetDefaultRoute(ifName, gateway)
	c := n.net.changes.Add(1)
	n.mu.Lock()
	be, started := n.be, n.started
	n.mu.Unlock()
	if started && be != nil {
		if nc, ok := be.(netChanger); ok && nc.netChanged() {
			n.net.injected.Add(1)
		}
	}
	return int(c), nil
}

// NetChanges is the number of changes told (for the app's report).
func (n *Node) NetChanges() int { return int(n.net.changes.Load()) }

// HoldPath on: a disco ping to the hub every everyMs (500-10000, else 2000) until HoldPath off or Stop; the
// engine's path to the hub is probed even while the video is silent. Off: stops it. Returns true when it runs.
func (n *Node) HoldPath(on bool, everyMs int) bool {
	n.net.holdMu.Lock()
	defer n.net.holdMu.Unlock()
	if n.net.holdStop != nil {
		close(n.net.holdStop)
		n.net.holdStop = nil
	}
	if !on {
		return false
	}
	if everyMs < 500 || everyMs > 10000 {
		everyMs = 2000
	}
	stop := make(chan struct{})
	n.net.holdStop = stop
	go func() {
		t := time.NewTicker(time.Duration(everyMs) * time.Millisecond)
		defer t.Stop()
		for {
			select {
			case <-stop:
				return
			case <-t.C:
			}
			be, ip, err := n.hub()
			if err != nil {
				continue
			}
			p, ok := be.(pinger)
			if !ok {
				continue
			}
			ctx, cancel := context.WithTimeout(context.Background(), time.Duration(everyMs)*time.Millisecond)
			if p.ping(ctx, ip) == nil {
				n.net.pings.Add(1)
			} else {
				n.net.pingFails.Add(1)
			}
			cancel()
		}
	}()
	return true
}

// Holding says whether HoldPath is on.
func (n *Node) Holding() bool {
	n.net.holdMu.Lock()
	defer n.net.holdMu.Unlock()
	return n.net.holdStop != nil
}
