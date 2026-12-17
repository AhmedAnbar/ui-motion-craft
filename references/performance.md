# Performance

Motion is where performance becomes visible. A slow page with no animation feels slow. A slow page *with* animation stutters, lags behind the finger and shifts under the cursor, and people blame the design. This file covers how to keep motion inside the frame budget, and how to keep heavy runtimes from hurting load.

Numbers marked *(sourced)* come from the documents in the Sources list at the end. Numbers marked *(judgment)* are this skill's defaults. Numbers marked *(derived)* are arithmetic on sourced values. Browser support and measured library sizes live in `platform-and-libraries.md`.

Contents:
1. Core Web Vitals
2. The frame budget and the pixel pipeline
3. Compositor-friendly animation and FLIP
4. `will-change` discipline
5. Layout thrash
6. `content-visibility`
7. Heavy runtimes: three.js, Rive, dotLottie, video
8. Images and fonts
9. Measuring
10. Budgets

---

## 1. Core Web Vitals

| Metric | Good | Poor | Motion angle |
|---|---|---|---|
| LCP (Largest Contentful Paint) | ≤ 2.5 s | > 4.0 s | Hero animations, 3D and video must not delay or replace the largest element. |
| INP (Interaction to Next Paint) | ≤ 200 ms | > 500 ms | Feedback can't paint while the main thread is busy. |
| CLS (Cumulative Layout Shift) | ≤ 0.1 | > 0.25 | Animating layout properties or inserting content late moves things under the cursor. |

All thresholds are *(sourced: web.dev Web Vitals)*.
- Measure at the **75th percentile** of real visits, split by mobile and desktop *(sourced)*.
- INP replaced First Input Delay *(sourced: web.dev INP)*.

**INP is a motion concern.**
- A 150 ms hover or press transition is worthless if a long task delays the frame that starts it. The person sees nothing and clicks again.
- Keep click and keydown handlers short. Paint the visual response first, by toggling a class or state, and defer heavy work to a later task.
- Never run per-frame animation work in JavaScript on the main thread when CSS or the compositor can do it.

**CLS and motion** *(sourced: web.dev CLS)*:
- Changes to `transform` (and the individual `translate`, `scale`, `rotate` properties) do not count as layout shifts. Changes to `top`, `left`, `width` or `height` do.
- Shifts within 500 ms of a discrete input (tap, click, key press) are excluded. So an accordion that opens on click is fine. A banner that slides in by itself and pushes content down is not.

---

## 2. The frame budget and the pixel pipeline

**The budget.**
- At 60 Hz the browser has about 16.7 ms per frame. After its own overhead, your work has to fit in roughly **10 ms** *(sourced: web.dev Rendering performance)*.
- At 120 Hz the whole frame is about 8.3 ms, so the budget shrinks proportionally *(derived)*.
- When work overruns the budget, frames are dropped and motion judders.

**The pixel pipeline** *(sourced: web.dev Rendering performance)*. Each frame can run up to five stages:

```
JavaScript ──► Style ──► Layout ──► Paint ──► Composite
```

| You change | Stages that run | Examples |
|---|---|---|
| Geometry | all five | `width`, `height`, `top`, `left`, `margin`, `padding`, `font-size`, `inset` |
| Paint only | Style, Paint, Composite | `color`, `background-color`, `box-shadow`, `border-radius` |
| Compositor only | Style, Composite | `transform`, `translate`, `scale`, `rotate`, `opacity` |

Aim every animation at the last row. `filter` and `clip-path` sit in between: their cost depends on the area and the engine. Use them on small elements and measure (`motion-system.md` §7).

---

## 3. Compositor-friendly animation and FLIP

- **Animate the cheap properties.** Use `transform` and `opacity`; they skip layout and paint *(sourced: web.dev, compositor-only properties)*.
- **Prefer the individual transform properties** `translate`, `scale` and `rotate`. They compose with each other and with `transform`, so a hover lift (`translate`) and a press (`scale`) on the same element don't overwrite each other. The `--motion` and `--dir` multipliers slot straight into them.
- **Animate size and position changes with FLIP, View Transitions, or the existing library's layout animation** (Motion's `layout` uses transforms *(sourced: motion.dev)*). Don't use `width`, `height`, `top` or `left`.

**FLIP: First, Last, Invert, Play.**
1. Measure the element.
2. Apply the real layout change.
3. Measure again.
4. Animate a transform from the old position back to zero.

The layout changes once, and every frame after that is compositor-only.

```js
// FLIP for a position change. Deltas come from real layout, so RTL is mirrored automatically.
// WAAPI and the `translate` property are both widely available, so no feature gate is needed.
function flip(el, change) {
  const first = el.getBoundingClientRect();
  change();                                             // the real DOM or class change
  const last = el.getBoundingClientRect();
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return; // final layout, no travel
  const root = getComputedStyle(document.documentElement);
  el.animate(
    [{ translate: `${first.left - last.left}px ${first.top - last.top}px` }, { translate: '0 0' }],
    {
      duration: parseFloat(root.getPropertyValue('--dur-overlay')),
      easing: root.getPropertyValue('--ease-standard').trim(),
    }
  );
}
```

- Content is never hidden. The element sits at its final layout throughout, and the animation only offsets it.
- For size changes, a `scale` FLIP distorts children and text. Use View Transitions, the library's layout animation, or the recipes in `motion-recipes.md`.

---

## 4. `will-change` discipline

MDN describes `will-change` as a last resort for an existing performance problem, not a precaution *(sourced: MDN will-change)*. Each promoted layer costs GPU memory.

- **Don't put it in a static stylesheet** on many elements, and never on `*` or large containers. The audit flags this as `will-change-static`.
- **Add it just before a known heavy animation and remove it after.** Example: a card whose large image scales on hover gets `will-change` on the image when the pointer enters, and loses it when the pointer leaves.
- **Remove it on an event that always fires.** `transitionend` never fires when the transition is cancelled or never starts (touch, a hover-gated rule), and the layer would stay promoted.
- **Add it only after measuring.** If the animation is already smooth in the Performance panel, it doesn't need `will-change`.

```js
const img = card.querySelector('img');   // the element that actually scales
card.addEventListener('pointerenter', () => { img.style.willChange = 'scale'; });
card.addEventListener('pointerleave', () => { img.style.willChange = 'auto'; });
```

---

## 5. Layout thrash

Reading layout (`getBoundingClientRect`, `offsetTop`, `offsetHeight`, `scrollTop`) after writing styles forces the browser to compute layout immediately. Doing that inside a loop forces one layout per iteration *(sourced: web.dev Rendering performance; paraphrase)*.

```js
// Thrash: each read after a write forces a fresh layout.
for (const el of items) {
  el.classList.add('is-measured');
  el.style.setProperty('--top', `${el.offsetTop}px`);
}

// Batched: all reads first, then all writes.
const tops = items.map((el) => el.offsetTop);
items.forEach((el, i) => {
  el.classList.add('is-measured');
  el.style.setProperty('--top', `${tops[i]}px`);
});
```

- **Don't read layout in scroll handlers.** Use CSS scroll-driven animations where supported. Otherwise use `IntersectionObserver` for "is it on screen", and the library's scroll helper, which batches reads.
- **Use `ResizeObserver` instead of polling sizes.**
- **Mark scroll and touch listeners `{ passive: true }`** unless they truly need `preventDefault()`. Scroll hijacking is banned anyway (`SKILL.md` quality floor).

---

## 6. `content-visibility`

`content-visibility: auto` skips rendering work for sections far from the viewport *(sourced: MDN content-visibility)*.
- Pair it with `contain-intrinsic-size: auto <length>`. The section then reserves an estimated size before its first render and remembers its real size afterwards. Without it, the scrollbar jumps and content shifts.

```css
.long-page > section {
  content-visibility: auto;
  contain-intrinsic-size: auto 800px; /* estimate of a typical section's block size (judgment) */
}
```

- Use it on long, below-the-fold content such as articles, feeds and docs. Don't use it on the hero or the LCP element.
- Older engines did not search skipped content with find-in-page. See `platform-and-libraries.md` for support.

---

## 7. Heavy runtimes: three.js, Rive, dotLottie, video

three.js, the Rive WASM runtime, the dotLottie WASM player and background video are each large. Their measured sizes are in `platform-and-libraries.md`.

Rules:
- **Never put them on the LCP critical path.** The LCP element should be HTML text or a plain image or poster.
- **Load them after first paint:** on interaction ("View in 3D"), or when the section approaches the viewport.
- **Keep the static fallback.** A poster image stays visible until the runtime has drawn its first frame, and stays forever if loading fails or motion is reduced.
- **Pause when off-screen and when the tab is hidden.** For 3D, render on demand rather than every frame (`3d-webgl.md`).

```js
// Load a 3D scene only as its section approaches. The poster <img> inside #scene stays until replaced.
const host = document.querySelector('#scene');
const io = new IntersectionObserver(async ([entry]) => {
  if (!entry.isIntersecting) return;
  io.disconnect();
  const { mountScene } = await import('./scene.js');  // three.js is only imported here
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  mountScene(host, { still });                       // still: render one frame, no camera motion
}, { rootMargin: '200px' });                         // start a little early (judgment)
io.observe(host);
```

**Video:**
- **Give it a `poster`,** so something meaningful shows before and instead of playback.
- **Below the fold, use `preload="none"`** (or `metadata`), so nothing downloads until needed.
- **Decorative background video:** `muted playsinline loop`, `aria-hidden="true"`, and a visible pause button (WCAG 2.2.2). Autoplay blocking generally exempts muted media *(sourced: MDN Autoplay guide)*, and `playsinline` asks phones to play inline instead of fullscreen.
- **Start it from script only when it is visible and motion is not reduced.** Pause it when it leaves the viewport.

```html
<video class="bg-video" muted playsinline loop preload="none" poster="hero.avif" aria-hidden="true">
  <source src="hero.webm" type="video/webm">
  <source src="hero.mp4" type="video/mp4">
</video>
```

```js
const video = document.querySelector('.bg-video');
const reduce = matchMedia('(prefers-reduced-motion: reduce)');
new IntersectionObserver(([e]) => {
  if (e.isIntersecting && !reduce.matches && !video.dataset.userPaused) {
    video.play().catch(() => {});  // autoplay refused: the poster remains, which is the designed fallback
  } else {
    video.pause();
  }
}).observe(video);
```

The pause button sets `video.dataset.userPaused` and calls `pause()`. Also pause on `visibilitychange` when `document.hidden`.

---

## 8. Images and fonts

**Images** *(sourced: web.dev Optimize LCP; MDN Responsive images)*:
- **Reserve space.** Always set `width` and `height` attributes, or `aspect-ratio`, so images reserve their box before loading (CLS).
- **Serve the right size.** Use `srcset` with `sizes` so phones don't download desktop images. Serve modern formats (AVIF, WebP) through `<picture>` with a fallback.
- **Use `loading="lazy"` below the fold, and never on the LCP image.** web.dev says lazy-loading the LCP image always delays it.
- **Prioritise the LCP image.** Mark it `fetchpriority="high"`, or preload it when CSS references it.
- **Don't fade or slide in the LCP image from `opacity: 0`.** It looks like a slower load, and a reveal that waits for script can leave it hidden.

**Fonts** *(sourced: web.dev Best practices for fonts)*:
- **Subset and compress.**
  - Serve WOFF2.
  - Split large fonts by `unicode-range`, so a page downloads only the scripts it uses.
  - For Arabic and other complex scripts, keep the OpenType shaping features in the subset, and check that joined letters still render joined.
- **Choose `font-display` per role.**
  - `swap` suits display and brand type that must eventually show.
  - `optional` suits body text. It limits the text-render delay to about 100 ms *(sourced)* and avoids swap layout shifts.
- **Reduce swap shift.** Tune the fallback font with `size-adjust` and the metric override descriptors, so the swap barely moves text.
- **Preload sparingly.** Preload at most the one font the first screen needs, because every preload competes with the LCP resource.
- **Don't animate font metrics.** Animating `font-size`, `letter-spacing` or variable-font axes such as `font-weight` or `font-variation-settings` re-runs layout every frame. Animate `scale` on a wrapper instead, or keep the axis change short and on a small element.

---

## 9. Measuring

**Field vs lab.**
- Field data, from real users at p75, decides whether you pass the Core Web Vitals. Lab data, from your machine or a CI run, explains why.
- Collect field data with real-user monitoring (the `web-vitals` library is the common choice) or a CrUX report.
- `LargestContentfulPaint` and Event Timing (INP) can be measured across engines. **CLS field data (`LayoutShift`) is Chromium-only**, so CLS numbers describe Chromium users only. See `platform-and-libraries.md`.

**Chrome DevTools Performance panel** *(sourced: Chrome DevTools docs; describe-level only, as panel details change)*:
- Record while running the interaction or scroll, with CPU throttling enabled (4× or 6× slowdown, *(judgment)*) to approximate a mid-range phone.
- Look for:
  - long tasks before the first frame of feedback (INP);
  - Layout or Paint work inside animation frames (wrong properties, or layout thrash);
  - frames that miss the budget.
- Live metrics in the panel show LCP, CLS and INP for the current page.

**Long Animation Frames (LoAF).**
- A long animation frame is a rendering update delayed by more than 50 ms *(sourced: Chrome for Developers)*.
- The API attributes the delay to scripts, which makes it the best tool for "what blocked this frame".
- It is Chromium-only and not Baseline, so feature-detect it and treat it as a diagnostic.

```js
if (PerformanceObserver.supportedEntryTypes?.includes('long-animation-frame')) {
  new PerformanceObserver((list) => {
    for (const f of list.getEntries()) {
      console.log(Math.round(f.duration), f.scripts.map((s) => s.sourceURL || s.invoker));
    }
  }).observe({ type: 'long-animation-frame', buffered: true });
}
```

---

## 10. Budgets

**No current authoritative byte budgets exist.**
- The only primary numeric budget found is web.dev's 2018 starter budget: under 170 KB of compressed critical-path resources *(sourced, dated: web.dev Performance budgets 101)*. It predates current devices and formats, so treat it as history, not a standard.
- No primary source with byte budgets for WebGL or video was found.

**Gate on outcomes instead:**

| Gate | Target | Basis |
|---|---|---|
| LCP, mobile, p75 | ≤ 2.5 s | *(sourced: web.dev)* |
| INP, p75 | ≤ 200 ms | *(sourced: web.dev)* |
| CLS, p75 | ≤ 0.1 | *(sourced: web.dev)* |
| Main-thread work per animation frame | ≤ ~10 ms | *(sourced: web.dev Rendering performance)* |
| Long animation frames during a scroll or transition | none over 50 ms | *(sourced threshold; judgment as a gate)* |

**Starting budgets for motion work.** These are all *(judgment)*. Use them until field data says otherwise, then tighten or relax them on evidence.

| Item | Starting budget *(judgment)* |
|---|---|
| Motion JavaScript loaded before first interaction | 0 KB if CSS can express the motion. Otherwise ≤ ~30 KB compressed, and only the library the project already ships. |
| A new animation library | Only when the motion plan needs physics, gesture velocity, complex timelines or 3D (`SKILL.md` step 5). |
| Heavy runtime (3D, Rive, dotLottie) | 0 KB before LCP. Loaded on interaction or near the viewport. |
| LCP image or poster on mobile | ≤ ~150 KB |
| Elements animating at the same time in one view | ≤ ~10 |
| Background video | ≤ ~1.5 MB on mobile, a loop of ≤ ~10 s, no audio track, a poster image, and no autoplay under reduced motion |
| Paint-heavy effects (`blur`, `backdrop-filter`, large shadows) | ≤ ~25% of the viewport area, never animated across the full viewport |

---

## Sources

- web.dev, Web Vitals: https://web.dev/articles/vitals
- web.dev, Interaction to Next Paint: https://web.dev/articles/inp
- web.dev, Defining the Core Web Vitals thresholds: https://web.dev/articles/defining-core-web-vitals-thresholds
- web.dev, Cumulative Layout Shift: https://web.dev/articles/cls
- web.dev, Rendering performance: https://web.dev/articles/rendering-performance
- web.dev, Stick to compositor-only properties and manage layer count: https://web.dev/articles/stick-to-compositor-only-properties-and-manage-layer-count
- web.dev, Optimize Largest Contentful Paint: https://web.dev/articles/optimize-lcp
- web.dev, Best practices for fonts: https://web.dev/articles/font-best-practices
- web.dev, Performance budgets 101: https://web.dev/articles/performance-budgets-101
- Chrome for Developers, Long Animation Frames API: https://developer.chrome.com/docs/web-platform/long-animation-frames
- Chrome DevTools, Performance features reference: https://developer.chrome.com/docs/devtools/performance/reference
- MDN, will-change: https://developer.mozilla.org/en-US/docs/Web/CSS/will-change
- MDN, content-visibility: https://developer.mozilla.org/en-US/docs/Web/CSS/content-visibility
- MDN, `<video>`: https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/video
- MDN, Responsive images: https://developer.mozilla.org/en-US/docs/Web/HTML/Guides/Responsive_images
- MDN, font-display: https://developer.mozilla.org/en-US/docs/Web/CSS/@font-face/font-display
- MDN, Autoplay guide for media and Web Audio APIs: https://developer.mozilla.org/en-US/docs/Web/Media/Guides/Autoplay
- motion.dev, layout animations: https://motion.dev/docs/react-layout-animations
