# App look rules

For the look stage that follows the switching work: app icon, TV banner, colours, the logo inside the app.
Written 2026-12-05 from published research and platform guidance (sources at the end).

**Status: read by RLT on 2026-12-05 ("Looks good"); dark always decided the same day; on 2026-12-08 RLT asked for the logo and the look to be built before the trip ("There's time before thursday so try to get it done"). The look is built behind its own property and judged by RLT on the devices.**

**Changed since this was written (the flow of 2026-12-08):** there is no Move to; a thing playing on another device is shown by one small row under the top buttons, and the row opens a menu (a game's: Switch here, Save, Load, End; a movie's: Switch here, Restart, Stop); only the device that is playing shows the NOW PLAYING card. The concept picture `privyhub-look-concept-2.png` is drawn for that flow. The app carries its own typeface, Inter (open licence, OFL 1.1), so every device shows the same letters.
The look itself is judged by RLT from pictures. Only the measurable checks in section 6 are gates.
Where a figure comes from my own calculation or my own judgement, it says so.

## 1. What the research says, and the rule it gives us

| Finding | Where it comes from | Rule for PrivyHub |
|---|---|---|
| Three time limits: 0.1 s feels instant, 1 s keeps the train of thought, 10 s keeps attention. Between 1 s and 10 s people feel they are waiting on the machine. | Nielsen, "Website Response Times" | Every press is answered on screen inside 0.1 s (the highlight moves, the button shows pressed). Anything longer than 1 s says what is happening. This is why the "moving" bar has a 1.0 s bound and the switch a 3.0 s budget. |
| Under about 0.4 s neither side feels it is waiting on the other. | Doherty threshold (Laws of UX) | Menu moves, opening a panel and closing one stay under 0.4 s. No animation may make an action slower than that. |
| Showing the work being done during a wait raises how much people value the result, sometimes above an instant answer. Five experiments, on travel and dating websites. | Buell and Norton, "The Labor Illusion" (2011) | A wait that cannot be removed names its real stage in plain words ("Saving your place", "Moving to the TV"). Never a bare spinner, never a made-up stage, never an added delay. |
| An experience is remembered by its strongest moment and by its end, not its average. | Peak-end rule (Laws of UX) | Endings get the most care: leaving a game, a switch away, a failure. Each ends on a clear screen that says the place was saved and what happens next. No silent endings. |
| People see a good-looking product as easier to use. | Aesthetic-usability effect (Laws of UX) | The polish is worth doing for a product that has to sell. It also hides faults from testers, so it never replaces a measured check. |
| People expect a new product to work like the ones they already use. | Jakob's law (Laws of UX) | The TV box behaves like a TV launcher and a console menu: arrows move, Select chooses, Back goes back. Phone and tablet behave like ordinary Android apps. |
| More choices and more complex choices take longer to decide. | Hick's law (Laws of UX) | One main action per screen. Lists show what can be done now; a thing that cannot be done says why in a few words. |
| A target is reached faster when it is larger and nearer. | Fitts's law (Laws of UX) | On touch screens the main action is the largest thing and sits where a thumb rests. |
| The one item that differs from its neighbours is the one noticed and remembered. | Von Restorff effect (Laws of UX) | Cyan means one thing only: "this is where you are, this is the main action". One cyan thing per screen. |
| The first and last items of a list are remembered best. | Serial position effect (Laws of UX) | "Continue" comes first. The least-used item comes last, not in the middle. |
| Things close together, or inside one bounded area, are read as a group. | Laws of proximity and common region (Laws of UX) | Settings are grouped in panels by subject, with space between groups instead of lines. |
| Some complexity cannot be removed, only moved. | Tesler's law (Laws of UX) | The hub carries the complexity. The screen never shows an address, a technical word or a setting a person cannot judge. |
| Google's research for its 2025 design update: 46 studies, more than 18,000 people. In an eye-tracking study of 10 apps, key actions were found up to four times faster in the bolder designs. Older users caught up with younger ones. But breaking familiar patterns lowered usability, and removing text labels lowered usability. | Google Design, Material 3 Expressive research | The one main action is bigger and bolder than everything else. Every button keeps its words. Nothing familiar is rearranged for effect. |

## 2. Colours

**Dark always: decided by RLT on 2026-12-05 ("Dark mode is preferred for app").** The app no longer follows the device's light or dark setting. Three reasons from this research:
Android's TV guidance builds from dark themes; the logo is drawn for dark; and the logo's own on-light cyan
reaches only 2.85:1 on white, under the 3:1 floor for controls and the 4.5:1 floor for text.

Guidance used:
- Dark surfaces are a very dark grey, not a strong black (Google's dark-theme material gives `#121212` for the lowest layer).
- Pure white text on a dark background appears to bleed. Use white at 87% for main text, 60% for secondary, 38% for disabled.
- Strongly saturated colours appear to vibrate against dark backgrounds. So a saturated accent is used in small amounts.
- Depth is shown by lighter surfaces, not by shadows.
- Text needs 4.5:1 contrast; large text (18 pt, or 14 pt bold) needs 3:1; controls, icons and the focus mark need 3:1 (WCAG).

Palette proposed, with contrast calculated here (WCAG formula):

| Use | Colour | Contrast |
|---|---|---|
| Background | `#0B0B0F` (the logo's near-black) | — |
| Raised surface, one step | `#1A1A20` | my choice of step; to be judged in pictures |
| Main text | white at 87% | 14.75:1 on the background |
| Secondary text | white at 60% | 7.26:1 |
| Disabled text | white at 38% | 3.53:1 (disabled text is exempt from the floor) |
| Accent: focus, selected, main action | `#00F0FF` (the logo's cyan) | 13.95:1 on the background |
| Words on a cyan button | `#0B0B0F` | 13.95:1. **White on cyan is 1.41:1 and is never used.** |
| Warning | `#FF5252` (already in the app) | 6.16:1 |
| Caution | `#FFC107` (already in the app) | 12.05:1 |

Two things the calculation found in today's app:
- The outline of an ordinary button (`#505050`) reaches about 2.4:1 to 2.6:1 against the background, under the 3:1 floor. The look stage raises it.
- The selected blue (`#00C2FF`) is not the logo's cyan. It becomes `#00F0FF`.

Because the cyan is fully saturated, it is used for outlines, small fills and single words — not for large filled areas and not for paragraphs.
A state is never shown by colour alone: selected also has a mark or a shape change (this last rule is standard accessibility practice; I did not re-read its source today).
While a game is playing, the surround stays pure black and nothing of the app's look is on screen.

## 3. The TV box

- Design for a viewer about 3 m away: large text, few things per screen, little reading.
- Canvas 960 x 540 dp. Keep everything at least 48 dp from the sides and 27 dp from top and bottom (the 5% margin; the same page's grid leaves 58 dp at the sides). No text or control may be cut by the screen edge.
- Exactly one thing is highlighted at every moment, and it is the strongest thing on screen.
- The highlight uses more than one cue: a cyan outline plus a small growth (Android's defaults are 1.025, 1.05 and 1.1 times) and, where it helps, a lighter surface.
- The outline is at least 2 px thick all round and at least 3:1 against what it replaces.
- A press shows a pressed state at once and until the button is released.
- Everything works with the five-way remote and with a game pad. Back leads back, and from the top screen to the TV's home.
- Banner: 320 x 180, carrying the app's name. The wordmark banner already made meets this (checked today: 320 x 180).
- Type: one plain sans-serif, no thin strokes, no decorative faces.

## 4. Phone and tablet

- Icon: layers 108 x 108 dp, the artwork inside the centre 66 x 66 dp, plus a single-colour layer for themed icons. The icon files already made follow this (checked today: 108 dp layers, artwork 47 x 55 dp, centred).
- Launch screen: the system shows the app icon by itself from Android 12. No added branding picture and no added delay. (The source page was only partly readable; treat the detail as lower confidence.)
- Touch targets: WCAG's floor is 24 x 24 px. I would hold 48 dp, Android's usual convention; that figure is from my own knowledge, not re-read today.
- The same palette, the same words and the same order of actions as the TV box, so a person moving between devices relearns nothing.

## 5. Starting, switching and casting

- Inside 0.1 s of the press: the pressed state.
- Inside 1.0 s: a named stage on screen. Never "Reconnecting…" for a move the person asked for.
- The stage words are true to what the hub is doing at that moment, in the person's words: "the TV", "the phone", "the tablet".
- The logo may sit on these between-screens, small and still. No animation that outlasts the wait.
- The end of a move is the picture itself. Nothing stays on top of the game once it is running.
- A failure ends on a screen that says what happened, that the place is saved, and the one thing to do next.

## 6. Checks that can be measured (the only gates)

1. Every text colour against its background: 4.5:1 or better, calculated from the palette values in a test.
2. Every control outline and the focus outline: 3:1 or better, calculated the same way.
3. No white text on cyan anywhere.
4. TV layout at 960 x 540 dp: no view inside the 48 dp / 27 dp margin.
5. After every arrow press on every screen: exactly one view has focus.
6. Every button has words (no icon-only buttons).
7. The TV banner is 320 x 180 and the manifest names it.
8. With the look turned off, the app is byte for byte today's. The look goes behind its own property like every other change.

Timing of the highlight (0.1 s) and of panels (0.4 s) is recorded where the emulator can measure it and reported as "not measured" where it cannot. It is not a gate.

## 7. What this research did not establish

- Skeleton screens against spinners: the main source could not be read today, so no rule is taken from it.
- Colour and emotion ("blue means trust" and similar): not researched, not used. The cyan is chosen because it is the logo's.
- The Laws of UX entries are rules of thumb that summarise older studies; I read the summaries, not the studies.
- The Material 3 Expressive figures are Google's own research on Google's own design.
- Several Android pages were only partly readable (adaptive icons, launch screen, TV quality list); the figures taken from them are marked or are long-standing ones.

## Sources

- Nielsen, Website Response Times: https://www.nngroup.com/alertbox/response-times.html
- Laws of UX: https://lawsofux.com/index.md
- Buell and Norton, The Labor Illusion: https://pubsonline.informs.org/doi/fpi/10.1287/mnsc.1110.1376
- Google Design, Material 3 Expressive research: https://design.google/library/expressive-material-design-google-research
- Google Design, Material dark theme: https://design.google/library/material-design-dark-theme
- Google codelab, dark theme with Material: https://codelabs.developers.google.com/codelabs/design-material-darktheme/
- WCAG 2.2, contrast (minimum): https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum
- WCAG 2.1, non-text contrast: https://www.w3.org/WAI/WCAG21/Understanding/non-text-contrast.html
- WCAG 2.2, what is new (focus appearance, target size): https://www.w3.org/WAI/standards-guidelines/wcag/new-in-22/
- WebAIM WCAG 2.2 checklist: https://webaim.org/standards/wcag/wcag22
- Android TV, design for TV: https://developer.android.com/design/ui/tv/guides/foundations/design-for-tv
- Android TV, layouts: https://developer.android.com/design/ui/tv/guides/styles/layouts
- Android TV, focus system: https://developer.android.com/design/ui/tv/guides/styles/focus-system
- Android TV, colour system: https://developer.android.com/design/ui/tv/guides/styles/color-system
- Android TV, typography: https://developer.android.com/design/ui/tv/guides/styles/typography
- Android TV app quality: https://developer.android.com/docs/quality-guidelines/tv-app-quality
- Android adaptive icons: https://developer.android.com/develop/ui/views/launch/icon_design_adaptive
- Android launch screen: https://developer.android.com/develop/ui/views/launch/splash-screen
