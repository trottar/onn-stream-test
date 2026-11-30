#!/usr/bin/env python3
"""B249 (hub): PRIVYHUB_ENC_ASYNC_DEPTH=<1..64> adds `-async_depth N` to the h264_vaapi command; absent, empty or out of
range = today's argv byte for byte (B70's golden, built with `-draw_mouse 0` as the live hub does). The real
`_build_linux_ffmpeg_command` on an instance made with object.__new__ (nothing spawned), as B70's suite.

    python3 -m unittest discover -s tests/b249_waits -v
"""
from __future__ import annotations

import os
import socket
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "companion"))
import native_stream as ns  # noqa: E402

LOOP = socket.inet_ntoa(bytes([127, 0, 0, 1]))   # loopback, built here so no address literal sits in a record
TODAY = (
    "/usr/bin/ffmpeg -hide_banner -loglevel info -nostdin -vaapi_device "
    "/dev/dri/renderD128 -f x11grab -framerate 60 -draw_mouse 0 -window_id 12345 -i :0 -vf "
    "scale=1280:720:force_original_aspect_ratio=decrease:flags=fast_bilinear,"
    "pad=1280:720:(ow-iw)/2:(oh-ih)/2:black,format=nv12,hwupload -an -c:v "
    "h264_vaapi -profile:v high -b:v 7000k -maxrate 7000k -bufsize 7000k "
    "-max_frame_size 90000 -g 15 -bf 0 -payload_type 96 -f rtp "
    "rtp://" + LOOP + ":48110?pkt_size=1200"
)


def argv(value=None):
    e = {k: v for k, v in os.environ.items() if not k.startswith("PRIVYHUB_")}
    if value is not None:
        e["PRIVYHUB_ENC_ASYNC_DEPTH"] = value
    with mock.patch.dict(os.environ, e, clear=True), \
         mock.patch.object(ns.NativeStreamManager, "_linux_display", staticmethod(lambda: ":0")), \
         mock.patch.object(ns.NativeStreamManager, "_linux_vaapi_device", staticmethod(lambda: Path("/dev/dri/renderD128"))):
        m = object.__new__(ns.NativeStreamManager)
        m._apply_profile_selection()
        return " ".join(m._build_linux_ffmpeg_command(Path("/usr/bin/ffmpeg"), {"_window_id": 12345}))


class AsyncDepth(unittest.TestCase):
    def test_absent_is_today(self):
        for v in (None, "", " ", "0", "65", "-1", "yes", "1.5"):
            self.assertEqual(argv(v), TODAY, v)

    def test_set_adds_only_the_argument(self):
        for v, n in (("1", "1"), (" 2 ", "2"), ("64", "64")):
            got = argv(v)
            self.assertIn("-max_frame_size 90000 -async_depth %s -g 15" % n, got)
            self.assertEqual(got.replace(" -async_depth %s" % n, ""), TODAY)


if __name__ == "__main__":
    unittest.main()
