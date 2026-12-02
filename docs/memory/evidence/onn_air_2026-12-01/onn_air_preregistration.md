# ONN AIR — pre-registration (written 2026-12-01 05:40Z, before any change and before any data)

Task: docs/memory/handoffs/ONN_AIR_TASK.md. HEAD 454b3620. The onn on F b35e7179…, no debug.privyhub.* set.

## The parts
- M0, the marking off: today's 22 lines, no dscp.conf.
- M1, the marking on: the sitting's drop-in dscp.conf, exactly "[Service]" and "Environment=PRIVYHUB_DSCP=1".
  The sitting's, not a line: no count moves. e3_state --check reads 23 while it is in.
- N, the Opal near: NOT RUN — the user answered "No" (05:39Z) to moving the Opal.
- One PS2 game, one pad, save 1 each time; 7 minutes each, told by the clock. One stream a part.
- Before each part, no game running: its drop-in in or out; daemon-reload; one restart of privyhub-companion;
  the drop-ins and lines read back. The restart keeps the home trial from drawing the part's stream (the first
  stream after a restart is never drawn); each part's home_trial row is read and written down.

## The drawn order (secrets.randbelow; not told to the user until the rules are read)
M1,M0

## The rules
- The marking is better if M1's arrivals over 50 ms (arr_last_over_50_share) are under half of M0's AND the
  user's line for M1 is no worse than M0's (smooth > frame drops). Otherwise "not shown".
- The clumps are the distance: not read (N not run).
- A part under 4 minutes is "short", not replayed, and said in the verdict.
- A line that is not plainly smooth or frame drops: recorded verbatim, then asked once which it is closer to.
- M1's dscp start row expected video.read_back 40 and pad.read_back 40; M0 no row. Read as recorded, not a rule.
- Nothing is adopted in the sitting.
