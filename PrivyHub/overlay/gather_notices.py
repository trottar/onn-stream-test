#!/usr/bin/env python3
"""B287: gathers the licence texts of every module linked into the overlay library (and the Go runtime's),
for the app's open-source licences screen (B288). Reads the module cache only; writes one text file.
Run with the B286 environment sourced:  python3 -I gather_notices.py <out.txt>"""
import json, os, subprocess, sys

here = os.path.dirname(os.path.abspath(__file__))
env = dict(os.environ, GOOS="android", GOARCH="arm64", CGO_ENABLED="1")
mods = {}
for pkg in ("./privyoverlay", "golang.org/x/mobile/bind/seq"):
    out = subprocess.run(["go", "list", "-deps", "-tags", "ts_omit_logtail", "-json=Module,Standard", pkg],
                         cwd=here, env=env, check=True, capture_output=True, text=True).stdout
    dec = json.JSONDecoder(); i = 0
    while i < len(out):
        while i < len(out) and out[i].isspace():
            i += 1
        if i >= len(out):
            break
        obj, i = dec.raw_decode(out, i)
        m = obj.get("Module")
        if m and m.get("Dir") and not m.get("Main"):
            mods[m["Path"]] = (m["Version"], m["Dir"])
goroot = subprocess.run(["go", "env", "GOROOT"], capture_output=True, text=True, check=True).stdout.strip()
gover = subprocess.run(["go", "env", "GOVERSION"], capture_output=True, text=True, check=True).stdout.strip()
mods["The Go programming language (runtime and standard library)"] = (gover, goroot)
# B292: code adapted (not linked) from the overlay's own Android client, at the tag our pin builds on; its LICENSE is
# read from the source fetched for B292 (~/privyhub_toolchains/src/tailscale-android), else the run stops.
ADAPTED = ("tailscale-android (parts adapted into privyoverlay/platform.go)", "1.106.3-tcd47bbd27-gec244c7a1",
           os.path.join(os.path.expanduser("~"), "privyhub_toolchains", "src", "tailscale-android"))
if not os.path.isfile(os.path.join(ADAPTED[2], "LICENSE")):
    sys.exit("the overlay's Android client source is not at %s (its LICENSE is needed)" % ADAPTED[2])
mods[ADAPTED[0]] = ADAPTED[1:]
NAMES = ("LICENSE", "LICENSE.md", "LICENSE.txt", "LICENCE", "COPYING", "NOTICE", "PATENTS")
parts, missing = [], []
parts.append("Open-source licences\n\nPrivyHub's overlay feature contains the software below. Each part's licence\n"
             "and notices follow, as its authors published them. Their names are not used to endorse PrivyHub.\n")
for path in sorted(mods, key=str.lower):
    ver, d = mods[path]
    found = [n for n in NAMES if os.path.isfile(os.path.join(d, n))]
    if not found:
        missing.append(path)
        continue
    for n in found:
        txt = open(os.path.join(d, n), encoding="utf-8", errors="replace").read().strip()
        parts.append("=" * 72 + "\n%s %s — %s\n" % (path, ver, n) + "=" * 72 + "\n" + txt + "\n")
with open(sys.argv[1], "w", encoding="utf-8") as f:
    f.write("\n".join(parts))
print("modules: %d; with a licence file: %d; none found: %s" % (len(mods), len(mods) - len(missing), ", ".join(missing) or "none"))
