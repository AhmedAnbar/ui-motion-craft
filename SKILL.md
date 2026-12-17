---
name: ui-motion-craft
description: Design and build distinctive, accessible web interfaces with purposeful motion. Covers layout, typography, OKLCH colour, design tokens and every UI state. Covers animation with CSS transitions, @starting-style, scroll-driven animations, View Transitions, Motion (Framer Motion), GSAP, and three.js / React Three Fiber. Use this skill whenever someone asks to design, build, redesign, polish or animate a website, landing page, hero, dashboard, app screen, component or 3D/WebGL section. Also use it for micro-interactions, hover effects, page or route transitions, scroll effects, loaders, reduced motion, right-to-left (Arabic, Hebrew) interfaces, or requests to make a UI "feel premium", "feel alive" or "not look AI-generated", even if the words "design" or "animation" never appear.
---

# UI Motion Craft

This skill helps you make interfaces that look *decided* rather than defaulted, and motion that *explains* rather than decorates. Generated UI fails in three ways:

- **Generic.** Every choice is the first one that came to mind: the same fonts, palettes, card grids and fade-ups as every other generated page.
- **Noisy.** Motion is used as decoration. Everything moves, nothing means anything, and real users pay for it in nausea, lag, broken scrolling and unreadable content.
- **Plain.** The generic is avoided by taking things away. The page is correct and safe but flat: no depth, no detail, nothing concrete, and less finish than the cliché it was avoiding.

The workflow below is built to avoid all three. It is not a checklist to recite. Each step exists because skipping it reliably produces one of those failures.

## The workflow

### 0. Read the context first

Before designing anything, look at what already exists. That is cheaper than redesigning something by accident.

- **Existing design system?** Check for a design system, `DESIGN.md`, a tokens file, Tailwind config, or component library. If there is one, work *inside* it: refine, don't replace.
  - Pinned brand guidelines and the user's brief always outrank this skill's taste rules.
  - Only bring in a new direction when the user asks for a redesign or there is nothing to extend.
- **Which motion tools exist?** Read `package.json` (or the import map / script tags) to see which animation libraries the project already ships, and at which versions. Use what is there. Adding a dependency is a permanent cost, and an API from a different major version than the one installed is a common source of broken code.
- **Platform and audience.** Find the platform (plain HTML, React, Vue, Svelte, native web view) and the audience's language direction. Arabic, Hebrew, Persian and Urdu interfaces are right-to-left (RTL) and change how motion must behave (see `references/motion-system.md` §8).

### 1. Name the surface's job

Classify the screen by what success means for the person using it. This decides how much visual ambition and how much motion the screen can afford. That is better than guessing from the industry, which reproduces sameness.

| Job | The person is here to… | Typical surfaces | Visual ambition | Motion budget |
|---|---|---|---|---|
| **Persuade** | decide and act | landing pages, pricing, launches | Bold, one memorable idea | Feedback + continuity + one focal moment (*calmer*) or a moment per section (*more*) |
| **Operate** | finish a task fast | dashboards, admin, app screens, forms | Precise, quiet, dense where useful | Feedback + state continuity only |
| **Read** | understand | docs, articles, help | Typographic, calm | Almost none beyond feedback |
| **Explore** | be inside the work | portfolios, showcases, games, 3D | Highest; the medium is the message | Can be rich, but still interruptible and reducible |

A single product often has several jobs: a pricing page persuades, while the checkout after it operates. Decide per screen.

**Ask one question, once, before the plan.** Put everything you need from the user into a single message, so they answer it all at once:
- **Motion level**, on Persuade and Explore screens:
  - *calmer*: one focal moment, plus feedback; nothing keeps moving on its own;
  - *more*: a moment per section, scroll scenes and ambient motion. Anything that runs on its own still gets a pause control.

  Recommend one from the brief. Operate and Read screens skip this question: their motion stays feedback and continuity. `references/motion-system.md` §11 says what each level allows.
- **Pictures**, when the page needs them: the points in step 4's "Pictures" bullet.
- Anything else you truly cannot decide.

With no one to ask, take the motion level from the brief's words: "alive", "cinematic", "add animations" or "immersive" mean *more*; "calm", "minimal" or "clean" mean *calmer*. If the brief gives no hint, use *calmer* for Persuade and *more* for Explore. Say in the report which level you chose and why.

### 2. Choose a direction (new visual work only)

Skip this when extending an existing system.

1. **Collect the subject's real vocabulary.** Materials, tools, places, era, rituals and the audience's own words are where distinctive choices come from. A coffee roaster's world (roast curves, burlap, origin stamps, crema) gives you colours, textures and motion metaphors that no template has.
2. **Imagine three directions and drop one.** Sketch three directions in a sentence each. Drop any whose look someone could guess from the category alone ("fintech = navy and a gradient"). Pick one of the remaining two. Vary which one you pick across projects, so repeated builds don't converge.
3. **Check against default clusters.** Compare your pick with the default clusters in `references/direction-and-anti-slop.md` §4. A familiar look is fine when the subject earns it and the execution is rich. If yours arrived by default, make it specific to this subject, and replace anything you take away with something equally rich. Say what you changed.
4. **Write a compact plan before any code:**
   - **Colour:** a dosage strategy, then 4–6 named OKLCH values.
   - **Type:** one or two families, with a role for each, and a scale.
   - **Layout:** the concept in one sentence, plus an ASCII wireframe for anything non-trivial.
   - **Memorable element:** the *one* thing people will remember. Spend your boldest move there. Restraint elsewhere means fewer loud gestures, not less craft: every section still gets full finish.
   - **Imagery:** which pictures the page needs, if any (a place, a product, food, a material, a mood), one shared style line for all of them, and where they will come from (ask the user; see the "Pictures" bullet in step 4).
   - **Motion plan:** see step 5.

When the user wants to choose, show the two surviving directions briefly and let them pick.

### 3. Set up tokens

Start from `assets/tokens.css`. It holds type steps, the space scale, OKLCH colour roles with light and dark values, and the motion tokens, including the `--motion` switch and the `--dir` RTL multiplier the recipes rely on. Adapt the values to the plan. Then use tokens everywhere instead of raw values, so a later change is one edit.

For a DTCG / Style Dictionary pipeline or a Tailwind theme, map the same names there. `references/design-foundations.md` §7 shows how.

### 4. Build the structure first, motion later

Motion is a layer on top of a page that already works. Build so that:

- **Content is visible and usable with no JavaScript and no animation.** A reveal that starts at `opacity: 0` and waits for a script is the most common way generated pages ship blank sections.
- **Every state exists.** Build default, hover, focus-visible, active, disabled, loading, empty, error and success states, plus long-text and zero-data cases. The best design is defined as much by the unhappy states as by the hero.
- **Layout uses logical properties.** Use `margin-inline-start`, `inset-inline-end`, `text-align: start` and `padding-block`, so RTL is a `dir` switch and not a rewrite.
- **The HTML is semantic.** Interactive things are buttons and links, inputs have labels, landmarks are present, and real icons come from one icon family, never emoji.
- **Pictures, when the plan calls for them.** Use real pictures instead of faking a photo with gradients. Read `references/images.md` first.
  - That file covers when pictures help, prompts that match the direction, credits, file weight, and why no picture may pose as the owner's own people, premises or products.
  - **Ask about pictures in step 1's question, before finding or generating any picture.** Run `python3 scripts/gen_image.py detect` first. The picture points are:
    - whether they have their own photos on their computer, and in which folder. Use those first; other sources only fill the gaps;
    - which source fills the gaps, offering only those this machine has, each with its cost: Codex's image tool (inside Codex, your built-in tool counts as available whatever `detect` says), the OpenAI Image API when `OPENAI_API_KEY` is set, free-licence photos, or SVG drawn by you;
    - the owner's location, when the pictures may show places and the brief doesn't say.
  - **Keep to the user's choice.** If that source fails, ask again instead of switching on your own. With no one to ask, use only the free sources (SVG or free-licence photos) and say so in the report.

Read `references/design-foundations.md` for type, colour, spacing, hierarchy, state and form guidance with numbers, and `references/direction-and-anti-slop.md` §7 for interface copy.

When the user gives you material about a real person or company (a profile, CV, brief or notes), every fact on the page about them must trace to a line in it. Section labels and captions are facts too: "Founding engineer" or "Based in Lisbon since 2012" makes a claim. A plausible guess that fills a gap reads as true to visitors, and the owner may not notice it. Use a neutral label or ask instead. See `references/finish-and-review.md` §3.

### 5. Motion pass

1. **Write a motion plan** (3–5 lines, in your head or in the reply):
   - **Feedback:** what confirms an action.
   - **Continuity:** what helps the eye follow a change of state or place.
   - **The focal moment:** at most one per view, and only on Persuade or Explore surfaces.
   - **Level:** calmer or more, from step 1. On *more*, give each major section its own moment, drawn from the subject (steam rising, a curve drawing, a product turning), not a repeated fade-up.
   - **Budget:** devices, bytes, and whether a 3D runtime is justified.

   Anything not in the plan doesn't move.
2. **Use the lightest runtime that can express the motion**, in this order:
   1. CSS transitions and `@starting-style`.
   2. View Transitions for continuity.
   3. CSS scroll-driven animation, when scroll position *means* something.
   4. Web Animations API for sequencing.
   5. The animation library the project already has.
   6. A new library, only when the effect truly needs physics, gesture velocity, complex timelines or 3D.

   `references/platform-and-libraries.md` has the decision table and current support data.
3. **Use the tier tokens.** Feedback is short, state and overlay changes are medium, the focal moment is long. Exits are faster than entrances. Arrivals decelerate. Nothing overshoots unless the plan says why. The details are in `references/motion-system.md`.
4. **Start from the recipe.** Pick the closest pattern in `references/motion-recipes.md` and adapt it. Each recipe already handles reduced motion, feature detection, RTL direction and no-animation visibility. Those four are the parts most often forgotten.
5. **For 3D or WebGL,** read `references/3d-webgl.md` first. 3D is the most expensive thing on the page and needs a reason, a static fallback and a pause-when-hidden rule.

### 6. Finish, then get an independent review

New visual work is not done when it works. It is done when someone who has never seen it would ship it. Read `references/finish-and-review.md` and:

1. **Screenshot the page.** Use `node scripts/screenshot.mjs <url | file | folder> --out <dir>`, with `--click` for key states such as an open drawer or dialog. Look at every image yourself.
2. **Run the finish pass** against the criteria for this surface job (§2 of that file). Fix what you can already see.
3. **Run the review loop.** A different model, in a brand-new session every round, scores the screenshots against the brief:

   ```
   python3 scripts/review_round.py run --backend <claude|codex|command> --model <reviewer> \
     --shots <dir> --brief <brief-file> --job <job> --out review/round-N.json
   ```

   - Apply the two or three best fixes, re-screenshot, and send the page to a new reviewer.
   - Stop when a round passes (overall ≥ 8, nothing under 7), or after 3 review calls.
   - Reviewers never see earlier scores, versions or feedback.
   - Screenshots go to another vendor only with the user's agreement.

Skip step 3 for small fixes to an existing page, or when the user says so.

### 7. Verify against what actually renders

Code that looks right in the editor often renders wrong. Before calling the work done:

1. **Run the static audit:**

   ```
   python3 scripts/audit_motion.py <files or folders>
   ```

   It has 10 rules (listed in `references/review-checklist.md`), for example:
   - `transition: all`;
   - animated layout properties;
   - motion with no reduced-motion handling;
   - wheel/scroll hijacking;
   - infinite loops with no pause path;
   - horizontal motion with no RTL counterpart;
   - per-letter splitting of joined scripts.

   Only reduced-motion and scroll-hijack problems count as errors, so exit code 0 is not a clean bill. Read every warning and info finding. Fix each one, or say why it is acceptable. Scan one project per run.
2. **Render and look**, if you can run a browser (Playwright, a dev server, `scripts/screenshot.mjs`, or a screenshot tool). Check:
   - widths around **375, 768 and 1440 px**;
   - with **reduced motion** emulated;
   - in **RTL**, if the product serves an RTL language;
   - in **dark mode**, if it has one.

   Use the keyboard alone once. For motion, judge several frames, not one screenshot. `references/review-checklist.md` lists the failure shapes to look for.

   `screenshot.mjs` also prints `checks` for the phone width. Act on each part:
   - `overflow.sideways` must be false.
   - `contrast.low` lists text under 4.5:1 (3:1 for large text), measured against the real pixels behind it. Fix every line.
   - `targets.under44` lists controls smaller than a comfortable 44 px touch target. Fix every one marked `belowAA` (under 24 px). Enlarge the others too, with padding or `min-block-size`, unless they are dense controls in a desktop work tool. Contact links, phone numbers and nav items on a phone are the usual misses.
   - `contrast.unmeasured` is text the check could not score: gradient-filled type, or text covered by sticky UI at every scroll stop. `contrast.unmeasuredList` names it. Check it by eye. Disabled controls and text that isn't drawn (closed `<details>`) are skipped.
3. **Fix in bounded rounds.** A round is one pass of fixes followed by fresh renders. Stop after three rounds, even when the last one turned up more small fixes: list those in your report for the user to decide. Each extra round costs the user time and returns less, and a short open list serves them better than a fourth pass they didn't ask for.
4. **Keep working files in the project.** Screenshots, probe scripts and notes you create go in a folder inside the project (for example `review/`), never in `/tmp` or another system temp folder. The bundled scripts manage their own temporary files. There the user can see and delete them, they survive the session, and nothing spills into shared space.

## The quality floor

These are the rules that hold even when the brief pushes elsewhere, because breaking them harms real people rather than taste. Each is explained in the reference files.

- **Readable contrast.** Text at WCAG 2.2 AA contrast: 4.5:1, or 3:1 for large text. UI boundaries and focus indicators at 3:1.
- **Status messages are heard.** Toasts, "Saved" and result counts land in a live region that exists before the change. While a modal dialog is open, everything outside it is hidden from assistive tech, so its announcements go in a live region inside the dialog.
- **Reachable controls.** Focus is always visible and never hidden under sticky UI. Every control works with the keyboard. Targets are at least 24×24 CSS px, aiming for 44 px on touch.
- **Focus survives updates.** When an action removes or replaces the focused control (check in, delete, undo, close), move focus to a sensible neighbour after the update has rendered, not on a timer or animation frame. Test it: repeat the action about 20 times with the CPU slowed 4×, and focus must never fall to `<body>`. Races hide at full speed. Details in `references/accessibility.md`.
- **Reduced motion.** Every non-essential motion has a reduced-motion path. "Reduce" removes movement (parallax, zoom, spin, large slides, smooth scroll) but keeps short fades and colour changes that carry meaning. It is not a global "kill all transitions" rule, which also deletes useful feedback.
- **Pause controls.** Anything that moves on its own for more than 5 seconds has a visible pause control, and loops stop when off-screen. The control is visible whenever the motion runs, including at load, not inside a panel that fades in later. Make the control quiet: a small labelled button beside the thing that moves, not a headline-sized pill. Nothing flashes more than three times a second.
- **Native scroll.** Scroll stays native. Scroll effects read the real scroll position and pin with `position: sticky`. Never block wheel or touch scrolling to drive an animation.
- **Cheap properties.** Animate `transform`/`translate`/`scale`/`rotate` and `opacity`. Use `clip-path` and `filter` with care, on small areas. Animate size and position changes with FLIP or View Transitions, not `width`, `height`, `top` or `left`.
- **Visible content.** Content never depends on an animation finishing to be visible or readable.

## Reference map

Read only what the current task needs.

| File | Read when |
|---|---|
| `references/direction-and-anti-slop.md` | Choosing a look for new work; reviewing whether something looks generated; writing copy |
| `references/design-foundations.md` | Type scale, colour palette, spacing, layout, hierarchy, states, forms, tokens, browser-surface styling |
| `references/motion-system.md` | Any motion work: tiers, durations, easing, springs, choreography, hover rules, reduced motion, RTL mirroring |
| `references/motion-recipes.md` | Implementing a specific effect: entrance, popover/dialog, accordion, tabs, page transition, scroll reveal, sticky story, marquee, text effects, cursor and pointer effects, loaders |
| `references/3d-webgl.md` | Any three.js / React Three Fiber / WebGL / canvas work |
| `references/images.md` | Pages that need photos or illustrations: whether to use them, choosing a source (Codex, OpenAI API, free-licence photos, SVG), prompts, credits, honest placeholders, file weight |
| `references/accessibility.md` | WCAG 2.2 details, preference media queries, focus, targets, forms, screen-reader behaviour of animated content |
| `references/performance.md` | Core Web Vitals, frame budget, layer management, lazy-loading heavy runtimes, measuring |
| `references/platform-and-libraries.md` | Browser support for newer CSS and JS APIs, library choice, versions. Dated: re-check before asserting |
| `references/finish-and-review.md` | Before calling new visual work done: finish criteria by surface job, screenshots, the cross-model review loop |
| `references/review-checklist.md` | Final verification pass and motion failure shapes |

## What to tell the user at the end

Keep it short and concrete:

- the direction you chose and why;
- the motion plan;
- the review rounds:
  - the reviewer model for each round, its score, and the fixes you applied or declined;
  - which providers saw screenshots;
- any placeholders the owner must replace (price, sizes, dates, stand-in photos);
- images: each file and its source (the tool and model, or the photo's credit and source page), or why there are none;
- what you verified and how (audit result, which widths and modes you rendered);
- what you did **not** verify, such as real devices, other browsers, or a native-speaker read of RTL copy.

Being explicit about unverified parts is more useful to them than a confident summary.
