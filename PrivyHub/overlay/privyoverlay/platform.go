package privyoverlay

// B292: what an embedded node needs to run inside an Android app, done the way the overlay's own Android client
// does it (tailscale-android at tag 1.106.3-tcd47bbd27-gec244c7a1, which builds on tailscale.com v1.106.3, our pin):
//
//  1. The network interfaces without netlink. Android 11 and later refuse an app a netlink route socket (SELinux:
//     `avc: denied { bind } … netlink_route_socket`, the onn on 12-02), and Go's net.Interfaces uses one. The client
//     registers a getter (`netmon.RegisterInterfaceGetter`) fed by Android's own list (Java's NetworkInterface, sent
//     as JSON: `libtailscale/net.go` getInterfaces, `ifaceparse`). Ours: SetInterfaces below, the same JSON shape.
//  2. The default route's interface and gateway. Android hides /proc/net/route from apps; the client tells the
//     monitor from Android's LinkProperties (`netmon.UpdateLastKnownDefaultRouteInterface`,
//     `UpdateLastKnownDefaultGateway`). Ours: SetDefaultRoute (platform_android.go).
//  3. Names with no resolver file. Android has no /etc/resolv.conf; Go on GOOS=android prefers the cgo resolver
//     (bionic's, through the system's resolver daemon) — net/conf.go, "DNS requests don't work on Android, so prefer
//     the cgo resolver" — and gomobile builds with cgo (the built library links bionic's libc). Nothing to add.
//  4. The folders. The client sets XDG_CACHE_HOME, XDG_CONFIG_HOME and HOME under its data folder
//     (`libtailscale/backend.go` start) and `paths.AppSharedDir`; Go's os.TempDir on Android is /data/local/tmp,
//     which an app cannot write, so TMPDIR too. Ours: Prepare.
//  5. Not needed here: the VPN service, its socket protection and TUN (the client is a VPN app; ours is a userspace
//     node in the app's own process), log upload (compiled out), Taildrop, system policy.
//
// Parts adapted from tailscale-android, Copyright (c) 2020 Tailscale & AUTHORS, BSD 3-Clause (its notice is in the
// app's open-source licences: assets/open_source_notices.txt).

import (
	"encoding/json"
	"errors"
	"net"
	"net/netip"
	"os"
	"path/filepath"
	"strings"
	"sync"

	"tailscale.com/net/netmon"
	"tailscale.com/paths"
)

type addrJSON struct {
	IP        string `json:"ip"`
	PrefixLen int    `json:"prefixLen"`
}

type ifaceJSON struct {
	Name      string     `json:"name"`
	Index     int        `json:"index"`
	MTU       int        `json:"mtu"`
	Up        bool       `json:"up"`
	Broadcast bool       `json:"broadcast"`
	Loopback  bool       `json:"loopback"`
	PointToPt bool       `json:"pointToPoint"`
	Multicast bool       `json:"multicast"`
	Addrs     []addrJSON `json:"addrs"`
}

var (
	ifMu        sync.Mutex
	ifList      []netmon.Interface
	ifSet       bool
	ifRegister  sync.Once
	errNotJSON  = errors.New("overlay: interfaces: not a JSON list")
	preparedDir string
)

// parseInterfaces turns the app's JSON (Java's NetworkInterface list) into the monitor's interfaces.
// Adapted from tailscale-android's libtailscale/ifaceparse.
func parseInterfaces(s string) ([]netmon.Interface, error) {
	s = strings.TrimSpace(s)
	if s == "" {
		return nil, nil
	}
	if !strings.HasPrefix(s, "[") {
		return nil, errNotJSON
	}
	var in []ifaceJSON
	if err := json.Unmarshal([]byte(s), &in); err != nil {
		return nil, errNotJSON
	}
	out := make([]netmon.Interface, 0, len(in))
	for _, it := range in {
		if it.Name == "" {
			continue
		}
		nif := netmon.Interface{Interface: &net.Interface{Name: it.Name, Index: it.Index, MTU: it.MTU}, AltAddrs: []net.Addr{}}
		for _, f := range []struct {
			on   bool
			flag net.Flags
		}{{it.Up, net.FlagUp}, {it.Broadcast, net.FlagBroadcast}, {it.Loopback, net.FlagLoopback},
			{it.PointToPt, net.FlagPointToPoint}, {it.Multicast, net.FlagMulticast}} {
			if f.on {
				nif.Flags |= f.flag
			}
		}
		for _, a := range it.Addrs {
			ip, err := netip.ParseAddr(a.IP)
			if err != nil {
				continue
			}
			raw := net.IP(ip.AsSlice())
			bits := 128
			if ip.Is4() {
				bits = 32
			}
			switch {
			case ip.Zone() != "":
				nif.AltAddrs = append(nif.AltAddrs, &net.IPAddr{IP: raw, Zone: ip.Zone()})
			case a.PrefixLen < 0 || a.PrefixLen > bits:
				nif.AltAddrs = append(nif.AltAddrs, &net.IPAddr{IP: raw})
			default:
				nif.AltAddrs = append(nif.AltAddrs, &net.IPNet{IP: raw, Mask: net.CIDRMask(a.PrefixLen, bits)})
			}
		}
		out = append(out, nif)
	}
	return out, nil
}

// SetInterfaces gives the node the device's interfaces (Java's NetworkInterface list as JSON) so it never asks the
// kernel over netlink. Call before Start and again when the network changes. Returns the number of interfaces.
func SetInterfaces(jsonList string) (int, error) {
	list, err := parseInterfaces(jsonList)
	if err != nil {
		return 0, err
	}
	ifMu.Lock()
	ifList, ifSet = list, true
	ifMu.Unlock()
	ifRegister.Do(func() { netmon.RegisterInterfaceGetter(currentInterfaces) })
	return len(list), nil
}

func currentInterfaces() ([]netmon.Interface, error) {
	ifMu.Lock()
	defer ifMu.Unlock()
	return append([]netmon.Interface(nil), ifList...), nil
}

// InterfacesGiven says whether SetInterfaces has been called (the app's start checks it on Android).
func InterfacesGiven() bool {
	ifMu.Lock()
	defer ifMu.Unlock()
	return ifSet
}

// Prepare makes the node's folders under the app's private files and points Go's own folder lookups at them
// (HOME, XDG_CONFIG_HOME, XDG_CACHE_HOME, TMPDIR), as the overlay's Android client does. Returns the state folder.
func Prepare(filesDir string) (string, error) {
	if strings.TrimSpace(filesDir) == "" {
		return "", ErrBadArgument
	}
	base := filepath.Join(filesDir, "overlay")
	dirs := map[string]string{"state": base, "HOME": filepath.Join(base, "home"),
		"XDG_CONFIG_HOME": filepath.Join(base, "config"), "XDG_CACHE_HOME": filepath.Join(base, "cache"),
		"TMPDIR": filepath.Join(base, "tmp")}
	for _, d := range dirs {
		if err := os.MkdirAll(d, 0o700); err != nil {
			return "", errors.New("overlay: start failed [state_dir]")
		}
	}
	for k, d := range dirs {
		if k != "state" {
			_ = os.Setenv(k, d)
		}
	}
	paths.AppSharedDir.Store(base)
	ifMu.Lock()
	preparedDir = base
	ifMu.Unlock()
	return base, nil
}

// startCode is the short reason a start failed: no address, no link, no path. The app shows it on the TV, logs it
// and puts it in the next report.
func startCode(err error) string {
	if err == nil {
		return ""
	}
	t := strings.ToLower(err.Error())
	switch {
	case strings.Contains(t, "netlink"), strings.Contains(t, "route ip+net"), strings.Contains(t, "rib"):
		return "netlink_denied"
	case strings.Contains(t, "permission denied"), strings.Contains(t, "read-only file system"),
		strings.Contains(t, "no such file or directory"), strings.Contains(t, "state"):
		return "state_dir"
	case strings.Contains(t, "address already in use"):
		return "port_in_use"
	case strings.Contains(t, "interface"):
		return "interfaces"
	}
	return "start_other"
}
