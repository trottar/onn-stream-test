//go:build tools

// Keeps the binding tool's runtime package in go.mod for `gomobile bind` (B286 / B287).
package tools

import _ "golang.org/x/mobile/bind"
