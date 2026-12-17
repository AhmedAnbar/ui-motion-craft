# 3D and WebGL

3D is usually the heaviest thing on a page: a large runtime before any model, GPU work every frame, and battery. Use it when depth carries meaning, pick the cheapest runtime that expresses the idea, and build so the page works without it. Versions, support and measured runtime sizes are in `platform-and-libraries.md`.

Labels: *(sourced)* = a source listed at the end; *(judgment)* = this skill's default; "observed practice" = seen on the public catalogue items listed in Sources (§5).

Contents: 1 When 3D earns its cost · 2 Decision ladder · 3 Architecture · 4 Performance · 5 Observed practice · 6 Motion in 3D · 7 Plain three.js skeleton · 8 React Three Fiber skeleton · 9 RTL · 10 Sources

## 1. When 3D earns its cost

| Earns it | Doesn't |
|---|---|
| **Spatial product:** furniture, hardware, buildings, anatomy, terrain. Depth is information. | **Decoration behind text:** costs contrast, battery and load time, says nothing. |
| **Configurable product:** the person changes materials, parts or angles and must see the result. | **A stand-in for real imagery:** a generic 3D object tells less than a photo of the product. |
| **A brand world** on an Explore surface, chosen as the plan's one memorable element. | **Operate and Read surfaces,** unless the data itself is spatial. |

Quick test *(judgment)*: "If this were a still image, what would the person lose?" If nothing they need, ship the image.

## 2. The decision ladder

Take the first rung that carries the idea; §5 shows the gap between rungs 2 and 4.

| Rung | Good for | Cost |
|---|---|---|
| 1. CSS 3D transforms + `perspective` | Tilt, flips, layered depth, objects built from planes | No runtime; compositor |
| 2. Canvas 2D | Particles, noise fields, generative lines, effects around real DOM text | Small code; easy to pause |
| 3. Pre-rendered video or image sequence | Cinematic camera moves, turntables, scroll-scrubbed product stories | Bytes, not GPU; frames are fixed |
| 4. three.js / React Three Fiber | Real-time interaction: a camera the person controls, configurators, live data | Largest runtime and GPU cost |

## 3. Architecture

- **Text stays in the DOM.** Headings, copy and calls to action are HTML over or beside the canvas, never painted into it, so they render before the 3D loads and stay selectable, translatable and readable by screen readers.
- **Readable overlays.** Text and controls over the scene sit on solid or frosted plates, checked against the worst frame behind them: 4.5:1 for text, 3:1 for controls *(sourced: WCAG 2.2)*. Make plates solid under `prefers-contrast: more`.
- **An alternative.** A poster with real `alt` text carries the meaning, and the canvas is `aria-hidden="true"`; with no poster, give the canvas `role="img"` and an `aria-label`. Anything done by dragging also gets buttons (views, next/previous) for keyboard users.
- **A static poster** with the canvas's aspect ratio, so nothing shifts. It is the no-JS, no-WebGL, loading and error state, and as a normal image it can be the LCP element.
- **Lazy-load** the 3D module when its section nears the viewport, or on interaction. Never block first paint or LCP on it.
- **Progress only when the wait is real.** Under about 1 s show only the poster; past about 10 s people need real progress *(sourced: NN/g response-time limits)*. Drive it from the loader (`LoadingManager`, drei `useProgress`), never a timer.
- **Context loss.** Browsers drop WebGL contexts under memory pressure or GPU resets. three.js calls `preventDefault()` on `webglcontextlost` so the context can come back (raw WebGL must do it itself). Show the poster while lost; render again on `webglcontextrestored`.
- **Fail loud.** If the renderer throws or a model fails to load: `console.error` the cause, keep the poster, and show a short message in a `role="status"` element. Never an empty box behind a silent `catch`.

## 4. Performance

- **Render on demand.** Nothing moves, nothing renders: render on control `change` events and state changes (R3F: `frameloop="demand"` + `invalidate()`). Pause continuous loops off-screen (IntersectionObserver) and in hidden tabs (`visibilitychange`).
- **Clamp DPR to 1–2** *(sourced: R3F docs)*: `Math.min(devicePixelRatio, 2)`, dropping to 1 when frames run long. R3F's `PerformanceMonitor` does this, but it times the gaps between rendered frames, so sparse on-demand frames look like a slow device: trust it only while frames are continuous (tested; see `platform-and-libraries.md`).
- **Spend pixels where the eye looks.** Render secondary layers (starfields, backdrops) at a lower resolution than the focal object (observed practice, §5).
- **Draw calls in the hundreds,** well short of 1000 *(sourced: R3F docs)*; check `renderer.info.render.calls`. Use `InstancedMesh` for repeats, share geometries and materials, and add LOD (`THREE.LOD`, drei `<Detailed>`).
- **Compressed assets.** KTX2/Basis textures (`KTX2Loader`) stay compressed on the GPU; Draco or meshopt shrink meshes. Their decoders are extra downloads, so load them with the scene. Each post-processing pass redraws the whole canvas: count passes as cost.
- **Dispose on unmount:** geometries, materials, textures, render targets, controls, renderer. R3F disposes what it creates from JSX but never `<primitive>` objects; cached glTF stays until `useGLTF.clear(url)`.
- **Budget by outcome.** No primary source gives a WebGL byte budget. Hold LCP ≤ 2.5 s at p75 on mobile and per-frame work near 10 ms *(sourced: web.dev)*, measured on a mid-range phone.

## 5. Observed practice

The catalogue items in Sources each disclose runtime, render passes, asset weight and a live FPS counter. Readings from December 2026, one Apple laptop at DPR 2, items that ran live in the page (the free tier):

| Item | Runtime | Weight | FPS shown |
|---|---|---|---|
| Particle network lighting up a real DOM wordmark | Canvas 2D | ~15 KB | ~118 |
| Tile ring orbiting behind a headline | Canvas 2D | ~19 KB | ~112 |
| Noise-shaded orb over a starfield | Raw WebGL + Canvas 2D | ~109 KB | ~120 |
| Full 3D landscape hero with HTML overlay | three.js | ~1.4 MB | ~38 |

The counter is the site's own, ~120 is probably the display cap, and the scenes differ: read the numbers as relative, not as benchmarks. Still, the Canvas 2D effects reached the cap with tens of kilobytes while the full three.js hero ran at about a third of it. Choose the cheapest rung; when three.js is needed, render on demand.

The same items also showed: the orb's starfield canvas at 1.5× against the orb at 2×; the orb pausing when not visible; the 3D hero keeping its headline and calls to action in HTML, with frosted plates behind controls and a reduced-motion path that lands on the final frame; and the wordmark effect drawing over real, selectable DOM text.

## 6. Motion in 3D

- **Camera moves are the biggest vestibular risk.** Moving the camera moves the whole visual field, and panning or scaling large areas is a known trigger *(sourced: MDN prefers-reduced-motion, W3C SC 2.3.3)*.
- **Under `reduce`** *(sourced: Apple HIG)*: no camera travel, auto-rotate, turntable or pointer parallax; relocate with a cut or short fade; keep a stationary frame of reference (horizon, floor, UI frame); keep direct manipulation but track the pointer exactly (damping off).
- **Scroll-linked camera work keeps native scroll.** Map scroll progress (CSS scroll timeline or `scrollY`) to the camera inside a `position: sticky` stage; never `preventDefault()` wheel or touch. Turn off controls zoom so the wheel scrolls the page, and override the inline `touch-action: none` that orbit controls set with `pan-y` (the skeleton CSS does), so vertical swipes still scroll. Under `reduce`, use one still per section instead of the scrub.
- **Damped orbit controls** feel physical; with on-demand rendering, request a frame on every `change` until the damping settles (as the skeleton does).
- **Interruptible.** A drag cancels any camera tween; input is never locked during a fly-to. Time a fly-to like an overlay move (`--dur-overlay`, `--ease-standard`); the focal tier is for the single authored moment only.
- **Ambient spin** longer than 5 seconds needs a visible pause control *(sourced: WCAG 2.2.2)*, stops off-screen and never runs under `reduce`.

## 7. Plain three.js skeleton

One product scene: poster, lazy import, on-demand rendering, and an idle spin with a pause control that appears once the scene is ready. Run headless in Chromium (versions in `platform-and-libraries.md`): lazy import, demand rendering, damping settle, pause, off-screen stop, reduced motion, wheel and touch-action scrolling, context loss and restore, and WebGL disabled all passed.

```html
<figure class="scene" data-state="loading">
  <img class="scene__poster" src="lamp.avif" alt="Walnut desk lamp, three-quarter view" width="1200" height="800">
  <canvas class="scene__canvas" aria-hidden="true"></canvas>
  <button class="scene__pause" type="button" aria-pressed="false">Pause motion</button>
  <p class="scene__msg" role="status"></p>
</figure>
<script type="module" src="page.js"></script>
```

```css
.scene { position: relative; aspect-ratio: 3 / 2; margin: 0; }
.scene > :is(img, canvas) { position: absolute; inset: 0; inline-size: 100%; block-size: 100%; }
.scene__poster { object-fit: cover; transition: opacity var(--dur-overlay) var(--ease-standard); }
.scene__canvas {
  opacity: 0; transition: opacity var(--dur-overlay) var(--ease-standard);
  touch-action: pan-y !important;  /* orbit controls set an inline 'none'; vertical swipes must still scroll */
}
.scene[data-state="ready"] .scene__canvas { opacity: 1; }
.scene[data-state="ready"] .scene__poster { opacity: 0; }  /* still in the accessibility tree */
.scene__pause, .scene__msg {
  position: absolute; inset-block-end: var(--space-3); inset-inline-end: var(--space-3); margin: 0;
  background: var(--surface); color: var(--text); border: 1px solid var(--line);
  border-radius: var(--radius-pill); padding: var(--space-2) var(--space-4);
}
.scene__msg { inset-inline: var(--space-3) auto; }
.scene__msg:empty { display: none; }
.scene:not([data-state="ready"]) .scene__pause { display: none; }  /* nothing to pause yet */
@media (prefers-reduced-motion: reduce) { .scene__pause { display: none; } }
```

```js
// page.js: three.js downloads only when the scene nears the viewport
const root = document.querySelector('.scene');
const near = new IntersectionObserver(async ([entry]) => {
  if (!entry.isIntersecting) return;
  near.disconnect();
  try {
    const { mountScene } = await import('./scene.js');
    mountScene(root);                      // returns dispose(); call it if the section is removed
  } catch (err) {
    console.error('[scene] failed to load', err);
    root.dataset.state = 'error';
    root.querySelector('.scene__msg').textContent = '3D view unavailable. Showing a still image.';
  }
}, { rootMargin: '200px 0px' });           // start a little early (judgment)
near.observe(root);
```

```js
// scene.js
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

export function mountScene(root) {
  const canvas = root.querySelector('.scene__canvas');
  const pause = root.querySelector('.scene__pause');
  const msg = root.querySelector('.scene__msg');
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  const fail = (text, err) => {
    console.error('[scene]', text, err ?? '');    // loud for developers
    root.dataset.state = 'error';                  // poster stays, message shows
    msg.textContent = text;
  };

  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
  } catch (err) {                                  // three.js throws when WebGL is unavailable
    fail('3D view unavailable. Showing a still image.', err);
    return () => {};
  }

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(35, 1, 0.1, 50);
  camera.position.set(0, 0.5, 6);
  scene.add(new THREE.HemisphereLight(0xffffff, 0x445566, 2.5));
  const geometry = new THREE.TorusKnotGeometry(1, 0.3, 160, 20);   // stand-in for your model
  const material = new THREE.MeshStandardMaterial({ color: 0x8a9bff, roughness: 0.4 });
  const model = new THREE.Mesh(geometry, material);
  scene.add(model);

  const controls = new OrbitControls(camera, canvas);
  controls.enableZoom = false;               // the wheel keeps scrolling the page
  controls.enableDamping = !reduce.matches;  // reduce: the camera tracks the pointer directly

  let queued = false, onScreen = false, userPaused = false, last = 0;
  const spinning = () => !userPaused && !reduce.matches && onScreen && !document.hidden;

  function frame(now) {
    queued = false;
    if (spinning()) { model.rotation.y += 0.3 * ((now - (last || now)) / 1000); last = now; }
    else last = 0;
    controls.update();                       // emits 'change' (and so a new frame) while damping settles
    renderer.render(scene, camera);
    if (root.dataset.state === 'loading') root.dataset.state = 'ready';
    if (spinning()) request();
  }
  function request() {
    if (queued || !onScreen || document.hidden) return;
    queued = true;
    requestAnimationFrame(frame);
  }
  controls.addEventListener('change', request);

  function resize() {
    const w = canvas.clientWidth, h = canvas.clientHeight;
    if (!w || !h) return;
    renderer.setPixelRatio(Math.min(devicePixelRatio, 2));   // clamp DPR to 1–2
    renderer.setSize(w, h, false);                           // false: CSS owns the display size
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    request();
  }
  const ro = new ResizeObserver(resize);
  ro.observe(canvas);
  const io = new IntersectionObserver(([e]) => { onScreen = e.isIntersecting; request(); });
  io.observe(root);
  document.addEventListener('visibilitychange', request);
  const onPref = () => { controls.enableDamping = !reduce.matches; request(); };
  reduce.addEventListener('change', onPref);
  pause.addEventListener('click', () => {
    userPaused = !userPaused;
    pause.setAttribute('aria-pressed', String(userPaused));
    request();
  });
  // three.js calls preventDefault() on context loss itself, so the browser may restore it.
  canvas.addEventListener('webglcontextlost', () => fail('3D view paused: the graphics context was lost.'));
  canvas.addEventListener('webglcontextrestored', () => { msg.textContent = ''; root.dataset.state = 'loading'; request(); });

  return function dispose() {
    ro.disconnect(); io.disconnect();
    document.removeEventListener('visibilitychange', request);
    reduce.removeEventListener('change', onPref);
    controls.dispose(); geometry.dispose(); material.dispose(); renderer.dispose();
  };
}
```

Notes: the 0.3 rad/s spin (about one turn per 20 s) is *(judgment)*; under `reduce` it never starts and the pause button is hidden. For a real model, load with `GLTFLoader` (plus a `LoadingManager` when heavy) and set `ready` after the model is added, not on the first empty frame. Without a bundler, map `three` and `three/addons/` to the same installed version.

## 8. React Three Fiber skeleton

The same scene in React, run headless in Chromium with the same checks plus a failed glTF URL and the DPR cap at 1× and 2×. It reuses the §7 CSS; `Canvas` passes `className` and `aria-hidden` to its wrapper `div`.

```jsx
import { Component, Suspense, useEffect, useRef, useState, useSyncExternalStore } from 'react';
import { Canvas } from '@react-three/fiber';
import { OrbitControls, PerformanceMonitor, useGLTF } from '@react-three/drei';

const RM = '(prefers-reduced-motion: reduce)';
const subscribeRM = (cb) => {
  const mq = matchMedia(RM);
  mq.addEventListener('change', cb);
  return () => mq.removeEventListener('change', cb);
};
const useReducedMotion = () =>
  useSyncExternalStore(subscribeRM, () => matchMedia(RM).matches, () => true); // server: assume reduce

function useOnScreen(ref) {
  const [on, setOn] = useState(false);
  useEffect(() => {
    const io = new IntersectionObserver(([e]) => setOn(e.isIntersecting));
    io.observe(ref.current);
    return () => io.disconnect();
  }, [ref]);
  return on;
}

class SceneBoundary extends Component {        // WebGL or loader failure: keep the poster, say so
  state = { failed: false };
  static getDerivedStateFromError() { return { failed: true }; }
  componentDidCatch(err) { console.error('[scene]', err); }
  render() {
    return this.state.failed
      ? <p className="scene__msg" role="status">3D view unavailable. Showing a still image.</p>
      : this.props.children;
  }
}

function Model({ url, onReady }) {
  const { scene } = useGLTF(url);              // suspends until loaded
  useEffect(() => onReady(true), [onReady]);
  return <primitive object={scene} />;
}

export function ProductScene({ url, poster, alt, spin = false }) {
  const ref = useRef(null);
  const reduce = useReducedMotion();
  const onScreen = useOnScreen(ref);
  const [paused, setPaused] = useState(false);
  const [ready, setReady] = useState(false);
  const [dpr, setDpr] = useState(1.5);
  const loop = spin && !reduce && !paused && onScreen;  // continuous frames only while worth it

  return (
    <figure ref={ref} className="scene" data-state={ready ? 'ready' : 'loading'}>
      <img className="scene__poster" src={poster} alt={alt} />
      <SceneBoundary>
        <Canvas className="scene__canvas" aria-hidden="true"
          style={{ position: 'absolute', inset: 0 }}       // R3F's wrapper is position: relative by default
          frameloop={loop ? 'always' : 'demand'}
          dpr={[1, loop ? dpr : 2]}                       // never above the device's own ratio
          camera={{ position: [0, 0.5, 6], fov: 35 }}>
          {/* PerformanceMonitor samples rendered frames: only trust it while frames are continuous */}
          {loop && <PerformanceMonitor onIncline={() => setDpr(2)} onDecline={() => setDpr(1)} />}
          <hemisphereLight args={['#ffffff', '#445566', 2.5]} />
          <Suspense fallback={null}>{/* three.js objects or null only: a DOM node here throws */}
            <Model url={url} onReady={setReady} />
          </Suspense>
          <OrbitControls makeDefault enableZoom={false} enableDamping={!reduce}
            autoRotate={loop} autoRotateSpeed={0.5} />
        </Canvas>
      </SceneBoundary>
      {spin && !reduce && (
        <button className="scene__pause" type="button" aria-pressed={paused}
          onClick={() => setPaused((p) => !p)}>Pause motion</button>
      )}
    </figure>
  );
}
```

Notes:
- With `spin` off, frames render only during a drag and while damping settles. With `spin` on, frames are continuous only while visible, unpaused and not under `reduce`, which is also the only time `PerformanceMonitor` reads fairly. On pause, damping glides the spin to a stop; frames stopped within about 3 s (measured). `autoRotateSpeed={0.5}` and the starting `dpr` of 1.5 are *(judgment)*.
- `<Canvas>` rethrows renderer and loader errors outward, hence `SceneBoundary` around it. The DOM poster is the loading state, because a `Suspense` fallback inside `<Canvas>` cannot be a DOM node.
- drei's `OrbitControls` sets `touch-action: none` on the wrapper it listens to; the §7 CSS overrides it with `pan-y`, so vertical swipes still scroll. `dpr={[1, …]}` keeps R3F from rendering above the device's own ratio.
- `useGLTF.preload(url)` starts a certain download early; `useGLTF.clear(url)` frees it for good.

## 9. RTL

Mirror 3D motion only where it means reading order. A "next" control that turns a ring, orbit or carousel moves content toward the inline start, so the next item arrives from the inline end; auto-advance and next/previous swipes follow the same rule. Read the direction as in `motion-system.md` §8:

```js
const dir = getComputedStyle(document.documentElement).direction === 'rtl' ? -1 : 1;
const reduce = matchMedia('(prefers-reduced-motion: reduce)');
const step = (2 * Math.PI) / itemCount;       // one item per step
items.forEach((item, i) => {                  // ring: a THREE.Group; lay items out in reading order
  const a = dir * i * step;
  item.position.set(Math.sin(a) * radius, 0, Math.cos(a) * radius);
});
let target = ring.rotation.y;
// three.js is right-handed with +y up: a negative rotation.y moves the front of the ring to the left.
function next() {
  target -= dir * step;                         // LTR: front moves left; RTL: front moves right
  if (reduce.matches) ring.rotation.y = target; // no travel under reduce: cut, then fade overlays if needed
  request();                                    // the frame loop eases rotation.y toward target
}
```

Both halves matter: flipping only the rotation would bring the *previous* item forward in RTL. Checked in Node with three.js: item 1 waits at the inline end and is frontmost after `next()` in both directions.

Do not mirror direct manipulation (a drag follows the pointer in every language), an ambient turntable spin, lighting, or the physical layout of a real object, such as which side a car's steering wheel is on.

## 10. Sources

All sources were accessed on 2026-12-15.

- React Three Fiber docs, Scaling performance: on-demand rendering, DPR 1–2, draw calls, instancing, LOD. https://github.com/pmndrs/react-three-fiber/blob/master/docs/advanced/scaling-performance.mdx
- MDN, prefers-reduced-motion: scaling and panning large objects as vestibular triggers. https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion
- W3C WAI, Understanding SC 2.3.3 Animation from Interactions. https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions.html
- W3C, WCAG 2.2: 1.4.3 and 1.4.11 contrast, 2.2.2 Pause, Stop, Hide. https://www.w3.org/TR/WCAG22/
- Apple Human Interface Guidelines, Motion and Accessibility: Reduce Motion, avoiding a rotating world, fades to relocate, a stationary frame of reference, tracking gestures directly. https://developer.apple.com/design/human-interface-guidelines/motion and https://developer.apple.com/design/human-interface-guidelines/accessibility
- NN/g, "Response Times: The 3 Important Limits". https://www.nngroup.com/articles/response-times-3-important-limits/
- web.dev, Web Vitals (LCP ≤ 2.5 s at p75). https://web.dev/articles/vitals
- web.dev, Rendering performance (about 10 ms of work per frame). https://web.dev/articles/rendering-performance
- Observed practice, threeui.com free items:
  - https://threeui.com/text-animation/semantic-bloom
  - https://threeui.com/text-animation/gallery-heading/rising-diagonal
  - https://threeui.com/backgrounds/energy-orb/energy-orb
  - https://threeui.com/hero/sylva/living-green
  - Terms (community code is MIT): https://threeui.com/terms
- Local tests of both skeletons, the `PerformanceMonitor` demand-mode check and the RTL sign check: the authors' local test folder (not shipped with the skill).
