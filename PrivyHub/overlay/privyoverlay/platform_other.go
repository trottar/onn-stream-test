//go:build !android

package privyoverlay

// SetDefaultRoute is Android's only (platform_android.go); elsewhere the monitor reads the kernel's routes itself.
func SetDefaultRoute(ifName, gateway string) {}

// OnAndroid is true in the library built for Android.
func OnAndroid() bool { return false }
