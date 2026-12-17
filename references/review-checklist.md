# Review checklist

The final verification pass from `SKILL.md` step 7. Code that looks right in the editor often renders wrong, and motion bugs only show up between frames. Work through this in order:

1. the static audit;
2. the render matrix;
3. the motion frames;
4. the visual design check;
5. the report.

Stop after three fix rounds.

Numbers marked *(sourced)* come from WCAG 2.2 (see `accessibility.md`). Numbers marked *(judgment)* are this skill's defaults.

Contents:
1. Run the static audit
2. The render matrix
3. Motion failure shapes
4. Visual design check
5. Playwright: reduced motion, RTL and a filmstrip
6. Bounded rounds and what to report

---

## 1. Run the static audit

```
python3 scripts/audit_motion.py <files or folders>
python3 scripts/audit_motion.py src/ --format json   # machine-readable
python3 scripts/audit_motion.py --self-test          # check the script itself
```

**What it scans.**
- **File types:** `.css`, `.scss`, `.html`, `.htm`, `.js`, `.mjs`, `.jsx`, `.ts`, `.tsx`, `.vue` and `.svelte`.
- **Skipped:** `node_modules`, build output and minified files.
- **One project per run.** All files in a run count as one set. A `prefers-reduced-motion` guard anywhere in the set satisfies the reduced-motion check, so mixing two projects hides mistakes.

**Output.**
- Text format prints one finding per issue, as `path:line: severity: rule: message`, followed by a `fix:` line. A summary line comes last.
- Severities are `error`, `warn` and `info`.
- **Exit codes:** 1 if there is any `error`, 0 otherwise, and 2 for usage errors.
- **Exit 0 is not a clean result.** Only the most harmful findings (currently missing reduced motion and scroll hijacking) are errors. Read every `warn` and `info` line too.

**The rules are regex heuristics, not a parser.** Treat each finding as a prompt to look. Fix it, or state in your report why it is acceptable.

| Rule | What it catches | Usual fix |
|---|---|---|
| `transition-all` | `transition: all` (CSS or a utility class) | List the properties that change, so layout properties and unexpected ones don't animate. |
| `layout-property-animation` | Transitions or keyframes on `width`, `height`, `top`, `left`, `margin`, `padding`, `font-size`, or their logical forms (`inline-size`, `block-size`, `inset-*`, `margin-inline-*`) | `translate`/`scale`, FLIP or View Transitions (`performance.md` §3). For height-to-auto, use the disclosure recipe. |
| `missing-reduced-motion` | Motion in the set with no reduced-motion handling anywhere | Add the `--motion` switch from `tokens.css` and multiply distances by it (`motion-system.md` §9). |
| `scroll-hijack` | `wheel`/`touchmove` listeners that call `preventDefault`, or a locked document scroll driven by script | Keep scroll native. Drive effects from scroll position, and pin with `position: sticky`. |
| `infinite-without-pause` | Endless CSS or library animations with no pause path in the set | Add a visible pause control, and pause when off-screen or the tab is hidden (`motion-system.md` §10). |
| `physical-direction-no-rtl` | Horizontal `translate`, `x` or `transform-origin` with no `--dir`, `:dir(rtl)` or direction check | Multiply by `--dir`, or flip origins with `:dir(rtl)` (`motion-system.md` §8). |
| `split-joined-script` | Per-character splitting (`split('')`, spread, char-split plugins) | Split by word or line with `Intl.Segmenter`, or reveal whole lines with `clip-path`. |
| `will-change-static` | `will-change` on broad or non-state selectors | Set it just before an animation and remove it after (`performance.md` §4). |
| `hover-not-gated` | `:hover` transform rules with no `(hover: hover)` media query in the set | Wrap hover motion in `@media (hover: hover) and (pointer: fine)`. |
| `opacity-zero-reveal-without-fallback` | Reveals that start at `opacity: 0` and need script to appear | Hide only when JS runs (a `.js` class on `<html>`), or add `<noscript>` styles or `@starting-style`. |

---

## 2. The render matrix

Render the real page in a browser (Playwright, a dev server, or a screenshot tool). The full cross-product is too much. Run a base pass, then each mode once.

**Base pass:** widths **375, 768 and 1440 px** *(judgment)*, default settings, light scheme. Then run the passes below at 375 px unless noted.

| Pass | How | Look for |
|---|---|---|
| Dark scheme | `colorScheme: 'dark'` | Contrast in both schemes, hard-coded colours, images or shadows that disappear |
| Reduced motion | `reducedMotion: 'reduce'` | No slides, zooms or parallax. Fades still work. Every reveal shows its final state. Loops paused or still. |
| RTL | `dir="rtl"` on `<html>` | Mirrored layout. Directional motion enters from the inline end. Arrows and chevrons flipped. Joined scripts unbroken. |
| Keyboard only | Tab, Shift+Tab, Enter, Space, Escape, arrows | Order, visible focus, nothing hidden is reachable, Escape closes and focus returns (`accessibility.md` §9) |
| 200% zoom | Browser zoom at the 1440 width | No clipped or overlapping text *(sourced: SC 1.4.4)* |
| 320 px reflow | Viewport 320 CSS px wide | No horizontal scroll outside 2-D content *(sourced: SC 1.4.10)* |
| Slow CPU | DevTools CPU throttling at 4× or 6× *(judgment)* while you trigger each animation | Dropped frames, late feedback after clicks, Layout or Paint work inside animation frames (`performance.md` §9) |

Check the console for errors in every pass. A motion script that throws is the usual cause of stuck invisible content.

---

## 3. Motion failure shapes

Judge motion from several frames, not one screenshot. Use the filmstrip in §5 or the browser's animation inspector at reduced speed. Each shape below has a typical cause and fix.

| Shape | What you see | Typical cause | Fix |
|---|---|---|---|
| **Entrance replays on existing content** | A card already on screen fades up again on scroll-back, resize, filter change or re-render | A class toggled both ways by `IntersectionObserver`; a keyframe animation restarted by a re-mount or a changed React `key` | Track "has entered". Unobserve after the first entry. Keep keys stable. `@starting-style` fires only on first render (`motion-system.md` §5). |
| **Cross-fade dip** | Mid-transition, the swapped area goes briefly lighter or darker, or the background shows through | Old fading out and new fading in with eased curves, so their opacities sum to well under 1 at the midpoint | Keep the incoming layer opaque underneath and fade only the outgoing one. Or blend both with `mix-blend-mode: plus-lighter` inside an isolated group, as view transitions do by default. Use the same duration and easing on both. |
| **Lingering old layer** | The leaving element is still visible, overlapping, after the new one has settled | Exit longer than the entrance. Exit element never removed. Missing exit wiring in the library. | Exits use the shorter exit tokens (`--dur-state-exit`, `--dur-overlay-exit`). Take the leaving element out of flow (`position: absolute`) during the overlap. Remove it, or set `inert`, when the exit ends. |
| **Z-order swap at the end** | An element pops above or below a neighbour on the last frame | An animated `transform`, `opacity < 1` or `will-change` creates a stacking context only while animating. Or `z-index` is changed at the end. | Give the element its final `z-index` and stacking context (`isolation: isolate`) at rest as well as in motion. For view transitions, set `z-index` on the matching `::view-transition-group()`. |
| **Shadow or blur jump** | The shadow or blur snaps at the first or last frame. Text looks soft, then sharpens. | `filter` or `box-shadow` lists that don't match between states (different functions, order, count, or inset vs outset), which interpolate discretely. A promoted layer rasterizing differently. | Use the same function list in the same order at both ends. Animate the `opacity` of a pseudo-element that holds the big shadow. Remove `will-change` after. Avoid `scale` on text-heavy elements. |
| **Unplanned overshoot** | The element passes its target and settles back when the motion plan said nothing about bounce | A spring with bounce or damping ratio below 1. A `cubic-bezier` with a y value above 1. | Use critically damped springs (`bounce: 0`) and the `tokens.css` easings, none of which overshoot (`motion-system.md` §3–4). |
| **End-state jump** | The last frame snaps to a different position, size or colour | Keyframes that end somewhere other than the static style. `animation-fill-mode: forwards` masking a mismatch. JS writing a different final value after `finished`. | Write entrance keyframes with only a `from` block, so the end is the static style. Compare the 75% and 100% frames. |
| **Layout shift from animation** | Neighbours move while something animates, or after it ends | Animated `height`, `margin` or `top`. Content inserted with no reserved space. `display` flipping at the end. | Animate `transform`/`opacity`. Reserve space. Use FLIP or the disclosure recipe. Confirm in the Layout shifts track. |
| **Stuck invisible content** | A section stays blank with JS disabled, under reduced motion, after a script error, or when it starts in view | A reveal starts at `opacity: 0` and waits for script, an observer or a library that never runs | Content is visible by default. Hide it only under a JS-added class inside a `no-preference` query, and set final states in the reduced branch (`SKILL.md` step 4). |
| **Wrong direction in RTL** | In Arabic or Hebrew, "next" slides in from the left, progress grows from the left, swipes feel reversed | Physical `translate`/`x` values, `transform-origin: left`, unflipped swipe deltas, `scrollLeft` sign | Use the `--dir` multiplier, `:dir(rtl)` origins, flipped deltas, and `Math.abs(scrollLeft)` (`motion-system.md` §8). |
| **Everything slides on a language switch** | Switching `dir` at runtime makes every direction-aware element animate across the screen | Transitions on properties that use `--dir` fire when `--dir` flips | Set `dir` before first render. For a live switch, suppress transitions for that one update with a class that sets `transition: none` *(judgment; observed while testing the §5 snippet)*. |

---

## 4. Visual design check

A fast pass after the motion work. The details are in `design-foundations.md` and `direction-and-anti-slop.md`.

| Check | Pass when |
|---|---|
| **Hierarchy** | Squint at each view. One thing reads first, a second thing second, and the rest recedes. |
| **One primary action** | Each view, or each task area on Operate screens, has one visually primary button. Others are secondary or quiet. |
| **Contrast** | Every text/background token pair passes WCAG 2 ratios in light and dark. Text over imagery passes against the worst frame (`accessibility.md` §7). |
| **Spacing rhythm** | Only `--space-*` tokens are used. Gaps inside a group are smaller than gaps between groups. Section spacing is consistent. |
| **Type scale** | Only `--step-*` tokens are used. Body is at least `--step-0`. Long text is held to `--measure`. There are one or two families, each with a clear role. |
| **States present** | Default, hover, focus-visible, active, disabled, loading, empty, error and success all exist, plus long-text and zero-data cases (`SKILL.md` step 4). |
| **Copy** | Buttons say what happens ("Save changes", not "Submit"). There is no placeholder text. Errors say how to fix the problem. Empty states say what will appear and give the first action *(judgment)*. |
| **Chosen, not defaulted** | If the look sits in a cluster from `direction-and-anti-slop.md` §4, the subject earned it and the execution is specific to this subject. |
| **Finish** | On full screenshots, every section is as finished as the first screen. There are no flat placeholder-looking areas. Each of the brief's own adjectives is visible somewhere you can point to (`finish-and-review.md` §2). |

---

## 5. Playwright: reduced motion, RTL and a filmstrip

The script below renders LTR and RTL, each with and without reduced motion, and saves five frames of one interaction per combination.
- **Frame count.** Five frames *(judgment)*: 0, 25, 50, 75 and 100% of the longest running animation.
- **Why freeze, not wait.** It pauses every running animation and seeks it, so frames are deterministic. Timed screenshots of a 250 ms transition are not.
- **Why one shared clock.** Every animation is stepped to the same moment, not to the same fraction of itself. So an exit that outlasts its entrance, mismatched cross-fade durations and staggers show up as they will on screen.

```js
// filmstrip.mjs: node filmstrip.mjs <url> <trigger-selector>
import { chromium } from 'playwright';

const [url, trigger] = process.argv.slice(2);
const browser = await chromium.launch();

for (const dir of ['ltr', 'rtl']) {
  for (const reducedMotion of ['no-preference', 'reduce']) {
    const page = await browser.newPage({ viewport: { width: 375, height: 800 } });
    await page.emulateMedia({ reducedMotion }); // add colorScheme: 'dark' for the dark pass
    await page.goto(url);
    await page.evaluate((d) => {
      document.documentElement.dir = d;
      document.getAnimations().forEach((a) => a.finish()); // settle transitions the dir switch started
    }, dir);
    await page.click(trigger);
    // Freeze time-based animations (CSS transitions, CSS animations, WAAPI) and step them all
    // to one shared clock: 0/25/50/75/100 % of the longest one, so mismatched durations show.
    for (const [i, f] of [0, 0.25, 0.5, 0.75, 1].entries()) {
      await page.evaluate((f) => {
        const anims = document.getAnimations().filter((a) => a.effect && a.timeline === document.timeline);
        window.__end ??= Math.max(0, ...anims.map((a) => {
          const t = a.effect.getComputedTiming();
          return Number.isFinite(t.endTime) ? t.endTime : t.delay + t.duration; // loops: one cycle
        }));
        for (const a of anims) { a.pause(); a.currentTime = f * window.__end; }
      }, f);
      await page.screenshot({ path: `film-${dir}-${reducedMotion}-${i}.png` });
    }
    await page.close();
  }
}
await browser.close();
```

**Reading the frames:**
- **LTR vs RTL:** frame 0 of a directional entrance should start on opposite sides.
- **`reduce`:** position stays constant across all five frames, and only opacity or colour changes.
- **Frame 4 vs frame 3:** frame 4 is the settled static style. A visible jump between them is an end-state jump (§3).
- **Leftovers:** if the new state has settled by frame 2 but the old layer is still visible in frame 3, that is a lingering old layer (§3).

**Limits:**
- `document.getAnimations()` sees CSS transitions, CSS animations and Web Animations, including libraries that run on Web Animations. It does not see `requestAnimationFrame`-driven motion: JS springs and timelines in some libraries, canvas and WebGL. For those, take timed screenshots, or use the library's own pause and seek controls.
- Scroll-driven animations are skipped, because their clock is scroll position, not time. Check them by scrolling to set offsets and taking a screenshot at each.
- Looping animations count one cycle toward the shared clock.
- Setting `dir` from script is fine for a test. Real pages set it in the HTML (`accessibility.md` §8).
- This snippet was run against a test page in Chromium while this file was written. Run it in Firefox and WebKit too (`playwright.firefox`, `playwright.webkit`) when they are installed, and report it if you didn't.

---

## 6. Bounded rounds and what to report

**At most three fix rounds** *(judgment)*. These rounds cover the floor checks in this file; the independent design review has its own loop and cap (`finish-and-review.md` §5).
- **A round:** run the audit, render the passes affected by the fix, fix, and re-check.
- **After round three:** stop and report what is still wrong. Endless polishing loops tend to trade one regression for another, and the user is better served by an honest list.

**Report back in a few lines:**

```
Verified:   audit (0 errors, 2 warnings accepted: …); rendered 375/768/1440, dark,
            reduced motion, RTL, keyboard, 200% zoom; filmstrips for <interactions>
Still off:  <anything left after round 3, with where it happens>
Unverified: <see list below>
```

**Name what you did not verify.** Typical gaps:
- **Browsers:** other engines, if only Chromium ran.
- **Devices:** real phones, low-end Android and high-refresh displays.
- **Screen readers:** if none was run.
- **RTL copy:** a native-speaker read of RTL copy and of joined-script rendering in the chosen fonts.
- **Field data:** Core Web Vitals from real users. CLS field data covers Chromium users only (`performance.md` §9).
- **Audit acceptances:** any audit findings you accepted, and why.

---

## Sources

- WCAG 2.2 Recommendation (W3C), for SC 1.4.4 and 1.4.10: https://www.w3.org/TR/WCAG22/
- CSS View Transitions Module Level 1, UA stylesheet (`plus-lighter` cross-fade blending): https://drafts.csswg.org/css-view-transitions-1/
- MDN, Document.getAnimations(): https://developer.mozilla.org/en-US/docs/Web/API/Document/getAnimations
- Playwright, Page API (`emulateMedia`, `screenshot`): https://playwright.dev/docs/api/class-page
