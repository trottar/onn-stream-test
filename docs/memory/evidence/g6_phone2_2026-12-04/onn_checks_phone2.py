"""G6-PHONE2: the onn's code paths unchanged -- G6-PHONE1's six checks, plus 7: the paused bar (its layout, and B73's
plan without the handheld choice). Read only, against HEAD (G6-PHONE1's commits). This change touches MainActivity (two
places: the stack's hook before B73's applyPausedBarPlan, and an unstack at the top of restorePausedBar), PausedBar.kt
(added after layout(), nothing removed), a new HandheldPausedStack.kt and a new G6Phone2Test.kt.
Run from the repository root (after :app:testDebugUnitTest): python3 docs/memory/evidence/g6_phone2_2026-12-04/onn_checks_phone2.py"""
import hashlib, subprocess, sys

PRE_G6 = "f52ce75b"
BASE = "HEAD"
START = [l[3:].strip() for l in open("docs/memory/evidence/g6_phone2_2026-12-04/git_status_at_start.txt") if l[3:].strip() not in ("_cowork_prompt_g6.txt", "docs/memory/evidence/g6_phone2_2026-12-04/")]   # this task's own (its folder held started_at.txt then)
NSA = "PrivyHub/app/src/main/java/streaming/NativeStreamActivity.kt"
MAIN = "PrivyHub/app/src/main/java/MainActivity.kt"
MANIFEST = "PrivyHub/app/src/main/AndroidManifest.xml"


def git(*a):
    return subprocess.run(["git", *a], capture_output=True, text=True, check=True).stdout


def nsa_element(text):
    lines = text.splitlines(keepends=True)
    i = next(k for k, l in enumerate(lines) if "NativeStreamActivity" in l)
    s = i
    while "<activity" not in lines[s]:
        s -= 1
    e = i
    while not ("/>" in lines[e] or "</activity>" in lines[e]):
        e += 1
    return hashlib.sha256("".join(lines[s:e + 1]).encode()).hexdigest()[:16]


allchanged = git("diff", "--name-only", BASE).splitlines() + git("ls-files", "--others", "--exclude-standard").splitlines()
other = sorted(p for p in allchanged if any(p == s or p.startswith(s.rstrip("/") + "/") for s in START))
changed = [p for p in allchanged if p not in other]
fails, out = [], []
pre, now = nsa_element(git("show", f"{PRE_G6}:{MANIFEST}")), nsa_element(open(MANIFEST, encoding="utf-8").read())
out.append(f"1 manifest NativeStreamActivity element vs pre-G6: {pre} {now} {'EQUAL' if pre == now else 'DIFFERENT'} | manifest changed by PHONE2: {'yes' if MANIFEST in changed else 'no'}")
if pre != now or MANIFEST in changed:
    fails.append("1")
src = open(NSA, encoding="utf-8").read()
hooks = ["protected open val streamOrientation: Int get() = ActivityInfo.SCREEN_ORIENTATION_LANDSCAPE",
         "protected open fun wrapStreamLayer(streamLayer: FrameLayout): View = streamLayer",
         "protected open fun exemptFromPointerGuard(event: MotionEvent): Boolean = false",
         "protected open fun connectedPadDevices(): List<PadDevice> = AndroidPadDevice.connected()",
         "protected open fun onPlayersOpened(selfRestart: Boolean) {}", "protected open fun onGameplayReleased() {}",
         "protected open fun putHandheldReport(report: JSONObject) {}", "protected open fun onGameSystem(system: String?) {}",
         "protected open fun onGameWidescreen(widescreen: Boolean?) {}",
         "protected open fun pausedFramePreview(source: Bitmap): Bitmap =\n        Bitmap.createScaledBitmap("]
ok_hooks = sum(1 for h in hooks if h in src)
out.append(f"2 NativeStreamActivity changed by PHONE2: {'yes' if NSA in changed else 'no'} | hook defaults today's: {ok_hooks}/{len(hooks)}")
if NSA in changed or ok_hooks != len(hooks):
    fails.append("2")
for f in ("PrivyHub/app/src/main/java/streaming/PadSlots.kt", "PrivyHub/app/src/main/java/streaming/PointerGuard.kt"):
    same = git("diff", "--name-only", PRE_G6, "--", f).strip() == ""
    out.append(f"3 {f.rsplit('/', 1)[1]} {'unchanged since pre-G6' if same else 'CHANGED'}")
    if not same:
        fails.append("3")
main = open(MAIN, encoding="utf-8").read()
inside = "if (useHandheldGameScreen()) HandheldStreamActivity::class.java else NativeStreamActivity::class.java" in main
d = git("diff", "-U0", BASE, "--", MAIN)
hunks = d.count("\n@@ ")
removed = [l for l in d.splitlines() if l.startswith("-") and not l.startswith("---")]
added = [l[1:] for l in d.splitlines() if l.startswith("+") and not l.startswith("+++")]
guards = ["        if (!useHandheldGameScreen()) {",
          "        if (applyHandheldPausedStack(fourButtons)) {",
          "        handheldPausedStack?.restore()"]
g_ok = all(g in added for g in guards) and "handheldMenuFit == null) return" in main
out.append(f"4 MainActivity changed by PHONE2: {'yes' if MAIN in changed else 'no'} | hunks {hunks}, lines removed {len(removed)}, added {len(added)} | the stack behind useHandheldGameScreen(), B73's code after it unchanged: {'OK' if g_ok else 'NO'} | earlier G6 statements still inside: {'OK' if inside else 'NO'}")
if removed or not g_ok or not inside:
    fails.append("4")
LAYOUT = "PrivyHub/app/src/main/res/layout/activity_main.xml"
lay_same = LAYOUT not in changed
no_listener = "setOnApplyWindowInsetsListener" not in main and "fitsSystemWindows" not in main
geo = open("PrivyHub/app/src/main/java/streaming/HandheldInput.kt", encoding="utf-8").read()
cols = "            tvGuideList -> 1\n" in geo and "            else -> 3\n" in geo
card = "        } else {\n            layoutParams.width =\n                dp(300)\n        }" in main
import xml.etree.ElementTree as ET
r = ET.parse("PrivyHub/app/build/test-results/testDebugUnitTest/TEST-com.safeiot.privyhub.streaming.G6Phone1Test.xml").getroot()
tv_test = any(c.get("name") == "theTvMenuIsUnchanged" and len(c) == 0 for c in r.iter("testcase"))
out.append(f"6 the TV's menu: layout (top bar 104/112/122/104 dp, 16 dp padding) unchanged: {'yes' if lay_same else 'NO'} | columns 3 / guide list 1 as today: {'OK' if cols else 'NO'} | card 300 dp otherwise: {'OK' if card else 'NO'} | no insets listener or fitsSystemWindows in MainActivity: {'OK' if no_listener else 'NO'} | G6Phone1Test.theTvMenuIsUnchanged passed: {'yes' if tv_test else 'NO'}")
if not (lay_same and cols and card and no_listener and tv_test):
    fails.append("6")
PB = "PrivyHub/app/src/main/java/streaming/PausedBar.kt"
pd = git("diff", "-U0", BASE, "--", PB)
pb_removed = [l for l in pd.splitlines() if l.startswith("-") and not l.startswith("---")]
pb_src = open(PB, encoding="utf-8").read()
before_layout_same = git("show", f"{BASE}:{PB}").split("    fun parse(")[0] == pb_src.split("    // ---- G6-PHONE2")[0]
def passed(cls, names):
    rr = ET.parse(f"PrivyHub/app/build/test-results/testDebugUnitTest/TEST-com.safeiot.privyhub.streaming.{cls}.xml").getroot()
    ok = {c.get("name"): len(c) == 0 for c in rr.iter("testcase")}
    return all(ok.get(n) for n in names) if names else (int(rr.get("failures")) + int(rr.get("errors")) == 0 and int(rr.get("tests")) > 0)
b73 = passed("B73PausedBarTest", None)
w = passed("G6Phone2Test", ["withoutTheHandheldChoiceTheBarIsTodaysAtEveryWidth"])
out.append(f"7 the paused bar: layout's now-playing bar unchanged: {'yes' if lay_same else 'NO'} | PausedBar.kt lines removed {len(pb_removed)}, plan()/layout() as before: {'OK' if before_layout_same else 'NO'} | B73PausedBarTest all passed: {'yes' if b73 else 'NO'} | G6Phone2Test.withoutTheHandheldChoiceTheBarIsTodaysAtEveryWidth passed: {'yes' if w else 'NO'}")
if pb_removed or not before_layout_same or not b73 or not w or not lay_same:
    fails.append("7")
hub = [p for p in changed if p.startswith(("companion/", "tools/", "data/"))]
out.append(f"5 companion/, tools/ and data/ changed by PHONE2: {'yes ' + str(hub) if hub else 'no'}")
out.append(f"  another session's uncommitted files, present at this task's start and not touched by it: {other}")
if hub:
    fails.append("5")
code = sorted(p for p in changed if p.startswith("PrivyHub/"))
out.append(f"PHONE2's code change: files {code}")
out.append("ALL SEVEN OK" if not fails else "FAILED: " + ", ".join(fails))
print("\n".join(out))
sys.exit(1 if fails else 0)
