# Motion system

The rules and tokens behind every animation this skill produces. The recipes in `motion-recipes.md` are built from these, so read this file first when you are unsure *why* a recipe does something.

Contents:
1. What motion is for
2. The tiers and their tokens
3. Easing
4. Springs
5. Choreography and stagger
6. Hover, press and focus
7. Interruptibility and choosing properties
8. Right-to-left and bidirectional motion
9. Reduced motion
10. Ambient and looping motion
11. The motion plan

Sourcing: numbers marked *(sourced)* come from the documents in **Sources** at the end of this file. Numbers marked *(judgment)* are this skill's defaults: sensible starting points, not standards.

---

## 1. What motion is for

Motion earns its place by doing one of four jobs:

| Job | Example | Question it answers |
|---|---|---|
| **Feedback** | A button depresses; a toggle slides; a field shakes gently on error | "Did that work?" |
| **Continuity** | A card expands into its detail view; a tab indicator slides to the new tab | "Where did that come from / go?" |
| **Attention** | A new notification enters; an error summary appears | "What changed that I need to see?" |
| **The authored moment** | One hero entrance or one scroll story on a landing page | "Why should I remember this?" |

If a proposed animation does none of these, it is decoration. Decoration is not forbidden, but it is the first thing to cut, and it always disappears under reduced motion.

People spend far more time on Operate and Read surfaces than on heroes. So feedback and continuity matter more than spectacle. A dashboard with crisp 150 ms feedback feels better made than a landing page with a dozen fade-ups.

---

## 2. The tiers and their tokens

Pick the tier by consequence, not by how important the element feels. Token names match `assets/tokens.css`.

| Tier | Token(s) | Value | Use for | Basis |
|---|---|---|---|---|
| Press | `--dur-press` | 100 ms | `:active` scale or shift | *(sourced)* ~100 ms feels instant (NN/g) |
| Feedback | `--dur-feedback` / `--dur-feedback-out` | 150 / 120 ms | hover, toggle, checkbox, small colour changes | *(sourced)* NN/g 100–200 ms; M3 short tokens 50–200 ms |
| State | `--dur-state` / `--dur-state-exit` | 250 / 200 ms | tab change, accordion, inline validation, small popovers | *(sourced)* NN/g 200–300 ms for screen changes; M3 medium |
| Overlay / layout | `--dur-overlay` / `--dur-overlay-exit` | 300 / 200 ms | dialogs, drawers, sheets, view transitions, list reordering | *(sourced)* M3 medium 250–400 ms; NN/g ≤ 400 ms for large moves |
| Focal | `--dur-focal` | 900 ms (range 600–1200) | the one authored entrance or story beat on a Persuade or Explore surface | *(judgment)* |
| Stagger, list | `--stagger` | 30 ms | items of a real list appearing together | *(sourced)* Carbon's example: 20 ms steps, whole sequence within 500 ms |
| Stagger, focal | `--stagger-focal` | 60 ms | words or lines inside the focal moment only | *(judgment)* |

Rules that come with the tiers:

- **Exits are faster than entrances.** An entering element needs to be understood; a leaving one just needs to get out of the way *(sourced: NN/g)*.
- **Distance and size lengthen duration within a tier.** A 4 px nudge at 300 ms feels sluggish. A full-screen sheet at 150 ms feels violent *(sourced: NN/g)*.
- **Above ~400 ms, motion starts to feel like waiting** *(sourced: NN/g)*. Only the focal tier goes past it, once per view.
- **The focal moment must not gate reading.** The headline is legible within about a second, even mid-animation, and the primary action works immediately.
- **Feedback motion on high-frequency actions should be nearly invisible.** Think typing, list navigation with arrow keys, or toggling the same control repeatedly. Repetition turns delight into friction *(sourced: Apple HIG motion)*.

Distances *(judgment)*:

| Motion | Distance |
|---|---|
| Hover lift | 1–3 px |
| Press | scale 0.97–0.985, or 1 px down |
| Popover travel | 4–8 px |
| Toast or panel travel | 8–24 px, or its own size if it slides from an edge |
| Image zoom on hover | 1.02–1.04, inside a clipped frame |

Big translations are a vestibular trigger, so smaller is safer as well as calmer.

---

## 3. Easing

| Token | Curve | Use |
|---|---|---|
| `--ease-standard` | `cubic-bezier(0.2, 0, 0, 1)` | Things moving on screen from A to B; state changes *(sourced: M3 standard)* |
| `--ease-enter` | `cubic-bezier(0.05, 0.7, 0.1, 1)` | Arrivals: fast in, long gentle settle *(sourced: M3 emphasized-decelerate)* |
| `--ease-exit` | `cubic-bezier(0.3, 0, 0.8, 0.15)` | Departures: start gently, accelerate away *(sourced: M3 emphasized-accelerate)* |
| `--ease-focal` | `cubic-bezier(0.16, 1, 0.3, 1)` | The focal entrance: an exponential-out feel *(judgment)* |
| `linear` | — | Only for continuous, non-spatial mappings: progress bars, scroll-linked scrubs, colour cycles, marquees |

- Never use `linear` for spatial UI motion. Real objects accelerate and decelerate, and linear motion reads as mechanical.
- Avoid the browser's default `ease` for anything that matters. It is a compromise curve with no intent.
- Keep one curve per job across the product. Mixed easings in one interface read as unfinished.

---

## 4. Springs

Use a spring when motion should respond to *velocity* or be *interrupted and redirected*: drag-to-dismiss, flicks, sheets that follow a finger, layout changes that may be retriggered mid-flight. CSS easing cannot carry velocity from an interrupted gesture; a JS spring (Motion, GSAP's physics plugins, a hand-rolled integrator) can.

**Default to no overshoot.**
- Apple's fluid-interface guidance starts at 100% damping and adds bounce only when the gesture itself had momentum *(sourced)*.
- Material 3's "standard" scheme uses a damping ratio of 0.9. Its colour and opacity springs are critically damped (ratio 1.0), so they never overshoot *(sourced)*.

Material 3 spatial springs, converted for libraries that take absolute damping (`damping = 2 × ratio × √stiffness`, mass 1):

| Spring | Stiffness | Damping ratio | `damping` (mass 1) | Use |
|---|---|---|---|---|
| Standard fast | 1400 | 0.9 | 67 | small components, toggles |
| Standard default | 700 | 0.9 | 48 | most layout and overlay motion |
| Standard slow | 300 | 0.9 | 31 | large surfaces |
| Expressive default | 380 | 0.8 | 31 | brand moments with a little life |
| Expressive fast | 800 | 0.6 | 34 | playful confirmations: use sparingly |

How to express these in each library:
- **Motion (motion.dev):** `{ type: "spring", stiffness: 700, damping: 48, mass: 1 }`. Or use its perceptual form, `{ type: "spring", visualDuration: 0.3, bounce: 0 }`, where `bounce: 0` means no overshoot. Raise `bounce` toward 0.2 only for momentum gestures.
- **SwiftUI-style `duration` + `bounce`:** these map to the same mental model.
- **Pure CSS:** a `linear()` easing can approximate a spring curve. It is time-based, so it loses velocity on interruption. Use it for one-shot motion only.

---

## 5. Choreography and stagger

- **Stagger only things that are a list to the reader:** search results, a feature grid, a menu. Never stagger every section of a page into view. That's the "everything fades up" tell, and it makes scrolling feel slow.
- **Keep the whole sequence short.** Use `--stagger` (30 ms) and cap the total at about 300–500 ms. For long lists, stagger only the first 6–8 visible items and show the rest at once.
- **Order by stability, then importance.** Bring in the frame first (layout, header), then content, and the primary action last, so it lands when the eye arrives *(sourced: Carbon)*.
- **Choreograph the focal moment.** Within the focal moment, the headline can enter by word or line with `--stagger-focal` (60 ms), with supporting copy and the CTA on later beats. The whole moment still resolves in about 1–1.5 s, and the text is readable throughout.
- **Leave the way you came.** A sheet that slid up dismisses down. A card that expanded collapses back into its origin *(sourced: Apple HIG)*.
- **Run entrances once.** An element already on screen never replays its entrance when the user scrolls back, resizes or re-renders. Track a "has entered" state, or use `@starting-style`, which only fires on first render.

---

## 6. Hover, press and focus

- **Only apply hover effects for real pointers:** `@media (hover: hover) and (pointer: fine) { … }`. On touch, hover styles stick after a tap and look like a bug.
- **Keep the hit area still.** If a card lifts on hover, lift an inner layer, not the element that receives the pointer. Otherwise the edge moves out from under the cursor and flickers between states. Never push neighbouring elements around.
- **Give keyboard focus the same signal.** Write `:hover` and `:focus-visible` together (or `:is(:hover, :focus-visible)`), so keyboard users get the same signal. When the hover moves a child, such as an arrow nudging inside a button, key the state on the element that takes focus: `.btn:is(:hover, :focus-visible) .icon`. A rule written as `.btn:hover .icon` alone leaves keyboard users without the signal. `audit_motion.py` flags it as `hover-no-focus-twin`.
- **Make hover-out a little faster than hover-in** (`--dur-feedback-out`). Lingering exits feel laggy.
- **Use press feedback** (`:active`) at `--dur-press`. It is what makes a button feel physical. Keep it subtle: scale ~0.98, or a 1 px shift.
- **Delay preview reveals on hover-in only.** A tooltip or preview that appears on hover may wait 300–500 ms before showing, so it doesn't fire while the pointer passes through. Put that `transition-delay` on the hover-in state only, so it disappears promptly.

---

## 7. Interruptibility and choosing properties

**Interruptible.**
- People must be able to act mid-animation: click the next tab, close the drawer while it opens, scroll past a reveal. Never disable input while something animates.
- CSS **transitions** retarget smoothly from wherever they are. CSS **keyframe animations** do not. Prefer transitions (or springs) for anything a user can trigger repeatedly.

**Pick the property by meaning.** Start with the cheap ones.

| Meaning | Properties | Cost |
|---|---|---|
| Move, grow, appear | `translate`, `scale`, `rotate`, `opacity` | Compositor: cheap |
| Reveal or wipe | `clip-path: inset()`, masks | Usually cheap; keep areas small |
| Depth or focus | `filter: blur()`, shadows, `backdrop-filter` | Paint-heavy: small areas, short durations |
| Continuity of layout | View Transitions, FLIP (measure, then animate transforms), Motion `layout` | Cheap if transform-based |
| Energy or brand | colour, gradients (via `@property`), shaders | Varies: measure |

Avoid animating `width`, `height`, `top`, `left`, `margin`, `padding` or `font-size`: they force layout every frame. To animate to `height: auto`, use the `grid-template-rows: 0fr → 1fr` technique (browser-tested in Chromium; see `motion-recipes.md`, the disclosure recipe), or `interpolate-size` as an enhancement where supported. Both touch layout, which is acceptable for short disclosures.

Don't stack techniques on one element (blur + scale + rotate + colour + shadow). One clear change reads better and costs less.

---

## 8. Right-to-left and bidirectional motion

Arabic, Hebrew, Persian and Urdu interfaces read from right to left. Layout mirrors easily with logical properties. **Motion does not mirror itself**, because `translate`, `transform-origin`, `scrollLeft`, `x` values in JS libraries, and swipe deltas are all physical. A slide-in that says "next" in English says "back" in Arabic unless you flip it.

**Mirror these:**

1. **Directional transitions.** "Forward" means toward the inline end.
   - In LTR, the next step enters from the right and the old step leaves to the left.
   - In RTL it is the reverse.
   - Use a direction multiplier:

     ```css
     :root { --dir: 1; }
     :root:dir(rtl) { --dir: -1; }
     .step-enter { translate: calc(var(--dir) * 24px) 0; }
     ```

     In JS, read it once with `const dir = getComputedStyle(document.documentElement).direction === 'rtl' ? -1 : 1` and multiply every `x` you pass to Motion or GSAP.
2. **Origins.** `transform-origin` has no logical keywords. A progress bar that grows with `scale` from the left in LTR must grow from the right in RTL:

   ```css
   .bar { transform-origin: left; }
   .bar:dir(rtl) { transform-origin: right; }
   ```

   The same applies to anything that "grows from the start edge".
3. **Directional icons that move.** Back and forward arrows, chevrons on disclosure rows and "send" glyphs mirror, along with any animation that nudges them (a hovering "→" moves toward the inline end).
4. **Swipe gestures.** In LTR, swiping toward the left reveals the next item. In RTL, swiping toward the right does. Carousels, onboarding and dismissible cards must flip the delta.
5. **Horizontal scroll progress.** In RTL, `scrollLeft` starts at 0 and goes *negative* as you scroll toward the end. Use `Math.abs(el.scrollLeft) / (el.scrollWidth - el.clientWidth)` for progress. CSS `scroll()` timelines with the `inline` axis handle this for you.
6. **Marquees and tickers.** Move them toward the inline start, so content arrives from the inline end in reading order.

**Do not mirror these:**
- clocks;
- media playback controls (play, fast-forward), which describe tape direction, not reading direction;
- charts with a time axis that the product deliberately keeps left-to-right;
- logos;
- checkmarks.

**Joined scripts and per-letter effects.**
- Arabic letters connect to their neighbours. Splitting a word into per-character `inline-block` spans, which every per-letter animation needs, breaks the joins and shows isolated letter forms. The result is broken text, not a stylistic effect.
- For Arabic and other connected or complex scripts (Devanagari, Thai, Bengali…):
  - animate per **word** or per **line**;
  - or reveal the whole line with `clip-path` / a mask;
  - split with `Intl.Segmenter` (`granularity: 'word'`), never with `split('')`.
- Also avoid `letter-spacing` "tracking" effects on Arabic text. Spacing letters apart breaks the connected script.

**Numbers.** Count-up animations should format each frame with `Intl.NumberFormat(locale)`, so Arabic-Indic digits and separators appear where the locale uses them.

---

## 9. Reduced motion

`prefers-reduced-motion: reduce` means the person asked for *less movement*. Often that is because motion makes them dizzy or nauseous (vestibular disorders). It does not mean "no feedback".

Under `reduce`:
- **Remove:**
  - parallax;
  - zooms or scales of large areas;
  - spins;
  - large or full-screen translations;
  - scroll-scrubbed movement;
  - smooth-scroll libraries;
  - auto-playing video;
  - 3D camera moves the user did not drive (fly-throughs, auto-rotate, scroll-driven camera travel). User-dragged orbit can stay, with inertia/damping off (see `3d-webgl.md`).
- **Keep:** short opacity fades and colour changes that explain a state change, focus rings, and progress indicators, including a thin bar that tracks reading or scroll progress. Under `reduce`, keep that bar thin and in the page chrome; never let a scene move with it.
- **Replace** directional slides with cross-fades. A View Transition can still cross-fade.
- **Land on the final state.** Every reveal shows its finished frame immediately. Nothing stays hidden waiting for an animation that will not run.

The pattern used throughout the recipes is a **motion multiplier**. Distances are multiplied by `--motion`, so they collapse to zero while opacity still fades:

```css
:root { --motion: 1; }
@media (prefers-reduced-motion: reduce) { :root { --motion: 0; } }

.toast { translate: 0 calc(var(--motion) * 16px); opacity: 0; }
.toast.is-open { translate: 0 0; opacity: 1; }
```

Purely decorative or vestibular keyframes go inside `@media (prefers-reduced-motion: no-preference) { … }`, so they never run under `reduce`.

In JS and libraries:
- **JS:** `const rm = matchMedia('(prefers-reduced-motion: reduce)')`. Check `rm.matches`, and listen for `change`, because people toggle it.
- **Motion (React):** wrap the app in `<MotionConfig reducedMotion="user">`. It drops transform and layout animation but keeps opacity. Transforms then *snap* instead of animating, so an `initial`/`exit` offset still jumps visibly; when `useReducedMotion()` is true, set those offsets to 0 and let the fade carry the change. Check custom `useScroll` / parallax code by hand.
- **GSAP:** build animations inside `gsap.matchMedia()` with a `(prefers-reduced-motion: no-preference)` condition, and set final states in the reduced branch.
- **three.js:** stop camera motion and auto-rotation, and render a still frame on demand.

Avoid the blanket `* { animation-duration: 0.01ms !important; transition-duration: 0.01ms !important }` reset as your *only* strategy. It kills useful feedback too, and it can leave JS-driven animations stuck mid-way.

---

## 10. Ambient and looping motion

- **Ambient motion is welcome where the job allows it.** On Persuade and Explore heroes, slow, continuous motion of the subject's own things (drifting particles, rising steam or sparks, a slowly turning object) is often what makes a page feel alive, and people notice when it is missing *(judgment)*. Put it in depth, behind or beside the content rather than over text. Leave it out of Operate and Read surfaces. The rules below keep it safe.
- Anything that moves by itself for **more than 5 seconds** needs a visible **pause / stop control**. This is WCAG 2.2.2, Level A. Applies to carousels, marquees, background video, animated gradients and particle fields.
- **The control is visible whenever the motion runs, from the first frame.** A pause button in a toolbar that fades in after scrolling doesn't count while the hero is already moving.
- **Make that control quiet, not loud.** A pause button is a safety control, not a feature, so it should not compete with the headline or the main action *(judgment)*:
  - Place it next to the thing that moves, for example in a corner of the hero scene, not in the page header.
  - Use a small icon button with an accessible name ("Pause animation"), or a short text link.
  - It still needs a visible target of at least 24×24 px (WCAG 2.5.8, AA), a 3:1 contrast against its background (1.4.11, AA), keyboard access and a visible focus ring.
  - Swap the icon and the name when it toggles ("Play animation").
  - Style it as part of the scene's design, not as a pill in the brand's loudest colour.
- **Pause loops when off-screen** (IntersectionObserver, or `animation-play-state: paused` toggled by a class) and when the tab is hidden (`visibilitychange`).
- **Keep ambient motion slow and give it rests.** A sweep that pauses for a third of its cycle, or a gradient drift taking a minute, sits in the background. A fast infinite loop next to body text competes with reading and is the most common sign of a page that animates for its own sake.
- **Never flash** more than three times in any second, and avoid full-screen flashes entirely (WCAG 2.3.1).

---

## 11. Motion level and the motion plan

The surface job sets how much motion a screen can carry. The user's motion level sets where in that range this page sits. Ask for it in the one question of SKILL.md step 1.

| Job | *Calmer* | *More* |
|---|---|---|
| Persuade | Feedback, continuity, and one focal moment (the load or the first reveal). Nothing keeps moving on its own. | A moment per major section, scroll scenes where position means something, slow ambient motion of the subject's own things in the hero, and pointer response on fine pointers. |
| Explore | A focal moment, plus slow scroll scenes. | Rich throughout: scroll-driven scenes, ambient layers, and 3D when the plan justifies it. |
| Operate, Read | Feedback and continuity. | The same. More motion does not help someone finish a task or read. |

- **"More" means more meaning, not more of the same.** Each added motion should show something about the subject: steam rising, a roast curve drawing, a product turning. Ten identical fade-ups are noise at any level. Vary the tiers and leave rests between moments.
- **Both levels keep every floor:**
  - a reduced-motion path (§9);
  - a pause control, visible from load, for anything that runs on its own for more than 5 s (§10);
  - no animated layout properties (§7);
  - native scrolling;
  - content visible without JavaScript.
- **With no answer, read the brief.**
  - "Alive", "cinematic", "immersive", "playful" or "add animations" mean *more*.
  - "Calm", "minimal", "clean", "serious" or "fast" mean *calmer*.
  - If the brief says nothing, use *calmer* for Persuade and *more* for Explore.
  - Name the level and the reason in the report.

Write the plan below before writing keyframes. It takes a minute and prevents most motion problems.

```
Surface job: Persuade | Operate | Read | Explore
Level:       calmer | more (Operate/Read: calmer)
Feedback:    which controls get press/hover/toggle feedback (tier: feedback)
Continuity:  which state or place changes animate (tier: state / overlay)
Focal:       the authored moment(s): one on calmer, one per section on more (Operate/Read: none)
Budget:      runtime (CSS / existing lib / new lib / 3D), weight, target devices
Reduced:     what each animation becomes under reduce
RTL:         which motions mirror (or "n/a")
```

---

## Sources

All accessed 2026-12-15.

- NN/g, "Executing UX Animations: Duration and Motion Characteristics" (2020). https://www.nngroup.com/articles/animation-duration/
- NN/g, "Response Times: The 3 Important Limits". https://www.nngroup.com/articles/response-times-3-important-limits/
- Material 3 motion tokens (Compose Material3 `MotionTokens.kt`, `StandardMotionTokens.kt`, `ExpressiveMotionTokens.kt`). https://github.com/androidx/androidx/tree/androidx-main/compose/material3/material3/src/commonMain/kotlin/androidx/compose/material3/tokens
- Apple Human Interface Guidelines, Motion. https://developer.apple.com/design/human-interface-guidelines/motion
- Apple WWDC23, "Animate with springs". https://developer.apple.com/videos/play/wwdc2023/10158/
- Apple WWDC18, "Designing Fluid Interfaces". https://developer.apple.com/videos/play/wwdc2018/803/
- IBM Carbon Design System, Motion: Choreography. https://carbondesignsystem.com/elements/motion/choreography/
- W3C WAI, Understanding SC 2.2.2 Pause, Stop, Hide. https://www.w3.org/WAI/WCAG22/Understanding/pause-stop-hide.html
- W3C WAI, Understanding SC 2.5.8 Target Size (Minimum). https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html
- W3C WAI, Understanding SC 1.4.11 Non-text Contrast. https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html
- W3C WAI, Understanding SC 2.3.1 Three Flashes or Below Threshold. https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html
- W3C WAI, Understanding SC 2.3.3 Animation from Interactions. https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions.html
- MDN, `prefers-reduced-motion`. https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion
- MDN, `Intl.Segmenter`. https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Intl/Segmenter
- Motion docs: springs and React accessibility. https://motion.dev/docs/spring, https://motion.dev/docs/react-accessibility
