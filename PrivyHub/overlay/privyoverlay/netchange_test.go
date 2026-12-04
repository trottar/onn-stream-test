package privyoverlay

import (
	"context"
	"encoding/json"
	"net/netip"
	"strings"
	"sync/atomic"
	"testing"
	"time"
)

// B329: a backend that counts the monitor's wake-ups and the path's pings.
type netFake struct {
	fakeBackend
	injects  atomic.Int32
	pings    atomic.Int32
	failPing atomic.Bool
}

func (f *netFake) netChanged() bool { f.injects.Add(1); return true }
func (f *netFake) ping(ctx context.Context, ip netip.Addr) error {
	f.pings.Add(1)
	if f.failPing.Load() {
		return ErrTimeout
	}
	return nil
}

const oneIface = `[{"name":"wlan0","index":3,"mtu":1500,"up":true,"broadcast":true,"multicast":true,"addrs":[{"ip":"192.0.2.10","prefixLen":24}]}]`
const otherIface = `[{"name":"wlan0","index":3,"mtu":1500,"up":true,"broadcast":true,"multicast":true,"addrs":[{"ip":"198.51.100.20","prefixLen":24}]}]`

func upNode(t *testing.T, f *netFake) *Node {
	t.Helper()
	if _, err := SetInterfaces(oneIface); err != nil {
		t.Fatal(err)
	}
	n := newNodeWith(func() backend { return f })
	if err := n.Start(t.TempDir(), "", "tv", "privyhub"); err != nil {
		t.Fatal(err)
	}
	f.set(running("direct"))
	if err := n.WaitUp(2000); err != nil {
		t.Fatal(err)
	}
	return n
}

func statusOf(t *testing.T, n *Node) map[string]any {
	t.Helper()
	var m map[string]any
	if err := json.Unmarshal([]byte(n.Status()), &m); err != nil {
		t.Fatal(err)
	}
	return m
}

func TestNetworkChangedTellsTheNodeAtOnce(t *testing.T) {
	f := &netFake{}
	n := upNode(t, f)
	defer n.Stop()
	c, err := n.NetworkChanged(otherIface, "wlan0", "198.51.100.1")
	if err != nil || c < 1 {
		t.Fatalf("count %d err %v", c, err)
	}
	if f.injects.Load() != 1 {
		t.Fatalf("monitor woken %d times, want 1", f.injects.Load())
	}
	l, _ := currentInterfaces()
	if len(l) != 1 || !strings.Contains(l[0].AltAddrs[0].String(), "198.51.100.20") {
		t.Fatalf("interfaces not replaced: %v", l)
	}
	m := statusOf(t, n)
	if m["net_changes"].(float64) < 1 || m["net_injected"].(float64) != 1 {
		t.Fatalf("status counts: %v", m)
	}
}

func TestNetworkLostKeepsTheLastInterfacesAndStillWakes(t *testing.T) {
	f := &netFake{}
	n := upNode(t, f)
	defer n.Stop()
	if _, err := n.NetworkChanged("", "", ""); err != nil {
		t.Fatal(err)
	}
	if f.injects.Load() != 1 {
		t.Fatal("a lost network must still wake the monitor")
	}
	if l, _ := currentInterfaces(); len(l) != 1 {
		t.Fatal("an empty list must keep the last interfaces")
	}
}

func TestNetworkChangedBeforeStartIsKeptNotInjected(t *testing.T) {
	f := &netFake{}
	n := newNodeWith(func() backend { return f })
	if _, err := n.NetworkChanged(oneIface, "wlan0", ""); err != nil {
		t.Fatal(err)
	}
	if f.injects.Load() != 0 || !InterfacesGiven() {
		t.Fatal("before start: kept for the start, nothing injected")
	}
}

func TestNetworkChangedBadJSONSaysSoAndInjectsNothing(t *testing.T) {
	f := &netFake{}
	n := upNode(t, f)
	defer n.Stop()
	if _, err := n.NetworkChanged("not json", "wlan0", ""); err == nil {
		t.Fatal("want an error")
	}
	if f.injects.Load() != 0 {
		t.Fatal("nothing injected on a bad list")
	}
}

func TestHoldPathPingsTheHubUntilOffAndStopEndsIt(t *testing.T) {
	f := &netFake{}
	n := upNode(t, f)
	if !n.HoldPath(true, 500) || !n.Holding() {
		t.Fatal("hold not on")
	}
	time.Sleep(1300 * time.Millisecond)
	if f.pings.Load() < 2 {
		t.Fatalf("pings %d, want >= 2", f.pings.Load())
	}
	f.failPing.Store(true)
	time.Sleep(600 * time.Millisecond)
	m := statusOf(t, n)
	if m["path_held"] != true || m["path_pings"].(float64) < 2 || m["path_ping_fails"].(float64) < 1 {
		t.Fatalf("status: %v", m)
	}
	n.HoldPath(false, 0)
	k := f.pings.Load()
	time.Sleep(700 * time.Millisecond)
	if f.pings.Load() != k || n.Holding() {
		t.Fatal("pings went on after off")
	}
	n.HoldPath(true, 500)
	_ = n.Stop()
	if n.Holding() {
		t.Fatal("Stop must end the hold")
	}
}

func TestStatusHasNoAddressAfterChanges(t *testing.T) {
	f := &netFake{}
	n := upNode(t, f)
	defer n.Stop()
	_, _ = n.NetworkChanged(otherIface, "wlan0", "198.51.100.1")
	if s := n.Status(); Redacted(s) != s {
		t.Fatalf("status holds an address: %s", s)
	}
}
