//go:build android

package privyoverlay

import "tailscale.com/net/netmon"

// SetDefaultRoute tells the node the default route's interface and gateway from Android's LinkProperties (apps
// cannot read /proc/net/route), as the overlay's Android client does on each network change. "" = not known.
func SetDefaultRoute(ifName, gateway string) {
	netmon.UpdateLastKnownDefaultRouteInterface(ifName)
	if gateway != "" {
		netmon.UpdateLastKnownDefaultGateway(gateway)
	}
}

// OnAndroid is true in the library built for Android.
func OnAndroid() bool { return true }
