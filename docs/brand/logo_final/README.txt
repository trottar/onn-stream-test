PrivyHub logo - FINAL: the balanced version, tidied

What changed from the artwork as drawn
  - the four white window panes are gone
  - the H's crossbar is heavier (the doorway starts a little lower) and flat on top (the small dip under
    the Wi-Fi dot is gone), so the house still reads as an H
  - "rivy" is on the same baseline and at the same size as "ub" (it sat 11 px high and 11 % smaller)
  - the app icon leaves the outer house outline off (phone launchers crop icons to their own shape)
  - tidy only, same look: each Wi-Fi arc is an even band between true circles with matching ends, the
    dot is a true circle, and the wordmark's P sits on the same baseline as the letters (it was 4 px high)
Unchanged: the house itself - roof, chimney, gables, upright - the Wi-Fi sign, the hat-and-glasses P,
the colours, and the outer house outline on the full mark.
The plain redraw is in privyhub-logo.zip; the fuller redesign of the H is in privyhub-logo-revised.zip.

Colours
  cyan   #00F0FF   (measured from the artwork)
  white  #FFFFFF
  on light backgrounds: #0B0B0F in place of white, #00A9B8 in place of cyan (the bright cyan vanishes on white)

masters/svg/   scalable originals, transparent background
  privyhub-mark*.svg       the two-letter mark as drawn, with the house outline
  privyhub-icon*.svg       the same without the outline - what the app icon uses
  privyhub-wordmark*.svg   the full word
  privyhub-tv-banner.svg   the word on black, 16:9
  suffixes: (none) for dark backgrounds, -on-light, -mono-white, -mono-black
masters/png/   the same as pictures: transparent, on black, on white

android/res/   drop-in replacements, same names the app uses today
  drawable/ic_launcher_foreground.xml, ic_launcher_background.xml, ic_launcher_monochrome.xml
  mipmap-anydpi-v26/ic_launcher.xml, ic_launcher_round.xml
  mipmap-*/ic_launcher.webp, ic_launcher_round.webp      (only used below Android 8)
  drawable-*/banner.png                                   (TV launcher banner, 320x180 at xhdpi)


To wire in: replace the files under PrivyHub/app/src/main/res with android/res, and add
  android:banner="@drawable/banner"
to the <application> tag in AndroidManifest.xml so TV launchers show the wordmark tile.
The house outline is left off the app icon on purpose: phone launchers crop icons to their own shape.

store/play-icon-512.png   512 px store listing icon
preview.png               everything on one sheet
