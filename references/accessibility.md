# Accessibility

The accessibility rules behind this skill's quality floor, with the motion-specific parts in detail. WCAG 2.2 Level AA is the conformance target. Some AAA criteria are listed as design targets because animation work touches them directly.

Numbers marked *(sourced)* come from the documents in the Sources list at the end. Numbers marked *(judgment)* are this skill's defaults. Browser support for newer features lives in `platform-and-libraries.md`; this file does not repeat it.

Contents:
1. WCAG 2.2 criteria that matter for UI and motion
2. Preference media features
3. Screen readers and animated content
4. Focus management
5. Keyboard
6. Target sizes
7. Contrast
8. Right-to-left accessibility
9. Quick test procedure

---

## 1. WCAG 2.2 criteria that matter for UI and motion

Paraphrased from the WCAG 2.2 Recommendation. Every level and number in this table is *(sourced: WCAG 2.2)*.

| SC | Level | What it asks | What it means for this skill |
|---|---|---|---|
| 1.4.3 Contrast (Minimum) | AA | Text at 4.5:1; large text at 3:1 | Check every token pair, including text over images, video and animated gradients (§7). |
| 1.4.4 Resize Text | AA | Text can grow to 200% without loss | Use `rem`-based `clamp()` with max ≤ 2.5 × min, as `tokens.css` does, then test at 200% zoom. |
| 1.4.10 Reflow | AA | No two-way scrolling at 320 CSS px wide | Pinned scroll stories and horizontal tracks still need to work at 320 px. |
| 1.4.11 Non-text Contrast | AA | Component boundaries, states and essential graphics at 3:1 | Applies to focus rings, input borders, toggle states and chart marks. |
| 1.4.12 Text Spacing | AA | Nothing breaks when users set line-height 1.5×, paragraph spacing 2×, letter spacing 0.12× and word spacing 0.16× the font size | Avoid fixed-height text boxes. Split-text effects must survive extra spacing. |
| 1.4.13 Content on Hover or Focus | AA | Hover or focus content can be dismissed, hovered over and stays put | Tooltips and hover previews close on Escape and don't vanish when the pointer moves onto them. |
| 2.2.1 Timing Adjustable | A | Time limits can be turned off, adjusted or extended | Treat auto-dismissing toasts that carry actions as a time limit *(judgment)*. See §3. |
| 2.2.2 Pause, Stop, Hide | A | Auto-starting movement that lasts more than 5 s, next to other content, needs pause, stop or hide | Carousels, marquees, background video, ambient loops. See `motion-system.md` §10. |
| 2.3.1 Three Flashes or Below Threshold | A | No more than 3 flashes in any 1 s | Never strobe. Avoid full-screen flashes entirely. |
| 2.3.3 Animation from Interactions | AAA | Motion triggered by interaction can be disabled unless essential | Met by the `--motion` multiplier and `prefers-reduced-motion`. Treat it as required. |
| 2.4.7 Focus Visible | AA | Keyboard focus is visible | Never remove outlines without a replacement. |
| 2.4.11 Focus Not Obscured (Minimum) | AA | The focused element is not entirely hidden by author content | Sticky headers, cookie bars and chat bubbles must not cover focus (§5). |
| 2.4.13 Focus Appearance | AAA | Indicator area at least a 2 CSS px perimeter, with 3:1 change between focused and unfocused | Use as the target. The `tokens.css` outline (2 px, offset 2 px) is built for it. |
| 2.5.8 Target Size (Minimum) | AA | 24 × 24 CSS px, or enough spacing | See §6. |
| 3.3.1 Error Identification | A | Errors are identified and described in text | Colour or a shake animation alone is not an error message. |
| 3.3.3 Error Suggestion | AA | Suggest a fix when one is known | |
| 3.3.7 Redundant Entry | A | Don't make people re-enter what they already gave | Multi-step flows keep earlier answers. |
| 3.3.8 Accessible Authentication (Minimum) | AA | No cognitive test to log in | Allow paste and password managers. |
| 4.1.3 Status Messages | AA | Status messages reach assistive tech without moving focus | Toasts, "Saved", result counts and loading states use live regions (§3). |

Two vestibular notes from the W3C Understanding document for 2.3.3:
- Parallax and non-essential scroll-triggered movement can cause dizziness, nausea and headaches.
- Scaling or panning large objects is also a trigger (MDN, prefers-reduced-motion).

---

## 2. Preference media features

| Feature | What to do | Notes |
|---|---|---|
| `prefers-reduced-motion: reduce` | Collapse distances with `--motion`. Remove parallax, zoom, spin, large slides, scroll-scrubbed movement and smooth scroll. Keep short fades and colour changes that carry meaning. | The full rule set is `motion-system.md` §9. Follow it there; don't keep a second list. |
| `prefers-contrast: more` | Solid backgrounds instead of translucency, stronger borders, thicker focus rings, no text over imagery without a scrim. | |
| `forced-colors: active` | Let system colours win. Keep focus as an `outline`, because forced colours mode sets `box-shadow` to none. Give meaning-carrying icons a real shape or text, since non-`url()` background images are also removed. | MDN, forced-colors. |
| `prefers-reduced-transparency: reduce` | Swap glass and blur surfaces for solid ones. | Not Baseline. Use it only as an extra trigger, never as the only path. |
| `prefers-color-scheme` / `color-scheme` | `tokens.css` declares `color-scheme: light dark` and uses `light-dark()`, so form controls and scrollbars follow. Check contrast in both schemes. | |

"Reduce" never means "no feedback". A blanket `0.01ms` reset on everything deletes useful state changes and can leave script-driven animations stuck half-way. Use it only as a backstop, not as the strategy.

Glass surface with a solid fallback:

```css
.glass { background: color-mix(in oklch, var(--surface) 70%, transparent); } /* translucent */

/* Each query in a comma list is evaluated on its own, so an unsupported
   feature on one side does not disable the other. */
@media (prefers-contrast: more), (prefers-reduced-transparency: reduce) {
  .glass { background: var(--surface); border: 1px solid var(--text); }
}
@media (forced-colors: active) {
  .glass { border: 1px solid CanvasText; }
}
```

---

## 3. Screen readers and animated content

Animation is visual. Assistive technology reads the DOM. Most screen-reader problems with animated UI come from the DOM saying something different from the screen.

**Status messages and toasts (4.1.3).**
- Put an empty live region in the initial markup and change its text later. MDN notes that regions created at the same moment as their content are often not announced.
- Use `role="status"` (polite) for confirmations, result counts and "Saved". Use `role="alert"` only for errors that need attention now. It interrupts.
- Animate the visual toast however the recipe says, but keep the live-region element in the DOM permanently. Inserting and removing the region itself is unreliable.
- Auto-dismissing toasts *(judgment)*: pause the dismiss timer while the toast is hovered or holds focus. Never make a toast the only place an action lives (Undo, Retry). Keep the message reachable afterwards, for example inline next to the thing that changed.

```html
<div class="toast-region" role="status"></div>  <!-- present at load, empty -->
```

**Decorative animated copies.** Split text, marquee duplicates and count-up digits produce DOM that reads badly: letter by letter, twice, or as a stream of numbers.
- Give assistive tech the real text once, in a visually hidden element, and hide the animated copy with `aria-hidden="true"`.
- If a hidden duplicate contains links or buttons (a cloned marquee track, a carousel clone), also make it `inert`. `aria-hidden` alone leaves them focusable, so keyboard users land on invisible-to-AT controls.
- Count-ups: put the final formatted value in the accessible text, not the intermediate frames.

```html
<h1>
  <span class="visually-hidden">Roasted slowly, shipped fresh</span>
  <span class="split" aria-hidden="true"><!-- per-word spans for the animation --></span>
</h1>
```

```css
.visually-hidden {
  position: absolute; inline-size: 1px; block-size: 1px; overflow: hidden;
  clip-path: inset(50%); white-space: nowrap;
}
```

**Canvas, WebGL, Rive and Lottie.** A canvas is a bitmap with no semantics (MDN, canvas).
- Decorative: `aria-hidden="true"` on the canvas.
- Meaningful still or diagram: `role="img"` with an `aria-label`, or a visible caption that says what it shows.
- Interactive 3D or a stateful animation: put the controls in real DOM buttons and inputs outside the canvas, and describe state changes in text or a live region. See `3d-webgl.md`.
- Also put fallback content inside `<canvas>…</canvas>`. MDN notes it renders when canvas or JavaScript is unavailable.

**Video.** Background video is `muted`, has no meaning-bearing audio and gets a pause control (2.2.2). Video with speech needs captions.

**Loading.** A spinner gets text: `role="status"` containing "Loading results". Set `aria-busy="true"` on the region being replaced, and remove it when done.

**Hidden and exiting panels: use `inert`.** A drawer moved off-screen with `translate`, a collapsed accordion panel kept in layout, or carousel slides outside the viewport are still tabbable and still read aloud. `inert` removes an element and its descendants from the tab order and the accessibility tree (MDN, inert). Set it as soon as the panel starts closing, not when the exit animation ends.

```js
function setDrawer(open) {
  drawer.inert = !open;                      // out of tab order and a11y tree while closed or closing
  drawer.classList.toggle('is-open', open);  // motion lives in the CSS recipe
  toggle.setAttribute('aria-expanded', String(open));
  if (!open) toggle.focus();                 // return focus at once, not after the exit animation
}
```

---

## 4. Focus management

**Modal dialogs and blocking drawers.** Prefer `<dialog>` with `showModal()`. MDN documents that it:
- makes the rest of the page inert;
- moves focus to the first focusable element, or to the one marked `autofocus`;
- closes on the platform dismiss action, such as Escape on desktop.

The WAI-ARIA Authoring Practices (APG) add three rules:
- **Return focus.** On close, focus goes back to the element that opened the dialog, unless that element no longer exists.
- **Include a close button.** Every dialog needs a visible one.
- **Trap Tab inside.** Tab and Shift+Tab stay inside a modal.

Custom panels must do all of this themselves.

**Announcements while a modal is open.** A modal makes everything outside it inert, and that hides it from assistive tech too, so a live region outside the dialog goes silent while the dialog is open. When an action inside a dialog needs announcing ("Checked in", "Saved"), put a `role="status"` region inside the dialog, present and empty from the start. Or announce after the dialog closes.

**Exit animations never delay focus.** Move focus and set `inert` when closing starts, then let the visual exit play. People who navigate by keyboard should not wait on decoration *(judgment)*.

**Focus after a list or row changes** *(judgment; observed in testing)*. Actions like check-in, delete, Undo or a filter change re-render the list, and the focused control may be removed or replaced. When that happens, focus falls to `<body>`, and keyboard users are thrown back to the top of the page.
- Move focus once the update has committed, not on a guess. In React, use a `useLayoutEffect` keyed on the change, or `flushSync(() => setState(…))` and then `.focus()`. In plain DOM, move it straight after the DOM write. A `requestAnimationFrame` or `setTimeout` guess works on a fast machine and fails on a slow phone, where the update lands later.
- Find the target again by a stable id at that moment. A node reference saved earlier may point at a row that has since remounted.
- When the control itself goes away (an Undo button in a toast that closes), move focus to the thing it changed before removing it.
- Test it: repeat the keyboard action about 20 times with the CPU slowed 4× (Chrome DevTools, or CDP `Emulation.setCPUThrottlingRate`), and check that `document.activeElement` is never `<body>`. Races hide at normal speed.

**Route changes in single-page apps** *(judgment; common practice)*. After the new view renders:
- update `document.title`;
- move focus to the new view's `<h1>` (with `tabindex="-1"`), or to the main landmark.

Without this, keyboard and screen-reader users stay on a link that no longer exists, or are thrown back to the top of the page.

**With View Transitions.** A view transition animates snapshots, while the real DOM is already updated once the update callback has run. Set focus inside the update callback. Don't wait for `finished`, which only adds the animation's length to the delay. In Chromium, focus set inside the callback is on the new heading by the time `updateCallbackDone` resolves (observed while writing this file).

```js
// Feature-gated. The default view transition is a cross-fade, which
// motion-system.md §9 keeps under reduced motion and which has no direction to mirror.
// Directional variants (using --motion and --dir) are in motion-recipes.md.
async function showView(render) {
  const update = () => {
    render();                                   // swap the DOM and set document.title
    const h1 = document.querySelector('main h1');
    h1.tabIndex = -1;
    h1.focus();                                 // focus moves with the content, not after the animation
  };
  if (!document.startViewTransition) return update();
  await document.startViewTransition(update).updateCallbackDone;
}
```

---

## 5. Keyboard

- **Focus order follows reading order.** Keep DOM order and visual order the same. Don't fix layout with `order`, `row-reverse` or grid placement in ways that make Tab jump around. Logical properties keep the order correct in RTL.
- **No positive `tabindex`.** Use `0` to make something focusable and `-1` for programmatic focus only (APG).
- **Trap focus only in modals.** Non-modal popovers, menus and tooltips don't trap. Escape closes them and returns focus to their trigger. `popover="auto"` gives light dismiss and Escape for free.
- **Hover has a focus twin.** Anything revealed on hover is also revealed on `:focus-visible` (`motion-system.md` §6), and meets 1.4.13.
- **Keep focus clear of sticky UI (2.4.11).** Reserve the header's height so scrolled-to focus isn't hidden:
  ```css
  html { scroll-padding-block-start: var(--header-block-size, var(--space-8)); }
  ```
  `--header-block-size` is a project variable you set to the sticky header's height. It is not a `tokens.css` token.
- **Tabs use a roving `tabindex`** (APG):
  - The active tab has `tabindex="0"` and the others `-1`.
  - Left and Right arrows move between tabs and wrap at the ends. Home and End are optional.
  - Tab leaves the tab list and goes to the panel.
  - In RTL, map the arrows to visual direction, so the key pointing toward the inline end means "next" *(judgment)*.
- **Never block input during an animation.** Clicks and keys mid-transition must work (`motion-system.md` §7).
- **Add a skip link** to the main content on any page with repeated navigation.

---

## 6. Target sizes

| System | Size | Basis |
|---|---|---|
| WCAG 2.5.8 (AA) | 24 × 24 CSS px, or a 24 px spacing circle that doesn't overlap another target | *(sourced: WCAG 2.2)* |
| WCAG 2.5.5 (AAA) | 44 × 44 CSS px | *(sourced: WCAG 2.2)* |
| Apple iOS / iPadOS | 44 × 44 pt default, 28 × 28 pt minimum | *(sourced: Apple HIG Accessibility)* |
| Apple macOS | 28 × 28 pt default, 20 × 20 pt minimum | *(sourced: Apple HIG Accessibility)* |
| Apple visionOS | 60 × 60 pt default | *(sourced: Apple HIG Accessibility)* |
| Android | at least 48 × 48 dp | *(sourced: Android Developers)* |

- Conform at 24 px. Design touch targets at 44–48 px *(judgment, following Apple and Android)*.
- WCAG exempts inline links in a sentence.
- Grow small icons' hit area with padding or a pseudo-element, not by scaling the icon.
- Keep the hit area still when the visual lifts on hover. Move an inner layer instead (`motion-system.md` §6).

---

## 7. Contrast

- **Conformance uses WCAG 2 ratios:**
  - 4.5:1 for text;
  - 3:1 for large text, UI boundaries, states and focus indicators *(sourced: WCAG 2.2)*.
- **APCA is not a conformance method.** WCAG 3 is still a draft with no chosen contrast algorithm as of the verification date in `platform-and-libraries.md`. Use APCA, if at all, as a secondary design lens. Never claim APCA conformance.
- **OKLCH `L` is perceived lightness, not contrast.** Check each text/background pair with a WCAG 2 ratio tool in both light and dark schemes.
- **`contrast-color()` picks only black or white.** MDN warns that mid-tone backgrounds can fail with both, so verify the result. For support, see `platform-and-libraries.md`.
- **Motion-specific:**
  - Text over video, animated gradients or scroll-moving imagery must pass against the *worst* frame. Add a scrim or a solid text plate when it doesn't *(judgment)*.
  - Brief mid-fade states are fine. Text that rests at partial opacity is not.

---

## 8. Right-to-left accessibility

- **Set `dir="rtl"` and `lang` on `<html>`.** Never set the base direction with CSS `direction`. Markup direction survives when CSS fails, and screen readers pick voice and pronunciation from `lang` (W3C Internationalization).
- **Use `dir="auto"` for user-generated text and inputs:** names, comments, search fields. Mixed-direction strings then lay out correctly. Wrap inline user content in `<bdi>` when it sits inside other text.
- **Use logical properties throughout:** `margin-inline-start`, `inset-inline-end`, `text-align: start`, `padding-block` (MDN). Tab order and visual order then mirror together.
- **Use `:dir(rtl)` for what logical properties can't express:** `transform-origin`, the `--dir` multiplier and icon flips (`motion-system.md` §8).
- **Mirror keyboard arrows with the layout.** Tabs, sliders and carousels map the arrow pointing toward the inline end to "next" *(judgment)*.
- **Never split Arabic or other joined scripts per letter** (`motion-system.md` §8). It breaks the visual text. Screen readers then also meet fragments unless the accessible copy pattern from §3 is used.

---

## 9. Quick test procedure

Run this once per screen before calling work done. It takes about ten minutes and catches most real barriers *(judgment)*.

1. **Keyboard only.** Put the pointer aside. Check:
   - Tab reaches every control in reading order.
   - Focus is always visible and never under sticky UI.
   - Escape closes overlays, and focus returns to the trigger.
   - Nothing hidden is reachable.
2. **200% zoom** (1.4.4). Text grows, and nothing is clipped or overlaps.
3. **320 px reflow** (1.4.10). Set the viewport to 320 CSS px wide. Check there's no horizontal scroll except in data tables, maps or similar 2-D content.
4. **Reduced motion.** Emulate `prefers-reduced-motion: reduce` (DevTools rendering panel, or Playwright as in `review-checklist.md`). Check:
   - Nothing slides, zooms or parallaxes.
   - Feedback fades still work.
   - Every reveal shows its final state.
   - Loops have a pause control.
5. **Screen-reader spot check.** Use VoiceOver (macOS/iOS) or NVDA (Windows). Read the page top to bottom once. Then trigger one toast, one dialog and one route change. Listen for:
   - duplicated or letter-by-letter text;
   - unannounced status changes;
   - lost focus.
6. **Contrast and forced colours.** Emulate `prefers-contrast: more` and `forced-colors: active` in DevTools. Check focus rings and borders survive.
7. **RTL**, if served. Switch `dir` on `<html>`. Check:
   - layout and directional motion mirror;
   - arrow keys follow;
   - joined scripts stay joined.

Record anything you could not test, such as real devices, other screen readers or other browsers, and tell the user.

---

## Sources

- WCAG 2.2 Recommendation (W3C): https://www.w3.org/TR/WCAG22/
- Understanding SC 2.3.3 Animation from Interactions (W3C WAI): https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions.html
- Understanding SC 2.3.1 Three Flashes (W3C WAI): https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html
- WCAG 3 Working Draft (W3C): https://www.w3.org/TR/wcag-3.0/
- WCAG 3 Introduction (W3C WAI): https://www.w3.org/WAI/standards-guidelines/wcag/wcag3-intro/
- MDN, prefers-reduced-motion: https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion
- MDN, prefers-contrast: https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-contrast
- MDN, forced-colors: https://developer.mozilla.org/en-US/docs/Web/CSS/@media/forced-colors
- MDN, contrast-color(): https://developer.mozilla.org/en-US/docs/Web/CSS/color_value/contrast-color
- MDN, ARIA live regions: https://developer.mozilla.org/en-US/docs/Web/Accessibility/ARIA/Guides/Live_regions
- MDN, inert: https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Global_attributes/inert
- MDN, `<dialog>`: https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/dialog
- MDN, `<canvas>`: https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/canvas
- MDN, Using the Popover API: https://developer.mozilla.org/en-US/docs/Web/API/Popover_API/Using
- MDN, CSS logical properties and values: https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_logical_properties_and_values
- WAI-ARIA APG, Dialog (Modal) pattern: https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/
- WAI-ARIA APG, Tabs pattern: https://www.w3.org/WAI/ARIA/apg/patterns/tabs/
- WAI-ARIA APG, Developing a keyboard interface (roving tabindex): https://www.w3.org/WAI/ARIA/apg/practices/keyboard-interface/
- W3C Internationalization, Structural markup and right-to-left text in HTML: https://www.w3.org/International/questions/qa-html-dir
- Apple Human Interface Guidelines, Accessibility: https://developer.apple.com/design/human-interface-guidelines/accessibility
- Android Developers, Make apps more accessible: https://developer.android.com/guide/topics/ui/accessibility/apps
