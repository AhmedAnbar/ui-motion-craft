# Platform and libraries

**Verified 2026-12-15. Re-check before asserting.** This is the only file in the skill that names browser versions, Baseline dates and library versions. The other reference files describe APIs without versions and point here. Treat everything below as a dated snapshot.

**How to re-check**
1. **Read the project first.** Open `package.json` and the lockfile. The installed version decides which API is correct, not this file.
2. **Ask npm.** `npm view <pkg> version` gives the current `latest`. `npm view <pkg> dist-tags` shows betas. `npm view <pkg> peerDependencies` shows what a package needs.
3. **Ask the platform data.** Read the Baseline banner and compatibility table on the feature's MDN page, or look the feature up in the web-features dataset (Sources).
4. **Detect at runtime anyway.** The table tells you whether a feature is worth using. The checks in §2 decide what each visitor gets.

**Labels.** Browser versions and Baseline dates are *(sourced)* from MDN browser-compat-data 8.1.13 and web-features 3.50.0 (both 2026-12-10); library versions are *(sourced)* from npm on 2026-12-15. Stable releases that day: Chrome 159, Firefox 162, Safari 27.2; a "27.3" or "beta" entry has not shipped. **Newly available** = works in current Chrome, Edge, Firefox and Safari; **widely available** = has done so for 30 months.

## Contents
1. Support table
2. Feature detection
3. API notes and pitfalls
4. Choosing a library
5. Library notes
6. Unverified
7. Sources

---

## 1. Support table

Each version is the first release with full support. "–" means there is no stable support.

| Feature | Baseline | Chrome | Firefox | Safari | Watch out for |
|---|---|---|---|---|---|
| Scroll-driven animations (`animation-timeline`, `animation-range`, `ScrollTimeline`, `ViewTimeline`) | Newly, 2026-10-27 | 115 | 159 | 26 | `timeline-scope` needs Chrome 116. Weeks into Baseline, so treat it as an enhancement. |
| Scroll-*triggered* animations (`animation-trigger`) | No | 146 | – | – | Chromium only |
| Same-document View Transitions | Newly, 2025-10-14 | 111 | 144 | 18 | The options form `startViewTransition({ update, types })` needs 125 / 147 / 18.2. |
| `view-transition-class` | Newly, 2025-10-14 | 125 | 144 | 18.2 | |
| View-transition types | Newly, 2026-01-13 | 125 | 147 | 18.2 | |
| `view-transition-name: match-element` | Entry not checked | 137 | 144 | 18.4 | Shipped in all three engines per BCD. |
| Cross-document View Transitions | Newly, **2026-12-08** | 126 | **162** | 18.2 | Baseline for one week. |
| Element-scoped view transitions | No | 147 | – | – | Chromium only |
| `@starting-style` | Newly, 2024-08-06 | 117 | 129 | 17.5 | |
| `transition-behavior: allow-discrete` | Newly, 2024-08-06 | 117 | 129 (partial) | 17.4 | Firefox cannot transition `display` (bug 1882408). Safari transitions `display` from 18. |
| `overlay` | No | 117 | – | – | Chromium only |
| `linear()` easing | **Widely**, 2026-06-11 | 113 | 112 | 17.2 | |
| `interpolate-size` / `calc-size()` | No | 129 | – | Tech Preview only | Chromium only in stable releases |
| Anchor positioning | Newly, **2026-12-08** | 157 | 162 | 27 | Earlier releases were partial (§3.6). Animating anchor positions is not Baseline. |
| Popover API | Newly, 2025-01-27 | 116 | 125 | 17 (iOS 18.3) | `popover="hint"`: Chrome 151, Firefox 153, Safari only in the 27.3 beta |
| `<dialog>` | Widely | 37 | 98 | 15.4 | `requestClose()`: 134 / 139 / 18.4. `closedby`: Chrome 134, Firefox 141, Safari only in the 27.3 beta. |
| `@property` | Newly, 2024-07-09 | 85 | 128 | 16.4 | |
| Web Animations API | Widely, 2023-03-16 | 84 | 75 | 14 | |

Other features that the reference files rely on:

| Feature | Status | Note |
|---|---|---|
| Individual transforms (`translate`, `scale`, `rotate`) | Widely, 2025-02-05 | |
| `prefers-reduced-motion` / `prefers-contrast` | Widely, 2022-07-15 / 2024-11-30 | |
| `prefers-reduced-transparency` | Not Baseline | Chrome 118+. Firefox only behind a flag. No Safari. |
| `oklch()` / `oklab()`, `color-mix()` | Widely, 2025-11-09 | |
| Relative colour syntax | Newly, 2024-09-16 | |
| `light-dark()`, `text-wrap: balance` | Widely, 2026-11-13 | |
| `text-wrap: pretty` | Not Baseline | Not in Firefox |
| `contrast-color()` | Newly, 2026-04-10 | Returns only black or white. |
| Logical properties and values | Widely, 2024-03-20 | |
| `:dir()` | All engines | Chrome 120, Firefox 49, Safari 16.4 |
| Size container queries | Widely, 2025-08-14 | |
| Style queries (custom properties) | Newly, 2026-05-19 | |
| Scroll-state container queries | Not Baseline | Chromium only |
| `field-sizing` | Newly, 2026-06-16 | |
| `scrollbar-gutter` | Newly, 2024-12-11 | Chrome 94, Firefox 97, Safari 18.2 |
| `scrollbar-color` | Newly, 2025-12-12 | Chrome 121, Firefox 64, Safari 26.2 |
| `content-visibility` | Newly, 2025-09-15 | Before Safari 26, find-in-page did not search skipped content. |
| Field metrics | Mixed | `LargestContentfulPaint`: Chrome, Firefox 122, Safari 26.2. INP inputs (Event Timing, Baseline 2025-12-12): Firefox 144, Safari 26.2. `LayoutShift` (CLS): Chromium only. Long Animation Frames: Chrome 123+ only. |
| WCAG 3 | W3C Working Draft, 2026-09-10 | No contrast algorithm chosen yet, so APCA is not a requirement. Conform to WCAG 2.2. WAI says WCAG 3 is years from a standard (page updated 2026-11-16). |
| WebGPU | Not Baseline | Chrome 144 (on Linux, Intel Gen12+ only). Safari 26. Firefox 141+ is partial: Windows, plus Apple-silicon macOS from 145/147; no Linux and no Intel Mac. |

**Tailwind CSS.** `tailwindcss` `latest` is 4.3.5. The CSS-first `@theme` configuration is v4, released 2025-01-21. v3 continues under the `v3-lts` tag (3.4.19), so check which major the project uses before you write theme code.

---

## 2. Feature detection

Gate a property or selector with `@supports`. Check an API in JS. Treat the gate as a way to add motion: the page must already be complete without it.

Each check below returned `true` in Playwright's Chromium 153 on 2026-12-15, and a negative control returned `false`. The `false` branch was not run in Firefox or Safari.

| Feature | CSS gate | JS check |
|---|---|---|
| Scroll-driven animations | `@supports (animation-timeline: view())` | `CSS.supports('animation-timeline: view()')`, or `'ScrollTimeline' in window` |
| Same-document View Transitions | `@supports (view-transition-name: none)` | `'startViewTransition' in document` |
| View-transition types | `@supports selector(:active-view-transition-type(x))` | `'types' in ViewTransition.prototype` (see `motion-recipes.md` for test status) |
| Cross-document View Transitions | Not needed: engines without support ignore `@view-transition` and navigate normally. | In `pageswap` / `pagereveal`, `event.viewTransition` is `null` when no transition runs. |
| Element-scoped view transitions | – | `'startViewTransition' in Element.prototype` |
| `@starting-style` | Not needed: engines without it ignore the block, and the element just appears. | `'CSSStartingStyleRule' in window` |
| `allow-discrete` | `@supports (transition-behavior: allow-discrete)` | `CSS.supports('transition-behavior', 'allow-discrete')` |
| `overlay` | `@supports (overlay: auto)` | `CSS.supports('overlay', 'auto')` |
| `linear()` | `@supports (transition-timing-function: linear(0, 1))` | The same test with `CSS.supports` |
| `interpolate-size` | `@supports (interpolate-size: allow-keywords)` | The same test with `CSS.supports` |
| Anchor positioning | `@supports (anchor-name: --a)`, which also passes in partial releases (§3.6) | The same test with `CSS.supports` |
| Popover | `@supports selector(:popover-open)` | `HTMLElement.prototype.hasOwnProperty('popover')` |
| `popover="hint"` | – | Set `el.popover = 'hint'` and read it back. Per the HTML spec, an unknown value reads back as `'manual'`. |
| Dialog additions | – | `'requestClose' in HTMLDialogElement.prototype`, `'closedBy' in HTMLDialogElement.prototype` |
| `@property` | Not needed: an unregistered property flips at once, so make both end states acceptable. | `'registerProperty' in CSS` |
| WebGPU | – | `'gpu' in navigator`. `await navigator.gpu.requestAdapter()` can still return `null`. |

---

## 3. API notes and pitfalls

These are usage notes only. The full, tested patterns live in `motion-recipes.md`; start from those rather than assembling a recipe from these fragments.

### 3.1 Scroll-driven animations

- **Timelines.** `scroll(<scroller> <axis>)` follows a scroll container (`nearest`, `root`, `self`); `view(<axis> <inset>)` follows an element across its scrollport. `animation-range` limits the active stretch (`entry`, `exit`, `cover`, `contain`, e.g. `entry 10% exit 100%`).
- **Pitfall: the shorthand resets the timeline.** `animation` resets `animation-timeline` to `auto`, so declare `animation-timeline` *after* it. This is the most common reason a scroll animation "does nothing".
- **Timing and pinning.** Use `linear` so progress maps straight to scroll position. Pin with `position: sticky`.
- **Fallback.** Content shows unanimated. Fall back to JS only if the project already ships Motion `scroll()` or GSAP ScrollTrigger. Scroll-*triggered* animation is Chromium-only: never load-bearing.

```css
@keyframes reveal { from { opacity: 0; translate: 0 calc(var(--motion) * 1.5rem); } }

@media (prefers-reduced-motion: no-preference) {
  @supports (animation-timeline: view()) {
    .reveal {
      animation: reveal linear both;
      animation-timeline: view();          /* after the shorthand */
      animation-range: entry 0% cover 30%;
    }
  }
}
```

Outside both gates, `.reveal` is plain, visible content. The travel is vertical, so it needs no RTL mirroring.

### 3.2 View Transitions

- **Same-document.** Wrap the DOM update in `document.startViewTransition(update)`, or `startViewTransition({ update, types })` where types are supported.
- **Styling.** Use the `::view-transition-group()`, `-old()` and `-new()` pseudo-elements; `*` matches every name. `view-transition-class` styles several names at once.
- **Pitfall: duplicate names.** Every rendered `view-transition-name` must be unique when the snapshot is taken. If one repeats, `ready` rejects and the transition is skipped. Set names only on the elements involved, or use `match-element`.
- **Cross-document setup.** Opt in on **both** pages with `@view-transition { navigation: auto; }`. Only same-origin, user-initiated push or replace navigations transition (no cross-origin redirects, no browser-UI navigations). The spec allows the rule inside `@media (prefers-reduced-motion: no-preference)`; Chromium parsed that nesting in our check.
- **Pitfall: the `types` separator.** The CSSWG draft space-separates types in the CSS `types` descriptor, while MDN and Chrome's article show commas. Sidestep this by adding types from JS: in `pageswap` or `pagereveal`, check that `event.viewTransition` is not `null`, then add to `event.viewTransition.types`.
- **Reduced motion.** Either drop the pseudo-element animations (Chrome's guide uses `animation: none`) or keep a short cross-fade and remove the movement. Reduced need not mean none.
- **Direction.** Name types by meaning (`forwards`, `backwards`), not by side. Let the CSS multiply distances by `--dir`.

### 3.3 `@starting-style` and `allow-discrete`

- **Where each state goes.** Closed state on the base rule; open state on `:popover-open` or `[open]`; the entry's starting values in `@starting-style`, after the open rule (same specificity, so source order decides) or nested inside it.
- **Keeping the exit visible.** Transition `display` and `overlay` with `allow-discrete`, so the element stays rendered and in the top layer until the exit ends.
- **Entrances run once.** `@starting-style` applies only when an element first gets a style (insertion, or leaving `display: none`), so it does not replay on re-render.
- **Cross-browser reality.** Firefox animates the entry but cannot transition `display`, so it skips the exit; `overlay` is Chromium-only. Design every overlay so "no exit animation" is acceptable.
- **Pitfall: the shorthand** *(judgment)*. An engine that does not know `allow-discrete` drops the whole `transition` declaration that contains it. Use the longhand, so older engines lose only one line:

```css
.sheet {
  transition: opacity var(--dur-overlay-exit) var(--ease-exit),
              display var(--dur-overlay-exit), overlay var(--dur-overlay-exit);
  transition-behavior: allow-discrete;
}
```

This fragment only fades, so it is safe under reduced motion. The full popover recipe is in `motion-recipes.md`.

### 3.4 `linear()`

- **Syntax.** Give two or more progress stops, each with an optional position, for example `linear(0, 0.25 75%, 1)`. It is widely available.
- **Springs in CSS.** It can approximate spring or bounce curves. Motion's `spring()` can generate the duration and `linear()` string. Attach it to named properties, never to `transition: all`.
- **Pitfall: no velocity.** It is time-based, so an interrupted transition does not keep its velocity. For drag, flick or redirectable motion, use a JS spring (§5.1).
- **Old engines.** Declare a `cubic-bezier()` version first and the `linear()` version second. Engines that cannot parse the second keep the first.

### 3.5 `interpolate-size` / `calc-size()`

- **What it does.** `:root { interpolate-size: allow-keywords; }` is an inherited opt-in. It lets transitions run to and from `auto`, `min-content` and similar keywords. `calc-size()` does maths on them.
- **Support.** It is Chromium-only in stable releases, so treat it as an enhancement. Elsewhere the size snaps, which is an acceptable fallback.
- **Cross-browser alternative.** The `grid-template-rows: 0fr → 1fr` technique lacks a primary source. See `motion-recipes.md` for its test status.
- **Cost.** Both approaches change layout on every frame, so keep them to small, local disclosures.

### 3.6 Anchor positioning

- **Setup.** The anchor gets `anchor-name: --x`; the positioned element gets `position: absolute` (or `fixed`) and `position-anchor: --x`. Place it with `position-area` or `anchor()` in its insets; `position-try-fallbacks` flips it when there is no room; `anchor-scope` stops repeated components sharing a name. A popover opened by its invoker gets an implicit anchor.
- **Pitfall: partial releases pass the test.** `@supports (anchor-name: --a)` is also true in partial releases. `anchor-name` exists from Chrome 125, Firefox 147 and Safari 26, and Chrome 125–150 used non-standard initial values for `position-anchor`. Set `position-anchor` explicitly, and keep a static placement that still works.
- **RTL.** Prefer logical `position-area` keywords, so the placement mirrors with `dir` (unverified for every value).
- **What to animate.** Animate the positioned element's own opacity and translate, never the anchoring.

### 3.7 Popover and `<dialog>`

- **`popover`** renders in the top layer (no `z-index` fights) and opens from a `popovertarget` button without JS. `auto` popovers light-dismiss and close other `auto` popovers. `popover="hint"` has not shipped in Safari: detect it (§2).
- **`<dialog>`.** `showModal()` makes the background inert and `Esc` closes it; `show()` opens a non-modal panel. `requestClose()` and `closedby` are newer, and `closedby` has not shipped in Safari.
- **Animation.** Use §3.3 for entry and exit. Include `::backdrop` in the reduced-motion path; its fade may stay.

### 3.8 `@property`

- **Why register.** Registering a property (`syntax`, `inherits`, `initial-value`) gives it a type, so it interpolates. That makes gradient-angle and colour-stop animation possible. An unregistered property flips instantly.
- **Pitfall: paint.** These animations repaint the element every frame, off the compositor. Keep the area small, the motion slow, and pause off-screen.
- **Pitfall: loops.** A loop that runs longer than 5 seconds needs a visible pause control (WCAG 2.2.2), and it does not run under `reduce`.

### 3.9 Web Animations API

- **API.** `el.animate(keyframes, { duration, easing, fill })` returns an `Animation` with `play()`, `pause()`, `reverse()`, `playbackRate` and a `finished` promise. `duration` is in **milliseconds**.
- **When to use it.** Use it when CSS can express the motion but JS must sequence or control it.
- **Pitfall: no retargeting.** Keyframe animations do not retarget. For anything a user can interrupt, prefer transitions or a JS spring.
- **Pitfall: the resting state** *(judgment)*. Set the final state in styles first, then animate *from* the old state. That way the element rests on real styles when the animation ends or is cancelled, instead of relying on `fill: 'forwards'`.
- **Reduced motion.** Check `matchMedia('(prefers-reduced-motion: reduce)')` before animating anything that moves.

---

## 4. Choosing a library

Follow the order in SKILL.md step 5.2. Read `package.json` and use what the project already has. Each new library is a permanent bundle and maintenance cost.

| Need | Choose | Why |
|---|---|---|
| Hover, press, toggles, enter/exit, popovers, dialogs | **CSS** transitions + `@starting-style` | No JS. Compositor-friendly. Retargets when interrupted. |
| Continuity between states or pages | **View Transitions** | Native snapshots. Falls back to an instant update. |
| Scroll-linked progress | **CSS scroll-driven animation**; Motion `scroll()` or GSAP ScrollTrigger only if installed | Native support is Baseline but new. |
| Sequencing CSS-expressible motion from JS | **WAAPI**, or `motion/mini` if Motion is installed | No new dependency |
| React layout and shared-element transitions, exit animations | **Motion** (`motion/react`) | `layout`, `layoutId`, `AnimatePresence`, reduced-motion config |
| Springs that carry velocity, drag, flick | **Motion**, or GSAP Draggable + Inertia | CSS cannot carry velocity. |
| Complex timelines, text splitting, SVG morph and draw, framework-agnostic sites | **GSAP** | Mature timeline and plugins, now free. Check the licence before building a visual animation tool. |
| Smooth wheel scrolling | **Lenis**, only if the brand truly needs it | Adds input lag. Off under reduced motion. |
| 3D | **three.js** `WebGLRenderer`; **R3F + drei** in React | Read `3d-webgl.md` first, and try the cheaper rungs. |
| Interactive vector animation from a designer | **Rive** | State machines. WASM runtime cost. |
| Linear vector animation from After Effects | **dotLottie**, or lottie-web's light player | |

---

## 5. Library notes

**Time units differ between APIs:**

| API | Unit |
|---|---|
| CSS | Explicit (`250ms`, `0.25s`) |
| WAAPI `duration` | ms |
| Motion `duration` / `visualDuration` | seconds, **except** a `duration` passed directly to `spring()`, which is ms |
| GSAP `duration` | seconds |

To read a token in JS, `parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--dur-state'))` returns `250` (ms).

### 5.1 Motion (motion.dev, formerly Framer Motion)

- **Version.** `motion` 15.0.2, MIT; `framer-motion` ships in lockstep at the same version, so keep whichever import path the project uses. Majors arrive fast (13 in 2026-08, 14 in 2026-10, 15 in 2026-11): check the installed major before copying an example. A paid "Motion+" tier adds examples; the core stays MIT.
- **Entry points.** `motion` (hybrid engine), `motion/mini` (WAAPI only), `motion/react` (components and hooks).
- **Key APIs.** JS: `animate`, `scroll`, `inView`, `spring`, `stagger`, `hover`, `press`, `animateLayout`, `animateView` (a View Transitions wrapper). React: `motion.*`, `AnimatePresence`, `layout` / `layoutId`, `LayoutGroup`, `MotionConfig`, `useReducedMotion`, `useScroll`, `useInView`, `useSpring`.
- **Reduced motion.** `<MotionConfig reducedMotion="user">` at the root turns off transform and layout animation but keeps opacity and colour. It does not cover hand-written `useScroll` parallax: gate that with `useReducedMotion()`.
- **Spring gotchas.** `bounce` defaults to 0.25, which overshoots: set `bounce: 0` for the critically damped default in `motion-system.md`. `visualDuration` is in seconds and carries the velocity of the motion it interrupts. A `duration` passed directly to `spring()` is in ms.
- **v15 changes.** `AnimatePresence` adds `inert` to exiting elements; `layout` and `drag` load on demand.
- **Sizes** *(vendor-stated in the motion.dev docs, not measured here)*: mini `animate` about 3.2 kB, hybrid about 22 kB, `scroll` about 3.8 kB, `inView` about 0.5 kB. The GSAP comparison on motion.dev is vendor data too.

### 5.2 GSAP

- **Version.** `gsap` 3.15.1, published 2026-11-04.
- **Licence.** Webflow's Standard "No Charge" License (effective 2025-04-30): free, including commercial use, with **every plugin included** (ScrollTrigger, ScrollSmoother, SplitText, MorphSVG, DrawSVG, MotionPath, Flip, Draggable, Inertia, Observer, CustomEase and the rest). It is **not open source**; the npm licence field points to the licence page. It forbids building a visual, no-code animation builder that competes with Webflow, and explicitly allows AI-generated GSAP code.
- **Reduced motion.** Build animations inside `gsap.matchMedia()`. GSAP reverts them when the query stops matching.

```js
const dir = getComputedStyle(document.documentElement).direction === 'rtl' ? -1 : 1;
const ms = (t) => parseFloat(getComputedStyle(document.documentElement).getPropertyValue(t));
gsap.matchMedia().add('(prefers-reduced-motion: no-preference)', () => {
  gsap.from('.card', {
    x: 24 * dir, opacity: 0,            // from the inline end, mirrored for RTL
    duration: ms('--dur-state') / 1000, // GSAP uses seconds
    ease: 'power2.out',                 // decelerate; CustomEase can match --ease-enter exactly
    stagger: ms('--stagger') / 1000,
  });
});
// Under reduce nothing is registered, so the cards keep their visible CSS state.
```

The 24 px travel is *(judgment)*, at the top of the panel-travel range in `motion-system.md`. When you use SplitText, split Arabic and other joined scripts by word or line, never by character (`motion-system.md` §8).

### 5.3 Lenis (smooth scroll)

- **Version.** `lenis` 1.3.30, MIT.
- **How it works.** It runs on native scroll, so `position: sticky` and the browser's accessibility features keep working.
- **Costs** *(sourced: Lenis README)*. Input-to-scroll lag by design. No CSS scroll-snap (use `lenis/snap`). Capped at 60 fps on Safari and 30 fps in Low Power Mode. No smoothing over iframes. `position: fixed` can lag in Safari on older Intel Macs. `anchors` is off by default, and with it off, anchor links do not work while smoothing is active.
- **Reduced motion.** `respectReducedMotion` defaults to `true`; this was checked in the 1.3.30 dist on 2026-12-15. Under `reduce`, programmatic scrolls jump and wheel input is not smoothed. Simpler still: don't create Lenis under `reduce`.
- **When to use it.** Only when the brand truly needs it. Smooth scroll is decoration, never a default.

### 5.4 three.js

- **Version.** `three` 0.187.0, published 2026-10-30. It exports `three/addons/*`, `three/webgpu` and `three/tsl` (the Three Shading Language). Keep addons from the same version as the core.
- **`WebGLRenderer`** is the default, for the broadest reach.
- **`WebGPURenderer`.** The official manual still calls it experimental: some features are missing, and some scenes run faster on `WebGLRenderer`. It falls back to a WebGL 2 backend automatically, and WebGPU itself is not Baseline (§1). Adopt it only after testing that fallback, plus any custom shaders and post-processing, on your target devices.
- **Size.** Tree-shaking helps little. A minimal scene still pulled about 73% of the full namespace *(derived from §5.8)*.

### 5.5 React Three Fiber and drei

- **Versions.** `@react-three/fiber` 9.8.2 and `@react-three/drei` 10.7.9.
- **Peer dependencies.** R3F needs `react` / `react-dom` `>=19 <19.4` and `three >=0.156`; check that upper bound before upgrading React (React `latest` on 2026-12-15 was 19.3.1). drei needs `react ^19`, `three >=0.159` and `@react-three/fiber ^9`.
- **Performance tools** *(sourced: R3F docs)*. `<Canvas frameloop="demand">` plus `invalidate()` renders on demand; drei `<PerformanceMonitor>` adapts `dpr` between 1 and 2; keep draw calls to "a few hundred", 1000 at the absolute most; instance, share geometries and materials, and use `<Detailed>` for level of detail.
- **Caveat** *(tested 2026-12-15, drei 10.7.9)*. `PerformanceMonitor` times the gaps between *rendered* frames, so sparse on-demand frames read as a very low frame rate: with one frame every 500 ms in `demand` mode it called `onDecline` within about 12 s. With no frames at all it takes no samples. Use it only while the scene renders continuously; `3d-webgl.md` shows the pattern.
- **Disposal.** R3F never disposes `<primitive>` objects, and `useGLTF` results stay cached until `useGLTF.clear(url)`.

### 5.6 Rive and Lottie

- **Rive.** `@rive-app/canvas` 2.60.0 (MIT); React wrapper `@rive-app/react-canvas` 4.44.0. Choose it for interactive, state-machine vector animation, such as icons and characters that react to input. It ships a WASM runtime (§5.8).
- **Lottie.** `lottie-web` 5.13.0 was last published on 2025-05-21. LottieFiles' actively released runtime is `@lottiefiles/dotlottie-web` 0.83.2 (2026-11-12), a WASM player with WebGL and WebGPU builds. Choose Lottie for linear, illustrative animation authored in After Effects.
- **For both.** Load the runtime below the fold or on interaction, never on the LCP path. Pause off-screen, show a static frame under `reduce`, and give any loop longer than 5 seconds a pause control.

### 5.7 Pre-release builds: do not ship

These are the npm dist-tags on 2026-12-15. Their features, API changes and licences were **not reviewed**.

| Package | Pre-release |
|---|---|
| `gsap` | `4.0.0-beta.6` (2026-12-11); the description mentions springs |
| `@react-three/fiber` | 10.0.0 alpha, beta and canary builds |
| `@react-three/drei` | 11.0.0 alpha |
| `motion` / `framer-motion` | canary builds |
| `lenis` | 2.0.0 dev |
| `@lottiefiles/dotlottie-web` | dev and alpha builds |

### 5.8 Measured sizes

All sizes are gzip -9, **measured from npm tarballs on 2026-12-15**. Real bundles differ with tree-shaking, and brotli was not measured.

| Package and file | Size |
|---|---|
| `gsap` 3.15.1: `gsap.min.js` / `ScrollTrigger.min.js` / `Flip.min.js` / `SplitText.min.js` | 28.5 / 18.0 / 9.7 / 3.7 kB |
| `three` 0.187.0: `three.core.js` + `three.module.js`, unminified as published | about 290 + 129 kB |
| `three` 0.187.0: whole namespace, `esbuild --minify` | about 190 kB |
| `three` 0.187.0 + `OrbitControls`: the `3d-webgl.md` skeleton, `esbuild --minify` | about 139 kB |
| `@rive-app/canvas` 2.60.0 WASM / `canvas-lite` WASM | 1.01 MB / 385 kB |
| `lottie-web` 5.13.0: full / light player | 76 / 46 kB |
| `@lottiefiles/dotlottie-web` 0.83.2 WASM, default build | about 492 kB |

---

## 6. Unverified

Don't state these as fact until you have checked them in the target browsers.

- How Firefox and Safari render popover exits without `overlay`.
- The `grid-template-rows: 0fr → 1fr` height-to-auto technique: no primary source confirms it. See `motion-recipes.md` for test status.
- The view-transition `types` separator in each engine. `'types' in ViewTransition.prototype` is `true` in Chromium; other engines were not tested (`motion-recipes.md` has the test status).
- The `false` branch of the §2 checks in Firefox and Safari.
- The `allow-discrete` longhand advice in §3.3. It follows from CSS parsing rules but was not run in an engine that lacks the keyword.
- Whether every logical `position-area` keyword mirrors under RTL.
- The feature set, API and licence of GSAP 4 beta and R3F 10.
- The tree-shaken three.js size in a real app, and brotli sizes for any library.
- Current byte budgets for images, video or WebGL. No primary source gives them. web.dev's 2018 starter budget (under 170 KB of critical-path resources) is dated, so gate on LCP and frame time instead (`performance.md`).
- Motion's kB figures, which are vendor-stated.
- Design guidance from the same research that other files use: the M3 component-to-token mapping and spacing wording, SwiftUI preset durations, Carbon's stagger guidance as a cross-system norm, dark-mode aesthetic rules and empty-state patterns.

The Lenis `respectReducedMotion` default was resolved on 2026-12-15: it is `true` in 1.3.30.

---

## 7. Sources

All sources were accessed on 2026-12-15. The date in parentheses is the source's own date, where it shows one.

**Platform data**
- MDN browser-compat-data 8.1.13 (2026-12-10). https://unpkg.com/@mdn/browser-compat-data/data.json
- web-features 3.50.0 (2026-12-10). https://unpkg.com/web-features/data.json
- npm registry metadata: versions, dist-tags, licences, peer dependencies. https://registry.npmjs.org/

**MDN, specs and Chrome guides**
- MDN, animation-timeline (2026-09-16). https://developer.mozilla.org/en-US/docs/Web/CSS/animation-timeline
- MDN, CSS scroll-driven animations (2026-10-05). https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_scroll-driven_animations
- MDN, animation-range (2026-08-27). https://developer.mozilla.org/en-US/docs/Web/CSS/animation-range
- MDN, Using the View Transition API (2026-09-15). https://developer.mozilla.org/en-US/docs/Web/API/View_Transition_API/Using
- MDN, @view-transition (2026-04-20). https://developer.mozilla.org/en-US/docs/Web/CSS/@view-transition
- MDN, :active-view-transition-type() (2026-11-12). https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Selectors/:active-view-transition-type
- MDN, @starting-style (2026-11-12). https://developer.mozilla.org/en-US/docs/Web/CSS/@starting-style
- MDN, transition-behavior (2026-04-20). https://developer.mozilla.org/en-US/docs/Web/CSS/transition-behavior
- MDN, Using the Popover API, "Animating popovers" (2026-12-10). https://developer.mozilla.org/en-US/docs/Web/API/Popover_API/Using
- MDN, linear() (2026-04-18). https://developer.mozilla.org/en-US/docs/Web/CSS/easing-function/linear
- MDN, interpolate-size (2026-07-26). https://developer.mozilla.org/en-US/docs/Web/CSS/interpolate-size
- MDN, Using CSS anchor positioning (2026-11-10). https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_anchor_positioning/Using
- MDN, @property (2026-05-01). https://developer.mozilla.org/en-US/docs/Web/CSS/@property
- MDN, Using the Web Animations API (2025-11-07). https://developer.mozilla.org/en-US/docs/Web/API/Web_Animations_API/Using_the_Web_Animations_API
- MDN, prefers-reduced-motion (2026-12-10). https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion
- CSSWG, CSS View Transitions Level 2, Editor's Draft (2026-12-14). https://drafts.csswg.org/css-view-transitions-2/
- Chrome for Developers, Cross-document view transitions (2024-04-14). https://developer.chrome.com/docs/web-platform/view-transitions/cross-document
- Chrome for Developers, Same-document view transitions (2024-09-25). https://developer.chrome.com/docs/web-platform/view-transitions/same-document

**Libraries**
- Motion CHANGELOG (15.0.2 entry, 2026-12-08). https://github.com/motiondivision/motion/blob/main/CHANGELOG.md
- motion.dev docs: animate, scroll, inView, spring, React layout animations, React accessibility (undated). https://motion.dev/docs/animate
- motion.dev, GSAP vs Motion comparison (vendor page; sizes measured 2026-11-04). https://motion.dev/docs/feature-comparison
- GSAP Standard "No Charge" License (effective 2025-04-30, modified 2025-05-30). https://gsap.com/standard-license
- Lenis README, main branch (undated). https://github.com/darkroomengineering/lenis
- three.js manual, WebGPURenderer (undated). https://threejs.org/manual/pages/webgpurenderer.html
- React Three Fiber docs, Scaling performance (undated). https://github.com/pmndrs/react-three-fiber/blob/master/docs/advanced/scaling-performance.mdx

**Motion design sources cited by `motion-system.md`**
- androidx Compose Material 3 motion tokens. https://github.com/androidx/androidx/tree/androidx-main/compose/material3/material3/src/commonMain/kotlin/androidx/compose/material3/tokens
- Apple HIG, Motion (undated). https://developer.apple.com/design/human-interface-guidelines/motion
- Apple HIG, Accessibility (undated). https://developer.apple.com/design/human-interface-guidelines/accessibility
- WWDC23, "Animate with springs" (June 2023). https://developer.apple.com/videos/play/wwdc2023/10158/
- WWDC18, "Designing Fluid Interfaces" (June 2018). https://developer.apple.com/videos/play/wwdc2018/803/
- Apple, SwiftUI `Spring(duration:bounce:)` (undated). https://developer.apple.com/documentation/swiftui/spring/init(duration:bounce:)
- NN/g, "Executing UX Animations: Duration and Motion Characteristics" (2020-02-09). https://www.nngroup.com/articles/animation-duration/
- NN/g, "Response Times: The 3 Important Limits" (1993). https://www.nngroup.com/articles/response-times-3-important-limits/
- IBM Carbon, Motion: Choreography (undated). https://carbondesignsystem.com/elements/motion/choreography/
- W3C, WCAG 2.2 (2024-12-12). https://www.w3.org/TR/WCAG22/
- W3C WAI, Understanding SC 2.3.3 Animation from Interactions. https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions.html
- W3C WAI, Understanding SC 2.3.1 Three Flashes. https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html
- W3C, WCAG 3.0 Working Draft (2026-09-10). https://www.w3.org/TR/wcag-3.0/
- W3C WAI, WCAG 3 Introduction (updated 2026-11-16). https://www.w3.org/WAI/standards-guidelines/wcag/wcag3-intro/
- web.dev, Performance budgets 101 (2018-11-05). https://web.dev/articles/performance-budgets-101

**Local checks (2026-12-15)**
- npm: versions, dist-tags and peer ranges for every package named here, including `tailwindcss`.
- BCD 8.1.13 and web-features 3.50.0, queried for `scrollbar-color` and `scrollbar-gutter`.
- Lenis 1.3.30 `dist/lenis.mjs`: the `respectReducedMotion` default.
- drei 10.7.9 `PerformanceMonitor`: read the source and ran it with sparse demand-mode frames.
- Ran the §3.1 reveal, the §3.3 `.sheet` fragment and the §5.2 GSAP block (gsap 3.15.1) in Chromium in LTR, RTL and reduced motion: the timeline applied only after the shorthand, GSAP entered from the inline end in both directions, and nothing animated under `reduce`.
- Ran the §2 checks and both `3d-webgl.md` skeletons in Playwright's Chromium 153.
- Sized three.js with esbuild 0.28.2 and gzip -9.
- The test files are in the authors' local test folder (not shipped with the skill).
