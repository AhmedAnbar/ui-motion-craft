# Motion recipes

Sixteen tested patterns. Each one uses the tokens in `assets/tokens.css` and is built on the rules in `motion-system.md`. Pick the closest recipe, then change the content and the distances rather than the structure. The structure carries the parts that are easy to forget: reduced motion, feature gates, visible content and RTL.

Every snippet here was run in Chromium and checked for:
- zero console errors;
- a correct final state;
- reduced-motion behaviour;
- RTL direction;
- native scrolling, where the recipe involves scroll.

Firefox and Safari were not available. Engine-specific behaviour is listed in "Engine notes" and was taken from research data, not tested.

## Contents

- [Conventions used by every recipe](#conventions-used-by-every-recipe)
- [Engine notes](#engine-notes)
- [React + Motion setup](#react--motion-setup)
1. [Press and hover feedback](#1-press-and-hover-feedback)
2. [Popover or menu: enter and exit](#2-popover-or-menu-enter-and-exit)
3. [Modal dialog with backdrop](#3-modal-dialog-with-backdrop)
4. [Disclosure or accordion to auto height](#4-disclosure-or-accordion-to-auto-height)
5. [Tabs with a sliding indicator](#5-tabs-with-a-sliding-indicator)
6. [List and grid stagger entrance](#6-list-and-grid-stagger-entrance)
7. [Toast and status message](#7-toast-and-status-message)
8. [Same-document View Transition with direction](#8-same-document-view-transition-with-direction)
9. [Cross-document page transition](#9-cross-document-page-transition)
10. [Scroll reveal](#10-scroll-reveal)
11. [Sticky scroll story](#11-sticky-scroll-story)
12. [Hero focal entrance](#12-hero-focal-entrance)
13. [Text rotate and word swap](#13-text-rotate-and-word-swap)
14. [Marquee and ticker](#14-marquee-and-ticker)
15. [Pointer spotlight and tilt](#15-pointer-spotlight-and-tilt)
16. [Loading: skeleton and determinate progress](#16-loading-skeleton-and-determinate-progress)
- [Sources](#sources)

---

## Conventions used by every recipe

- **Tokens.** Durations, easings and stagger steps come from `tokens.css` by name. The sizes in a recipe, such as 6 px of travel, are *(judgment)* defaults; tune them within the distance table in `motion-system.md` §2.
- **Reduced motion follows two rules:**
  - **In-flow entrances** (list stagger, scroll reveal, hero) sit wholly inside `@media (prefers-reduced-motion: no-preference)`. Under `reduce` the content is simply there from the first frame.
  - **Overlays and state changes** (popover, dialog, toast, view transitions) keep a short fade. Their distances are written as `calc(var(--motion) * Npx)`, which collapses to 0. Progress indicators keep running, because they carry information.
- **RTL.** Authored horizontal offsets are multiplied by `--dir` (1 in LTR, −1 in RTL). `transform-origin` flips with `:dir(rtl)`. Measured geometry (`offsetLeft`, `clientX`, layout animations) is already physical: never multiply it by `--dir`, or it flips twice.
- **Feature gates.** Newer APIs sit behind `@supports` or a JS check, and the ungated page is complete without them.
- **Visible by default.** No recipe leaves content at `opacity: 0` waiting for JavaScript. Hidden start states exist only inside a supported, motion-allowed branch.

## Engine notes

Support data and versions live in `platform-and-libraries.md` (re-check before asserting). The behaviour that changes what these recipes look like:

| Feature | Recipes | What differs between engines |
|---|---|---|
| `transition-behavior: allow-discrete` on `display` | 2, 3 | Firefox cannot transition `display`, so popover and dialog **exits are skipped** there; entries still animate *(sourced: BCD)*. Design so a missing exit is fine. |
| `overlay` in a transition | 2, 3 | Chromium only. Without it, an engine may take the element out of the top layer before the fade ends. Not tested outside Chromium. |
| `grid-template-rows: 0fr → 1fr` | 4 | Interpolates smoothly in Chromium (tested). Not tested in Firefox or Safari. |
| `interpolate-size` | 4 | Chromium only. Without it the panel snaps open, which is acceptable (tested). |
| Scroll-driven animations (`view()`, `scroll()`, named timelines) | 10, 11 | Newly Baseline and recent: treat as an enhancement. Without them the content is static and complete (tested by forcing the fallback). |
| View-transition `types` and `:active-view-transition-type()` | 8, 9 | Newer than basic View Transitions. Older engines accept only the callback form and get the default cross-fade. `'types' in ViewTransition.prototype` is true in Chromium; its false branch was only simulated. |
| Cross-document view transitions | 9 | Only just Baseline: an enhancement. In Chromium, the CSS `types` descriptor accepts the space-separated form and drops the comma form (tested); other engines were not tested. The recipe sets types from script, which avoids the question. |
| Anchor positioning (`position-area`) | 2 | Only just Baseline, and older Chromium releases behave differently, so gate it with `@supports`. Logical `position-area` values mirror under `dir="rtl"` (tested in Chromium). |
| Motion's `AnimatePresence` | 6, 7, 8 | Recent Motion versions add `inert` to exiting elements (tested). Check the installed version. |

## React + Motion setup

Use the Motion versions only where Motion adds something CSS lacks: `layout`/`layoutId`, exit animations through `AnimatePresence`, or gestures. Two pieces are shared by every Motion recipe below.

1. **Reduced motion at the root.** `reducedMotion="user"` turns off transform and layout animation under `reduce` and keeps opacity *(sourced: motion.dev)*.

   ```jsx
   <MotionConfig reducedMotion="user">
   ```

2. **Tokens in Motion's units.** Motion takes seconds and cubic-bezier arrays, so mirror the tokens once (`motion-tokens.js`):

   ```js
   // Motion takes seconds and cubic-bezier arrays, so mirror tokens.css once.
   export const ease = {
     standard: [0.2, 0, 0, 1],
     enter: [0.05, 0.7, 0.1, 1],
     exit: [0.3, 0, 0.8, 0.15],
   };
   export const dur = { state: 0.25, stateExit: 0.2, overlay: 0.3, overlayExit: 0.2, stagger: 0.03 };
   // 1 in LTR, -1 in RTL: multiply authored x offsets by this (never measured ones).
   export const inlineDir = () =>
     getComputedStyle(document.documentElement).direction === 'rtl' ? -1 : 1;
   ```

`MotionConfig` turns off the *animation* of `x`, but an `initial` or `exit` offset is still applied: in testing, a leaving step still jumped sideways under `reduce`. So the recipes also read `useReducedMotion()` and set the offset to 0.

---

## 1. Press and hover feedback

**Use when:** any button, link card or control needs to confirm "that worked". **Avoid when:** the control is used many times in a row, such as a stepper; there, use colour only.

**Tier and tokens:** feedback. Press uses `--dur-press`; hover-in uses `--dur-feedback` and hover-out the faster `--dur-feedback-out`; easing is `--ease-standard`.

```html
<button class="btn" type="button">Save changes</button>

<a class="card" href="#pricing">
  <span class="card__body">
    <strong>Pricing</strong>
    <span>Plans for teams of every size.</span>
    <svg class="card__arrow" viewBox="0 0 24 24" width="20" height="20" aria-hidden="true">
      <path d="M5 12h14M13 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>
  </span>
</a>
```

```css
.btn {
  background: var(--accent);
  color: var(--accent-ink);
  transition:
    scale var(--dur-press) var(--ease-standard),
    background-color var(--dur-feedback-out) var(--ease-standard);
}
.btn:active {
  scale: calc(1 - 0.02 * var(--motion));
  background-color: color-mix(in oklch, var(--accent) 80%, var(--text));
}
@media (hover: hover) and (pointer: fine) {
  .btn:hover {
    background-color: color-mix(in oklch, var(--accent) 88%, var(--text));
    transition-duration: var(--dur-press), var(--dur-feedback);
  }
}

/* The link is the hit area and never moves; only its inner layer lifts. */
.card {
  display: block;
  border-radius: var(--radius-lg);
  color: inherit;
  text-decoration: none;
}
@media (hover: hover) and (pointer: fine) {
  .card:hover { --lift: 1; }
}
.card:focus-visible { --lift: 1; }

.card__body {
  display: grid;
  border-radius: inherit;
  translate: 0 calc(var(--lift, 0) * var(--motion) * -2px);
  transition: translate var(--dur-feedback-out) var(--ease-standard);
}
.card__arrow {
  translate: calc(var(--lift, 0) * var(--motion) * var(--dir) * 4px) 0;
  transition: translate var(--dur-feedback-out) var(--ease-standard);
}
.card__arrow:dir(rtl) { scale: -1 1; } /* mirror the glyph, not just the motion */
.card:is(:hover, :focus-visible) :is(.card__body, .card__arrow) {
  transition-duration: var(--dur-feedback); /* hover-in slightly slower than hover-out */
}
```

- **Why the inner layer:** if the hovered element itself moved, its edge would slide out from under the cursor and flicker between states. The test confirms the link's box never moves.
- **Sizes:** press scale 0.98, lift 2 px, arrow nudge 4 px *(judgment)*.
- **Reduced motion:** `--motion: 0` removes the lift, the nudge and the press scale. The press colour change stays, so feedback remains.
- **RTL:** the arrow nudges toward the inline end (−4 px) and the glyph is mirrored.
- **Accessibility:**
  - Keyboard focus sets the same `--lift` as hover.
  - Touch devices get no hover styles, so nothing sticks after a tap (tested with a coarse-pointer emulation).
  - The focus ring comes from `tokens.css`.
- **React:** Motion's `whileHover`/`whileTap` add nothing here. Use the CSS.

---

## 2. Popover or menu: enter and exit

**Use when:** a small non-modal surface opens from a button: account menu, filters, a help bubble. **Avoid when:** the content needs to block the page (use recipe 3) or is a tooltip on hover only.

**Tier and tokens:** state. Enter is `--dur-state` with `--ease-enter`; exit is `--dur-state-exit` with `--ease-exit`.

```html
<button class="menu-button" type="button" popovertarget="account-menu">Account</button>
<div class="menu" id="account-menu" popover>
  <a href="#profile">Profile</a>
  <a href="#billing">Billing</a>
  <a href="#sign-out">Sign out</a>
</div>
```

```css
.menu {
  transition:
    opacity var(--dur-state-exit) var(--ease-exit),
    translate var(--dur-state-exit) var(--ease-exit),
    overlay var(--dur-state-exit) allow-discrete,
    display var(--dur-state-exit) allow-discrete;
}
/* Closed, and the exit end state. Old engines drop this rule, so the menu stays visible. */
.menu:not(:popover-open) {
  opacity: 0;
  translate: 0 calc(var(--motion) * -6px);
}
.menu:popover-open {
  transition-duration: var(--dur-state);
  transition-timing-function: var(--ease-enter);
}
@starting-style {
  .menu:popover-open {
    opacity: 0;
    translate: 0 calc(var(--motion) * -6px);
  }
}

/* Tether to the invoking button where anchor positioning exists; otherwise the UA centres it. */
@supports (position-area: block-end) {
  .menu {
    inset: auto;
    margin: var(--space-1) 0 0;
    position-area: block-end span-inline-end;
    position-try-fallbacks: flip-block;
  }
}
```

- **How it works:**
  - `@starting-style` gives the entry its first frame.
  - `display` and `overlay` with `allow-discrete` keep the menu rendered, and in the top layer, until the exit fade ends.
  - The `:not(:popover-open)` closed state means an engine without the Popover API never hides the menu.
- **Sizes:** 6 px of travel *(judgment)*.
- **Reduced motion:** the travel becomes 0 and the fade stays.
- **RTL:** the motion is vertical, so nothing flips. The *placement* is logical: `span-inline-end` lines the menu's start edge up with the button's start edge, which is the right edge in RTL (tested).
- **Accessibility:**
  - `popovertarget` gives Esc, light dismiss and an `expanded` state on the button without any ARIA from you (tested in Chromium's accessibility tree).
  - This is a disclosure of links, not an ARIA `menu`. Do not add `role="menu"` unless you also build arrow-key handling.
- **Fallbacks:** without anchor positioning, the popover centres in the viewport and is still usable (tested). Engine differences for the exit are in "Engine notes".
- **React:** keep this CSS. The `popover` and `popoverTarget` props work in React's DOM (tested). Motion would only add an exit in engines that cannot transition `display`, and you would have to rebuild dismissal and the top layer yourself.

---

## 3. Modal dialog with backdrop

**Use when:** a decision must be made before continuing: confirm, destructive action, short form. **Avoid when:** the content is long or navigable. Use a page or a drawer route instead.

**Tier and tokens:** overlay. Enter is `--dur-overlay` with `--ease-enter`; exit is `--dur-overlay-exit` with `--ease-exit`.

```html
<button type="button" class="open-dialog" data-dialog="delete-dialog">Delete project…</button>

<dialog class="dialog" id="delete-dialog" aria-labelledby="delete-title">
  <h2 id="delete-title">Delete this project?</h2>
  <p>Its files and history are removed for everyone.</p>
  <form method="dialog">
    <button value="cancel" autofocus>Cancel</button>
    <button value="delete">Delete</button>
  </form>
</dialog>
```

```css
.dialog {
  transition:
    opacity var(--dur-overlay-exit) var(--ease-exit),
    translate var(--dur-overlay-exit) var(--ease-exit),
    overlay var(--dur-overlay-exit) allow-discrete,
    display var(--dur-overlay-exit) allow-discrete;
}
.dialog:not([open]) {
  opacity: 0;
  translate: 0 calc(var(--motion) * 16px);
}
.dialog[open] {
  transition-duration: var(--dur-overlay);
  transition-timing-function: var(--ease-enter);
}
@starting-style {
  .dialog[open] {
    opacity: 0;
    translate: 0 calc(var(--motion) * 16px);
  }
}

.dialog::backdrop {
  background: oklch(0% 0 0 / 0);
  transition:
    background-color var(--dur-overlay-exit) var(--ease-exit),
    overlay var(--dur-overlay-exit) allow-discrete,
    display var(--dur-overlay-exit) allow-discrete;
}
.dialog[open]::backdrop {
  background: oklch(0% 0 0 / 0.45);
  transition-duration: var(--dur-overlay);
}
@starting-style {
  .dialog[open]::backdrop { background: oklch(0% 0 0 / 0); }
}
```

```js
for (const button of document.querySelectorAll('[data-dialog]')) {
  const dialog = document.getElementById(button.dataset.dialog);
  button.addEventListener('click', () => dialog.showModal());
}
```

- **Sizes:** 16 px rise and a 0.45 backdrop alpha *(judgment)*. The dialog leaves the way it came: down and out.
- **Reduced motion:** the rise becomes 0. The dialog and the backdrop still fade.
- **RTL:** the motion is vertical, so nothing flips.
- **Accessibility:** `showModal()` gives all of this, and none of it depends on the animation finishing:
  - a focus trap, inertness behind the dialog, and Esc to close;
  - focus moves to the `autofocus` button on open and returns to the opener on close (both tested).
- **Engine notes:** as recipe 2. Firefox skips the exit.
- **React:** keep this CSS and call `ref.current.showModal()` from an effect or a handler.

---

## 4. Disclosure or accordion to auto height

**Use when:** content is shown and hidden in place: FAQ rows, "show details", filters in a sidebar. **Avoid when:** the panel is large (taller than about half the viewport, *(judgment)*) or holds media. Animating height relayouts every frame, so snap those open or use a View Transition.

**Tier and tokens:** state. Open uses `--dur-state` and close uses `--dur-state-exit`, both with `--ease-standard`.

```html
<div class="disclosure">
  <h3>
    <button class="disclosure__trigger" type="button" aria-expanded="false" aria-controls="faq-shipping">
      <svg class="disclosure__icon" viewBox="0 0 24 24" width="20" height="20" aria-hidden="true">
        <path d="M9 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
      </svg>
      Shipping and returns
    </button>
  </h3>
  <div class="disclosure__panel" id="faq-shipping">
    <div class="disclosure__content">
      <p>Orders ship within two working days. Returns are free for 30 days.</p>
      <p><a href="#returns">Read the returns policy</a></p>
    </div>
  </div>
</div>
```

```css
.disclosure__panel {
  display: grid;
  grid-template-rows: 0fr;
  visibility: hidden; /* collapsed links leave the tab order and the accessibility tree */
}
.disclosure__content {
  overflow: hidden; /* no padding or border here, or the row cannot reach 0 */
}
.disclosure:has([aria-expanded="true"]) .disclosure__panel {
  grid-template-rows: 1fr;
  visibility: visible;
}
.disclosure__icon:dir(rtl) { scale: -1 1; }
.disclosure:has([aria-expanded="true"]) .disclosure__icon {
  rotate: calc(var(--dir) * 90deg);
}

@media (prefers-reduced-motion: no-preference) {
  .disclosure__panel {
    transition:
      grid-template-rows var(--dur-state-exit) var(--ease-standard),
      visibility var(--dur-state-exit);
  }
  .disclosure:has([aria-expanded="true"]) .disclosure__panel {
    transition-duration: var(--dur-state);
  }
  .disclosure__icon {
    transition: rotate var(--dur-state) var(--ease-standard);
  }
}
```

```js
for (const trigger of document.querySelectorAll('.disclosure__trigger')) {
  trigger.addEventListener('click', () => {
    const open = trigger.getAttribute('aria-expanded') === 'true';
    trigger.setAttribute('aria-expanded', String(!open));
  });
}
```

**Enhancement: `interpolate-size`.** In Chromium, `interpolate-size` lets you animate `block-size` straight to `auto`. Other engines snap, which is fine (tested). Use it instead of the grid wrapper, not on top of it:

```css
@supports (interpolate-size: allow-keywords) {
  :root { interpolate-size: allow-keywords; }
}
.disclosure__panel {
  block-size: 0;
  overflow: hidden;
  visibility: hidden;
}
.disclosure:has([aria-expanded="true"]) .disclosure__panel {
  block-size: auto;
  visibility: visible;
}
@media (prefers-reduced-motion: no-preference) {
  .disclosure__panel {
    transition:
      block-size var(--dur-state-exit) var(--ease-standard),
      visibility var(--dur-state-exit);
  }
}
```

- **How it works:**
  - A `0fr` row collapses to nothing, and `1fr` grows to the content's height. In Chromium the row interpolates smoothly between them (checked at 25/50/75%). Other engines were not tested; see "Engine notes".
  - `visibility` sits in the transition list, so the content stays visible while collapsing and becomes hidden only at the end.
- **Reduced motion:** the transitions exist only under `no-preference`, so the panel opens instantly.
- **RTL:** the chevron is mirrored, and it rotates −90° instead of +90° so it still ends pointing down (tested).
- **Accessibility:**
  - One source of truth: `aria-expanded` on a real button drives both the state and the CSS.
  - The collapsed content is skipped by Tab (tested).
  - If the page must work without JavaScript, render `aria-expanded="true"` on the server and collapse it on load, or use `<details>` without animation.
- **Audit note:** `grid-template-rows` and `block-size` are layout properties. This is the one place this skill accepts animating layout. Keep the panel small.

---

## 5. Tabs with a sliding indicator

**Use when:** switching between sibling views of the same object (billing period, chart range, settings sections). **Avoid when:** there are more than about 6 tabs *(judgment)* or they wrap onto two lines. Use a select or a side list.

**Tier and tokens:** state. The indicator moves with `--dur-state` and `--ease-standard`; the new panel fades in with `--dur-state`.

```html
<div class="tabs">
  <div class="tabs__list" role="tablist" aria-label="Billing period">
    <button role="tab" id="tab-month" aria-selected="true" aria-controls="panel-month">Monthly</button>
    <button role="tab" id="tab-year" aria-selected="false" aria-controls="panel-year" tabindex="-1">Yearly</button>
    <button role="tab" id="tab-life" aria-selected="false" aria-controls="panel-life" tabindex="-1">Lifetime licence</button>
    <span class="tabs__indicator" aria-hidden="true"></span>
  </div>
  <div class="tabs__panel" role="tabpanel" id="panel-month" aria-labelledby="tab-month">Billed every month. Cancel any time.</div>
  <div class="tabs__panel" role="tabpanel" id="panel-year" aria-labelledby="tab-year" hidden>Two months free when billed yearly.</div>
  <div class="tabs__panel" role="tabpanel" id="panel-life" aria-labelledby="tab-life" hidden>Pay once, keep every update.</div>
</div>
```

```css
.tabs__list {
  position: relative;
  display: flex;
  gap: var(--space-1);
  border-block-end: 1px solid var(--line);
}

/* Positioned from measured, physical geometry (offsetLeft), so it is already right in RTL. */
.tabs__indicator {
  position: absolute;
  left: 0;
  bottom: -1px;
  inline-size: 1px;
  block-size: 2px;
  background: var(--accent);
  transform-origin: left;
  translate: var(--tab-x, 0) 0;
  scale: var(--tab-w, 0) 1;
}

@media (prefers-reduced-motion: no-preference) {
  .tabs[data-ready] .tabs__indicator {
    transition:
      translate var(--dur-state) var(--ease-standard),
      scale var(--dur-state) var(--ease-standard);
  }
}
.tabs[data-ready] .tabs__panel {
  transition: opacity var(--dur-state) var(--ease-standard);
}
@starting-style {
  .tabs[data-ready] .tabs__panel { opacity: 0; }
}
```

```js
for (const tabs of document.querySelectorAll('.tabs')) {
  const list = tabs.querySelector('[role="tablist"]');
  const tabEls = [...list.querySelectorAll('[role="tab"]')];

  const place = (tab) => {
    list.style.setProperty('--tab-x', `${tab.offsetLeft}px`);
    list.style.setProperty('--tab-w', tab.offsetWidth);
  };
  const select = (tab) => {
    for (const t of tabEls) {
      const on = t === tab;
      t.setAttribute('aria-selected', String(on));
      t.tabIndex = on ? 0 : -1;
      document.getElementById(t.getAttribute('aria-controls')).hidden = !on;
    }
    place(tab);
  };

  list.addEventListener('click', (e) => {
    const tab = e.target.closest('[role="tab"]');
    if (tab) select(tab);
  });
  list.addEventListener('keydown', (e) => {
    const step = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
    if (!step) return;
    const visual = getComputedStyle(list).direction === 'rtl' ? -step : step; // arrows follow what the eye sees
    const next = tabEls.at((tabEls.indexOf(document.activeElement) + visual) % tabEls.length);
    next.focus();
    select(next);
  });
  // Re-measure when fonts load or the layout changes; animate only after the first placement.
  new ResizeObserver(() => place(list.querySelector('[aria-selected="true"]'))).observe(list);
  requestAnimationFrame(() => requestAnimationFrame(() => { tabs.dataset.ready = ''; }));
}
```

- **How it works:**
  - The indicator is a 1 px bar moved with `translate` and stretched with `scale`, so no layout runs per frame. Keep its ends square, because `scale` stretches rounded corners.
  - The `data-ready` flag stops the indicator sliding in from 0 on page load (tested: no animations at load).
- **Reduced motion:** the indicator jumps. The panel cross-fade stays.
- **RTL:** nothing is multiplied by `--dir`, because `offsetLeft` is already physical. In RTL the first tab sits on the right and the indicator follows it (tested). The arrow keys follow the visual order, so ArrowLeft moves to the next tab in RTL *(judgment)*.
- **Accessibility:** this is the tabs pattern with roving `tabindex`, and selection follows focus. Add Home and End keys for long tab lists.

**React + Motion (`layoutId`).** Motion measures both positions and animates between them with transforms, so the indicator needs no offset maths, and it is RTL-correct for free (tested).

```jsx
import { LayoutGroup, motion } from 'motion/react';
import { useId, useState } from 'react';

export function Tabs({ tabs, label }) {
  const [active, setActive] = useState(tabs[0].id);
  const id = useId();
  const tabId = (t) => `${id}-${t}-tab`;
  const panelId = (t) => `${id}-${t}-panel`;

  const onKeyDown = (e) => {
    const step = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
    if (!step) return;
    const visual = getComputedStyle(e.currentTarget).direction === 'rtl' ? -step : step;
    const i = tabs.findIndex((t) => t.id === active);
    const next = tabs.at((i + visual) % tabs.length);
    setActive(next.id);
    document.getElementById(tabId(next.id))?.focus();
  };

  return (
    <LayoutGroup id={id}>
      <div className="tabs__list" role="tablist" aria-label={label} onKeyDown={onKeyDown}>
        {tabs.map((t) => (
          <button
            key={t.id}
            role="tab"
            id={tabId(t.id)}
            aria-selected={t.id === active}
            aria-controls={panelId(t.id)}
            tabIndex={t.id === active ? 0 : -1}
            onClick={() => setActive(t.id)}
          >
            {t.label}
            {t.id === active && (
              <motion.span
                layoutId="tab-indicator"
                className="tab-indicator"
                transition={{ type: 'spring', visualDuration: 0.25, bounce: 0 }}
              />
            )}
          </button>
        ))}
      </div>
      {tabs.map((t) => (
        <div key={t.id} role="tabpanel" id={panelId(t.id)} aria-labelledby={tabId(t.id)} hidden={t.id !== active}>
          {t.content}
        </div>
      ))}
    </LayoutGroup>
  );
}
```

```css
.tabs__list [role="tab"] { position: relative; }
.tab-indicator {
  position: absolute;
  inset-inline: 0;
  inset-block-end: -1px;
  block-size: 2px;
  background: var(--accent);
}
```

- **Spring:** `visualDuration: 0.25` matches `--dur-state`, and `bounce: 0` means no overshoot *(sourced: motion.dev)*.
- **`LayoutGroup id`:** this keeps two tab sets on one page from sharing an indicator.
- **Reduced motion:** under `MotionConfig reducedMotion="user"` the indicator jumps (tested).

---

## 6. List and grid stagger entrance

**Use when:** a set the reader sees as one list arrives together: search results, a dashboard's cards after loading, a menu. **Avoid when:** you are tempted to stagger page sections on scroll (use recipe 10, sparingly), or the list updates often, such as live data.

**Tier and tokens:** state, with `--dur-state`, `--ease-enter` and `--stagger`. The cap is 8 steps, so the whole sequence stays within 500 ms *(sourced: Carbon)*: 7 × 30 ms + 250 ms = 460 ms (tested).

```html
<ul class="results stagger" aria-label="Search results"></ul>
```

```css
@keyframes enter-up {
  from { opacity: 0; translate: 0 8px; }
}
@media (prefers-reduced-motion: no-preference) {
  .stagger > * {
    animation: enter-up var(--dur-state) var(--ease-enter) backwards;
    /* Cap at 8 steps: 7 x 30 ms + 250 ms stays under 500 ms in total. */
    animation-delay: calc(min(var(--i, 0), 7) * var(--stagger));
  }
}
```

```js
const list = document.querySelector('.results');
let n = 0;
// Render a batch; --i restarts at 0 so only the new items stagger.
function renderBatch(count) {
  const items = Array.from({ length: count }, (_, i) => {
    const li = document.createElement('li');
    li.textContent = `Result ${++n}`;
    li.style.setProperty('--i', i);
    return li;
  });
  list.append(...items);
}
```

- **Why a keyframe animation and not a transition:**
  - It runs once per inserted element, so a resize or reflow never replays it (tested).
  - It does not leave a `transition-delay` behind to slow the item's later hover effects.
- **Why `backwards`, not `both`:** a `forwards` fill keeps overriding `translate` after the entrance, so later hover or drag transforms on the item would silently do nothing.
- **Sizes:** 8 px rise *(judgment)*.
- **Reduced motion:** the animation is not declared at all, so the items are visible on the first frame (tested).
- **RTL:** the motion is vertical, so nothing flips.
- **Accessibility:** announce the result count in a live region (recipe 7), not the items.

**React + Motion: entrance, removal and reflow.** Motion adds what CSS cannot do here. A removed item fades out while the rest slide up into the gap.

```jsx
import { AnimatePresence, motion, useReducedMotion } from 'motion/react';
import { dur, ease } from './motion-tokens.js';

const list = { show: { transition: { delayChildren: (i) => Math.min(i, 7) * dur.stagger } } };
const item = { hidden: { opacity: 0, y: 8 }, show: { opacity: 1, y: 0 } };

export function Results({ items, onRemove }) {
  const reduce = useReducedMotion(); // in-flow entrances are skipped entirely under reduce
  return (
    <motion.ul className="results" initial={reduce ? false : 'hidden'} animate="show" variants={list}>
      <AnimatePresence mode="popLayout">
        {items.map((it) => (
          <motion.li
            key={it.id}
            layout
            variants={item}
            transition={{ duration: dur.state, ease: ease.enter }}
            exit={{ opacity: 0, transition: { duration: dur.stateExit, ease: ease.exit } }}
          >
            {it.label}
            <button type="button" onClick={() => onRemove(it.id)}>Remove</button>
          </motion.li>
        ))}
      </AnimatePresence>
    </motion.ul>
  );
}
```

```css
.results { position: relative; display: grid; gap: var(--space-2); padding: 0; list-style: none; } /* popLayout measures from here */
```

- **`delayChildren`:** it takes a function of the child's index, which is how the cap is applied (tested: 30 ms steps, and items 8 to 10 started together). In current Motion, `staggerChildren` is deprecated in favour of `delayChildren`.
- **`mode="popLayout"`:** this takes the leaving item out of flow at once, so the siblings move immediately instead of after the fade.
- **Exiting items are `inert`** (tested), so they cannot be clicked twice.
- **Reduced motion:** there is no entrance, the siblings jump, and the removal is a fade (tested).

---

## 7. Toast and status message

**Use when:** confirming something that happened away from the focus point: "Saved", "Copied", "Message sent". **Avoid when:** the message needs a decision or holds an error the person must fix. Put errors inline, next to the field, and in a summary.

**Tier and tokens:** overlay. Enter is `--dur-overlay` with `--ease-enter`; exit is `--dur-overlay-exit` with `--ease-exit`.

```html
<!-- The live region exists before any message is added, so screen readers announce insertions. -->
<div class="toasts" role="status"></div>
```

```css
.toasts {
  position: fixed;
  inset-block-end: var(--space-5);
  inset-inline-end: var(--space-5);
  z-index: 10;
  display: grid;
  justify-items: end;
  gap: var(--space-2);
}
.toast {
  transition:
    opacity var(--dur-overlay) var(--ease-enter),
    translate var(--dur-overlay) var(--ease-enter);
}
/* Enters from, and leaves toward, the inline-end edge it is pinned to. */
@starting-style {
  .toast {
    opacity: 0;
    translate: calc(var(--dir) * var(--motion) * 24px) 0;
  }
}
.toast.is-leaving {
  opacity: 0;
  translate: calc(var(--dir) * var(--motion) * 24px) 0;
  transition-duration: var(--dur-overlay-exit);
  transition-timing-function: var(--ease-exit);
}
```

```js
const region = document.querySelector('.toasts');

function toast(message, { timeout = 6000 } = {}) {
  const el = document.createElement('div');
  el.className = 'toast';
  const text = document.createElement('span');
  text.textContent = message;
  const close = document.createElement('button');
  close.type = 'button';
  close.setAttribute('aria-label', 'Dismiss');
  close.innerHTML = '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>';
  el.append(text, close);

  let timer;
  const start = () => { timer = setTimeout(dismiss, timeout); };
  const stop = () => clearTimeout(timer);
  function dismiss() {
    stop();
    if (el.classList.contains('is-leaving')) return;
    el.classList.add('is-leaving');
    // Remove once every exit transition settles; resolves at once when nothing animates.
    Promise.allSettled(el.getAnimations().map((a) => a.finished)).then(() => el.remove());
  }
  close.addEventListener('click', dismiss);
  el.addEventListener('pointerenter', stop); // pause while the person is reading or acting
  el.addEventListener('pointerleave', start);
  el.addEventListener('focusin', stop);
  el.addEventListener('focusout', start);

  region.append(el);
  start();
  return dismiss;
}
```

- **How removal works:** it waits for the real exit transitions through `getAnimations()`, with no `transitionend` bookkeeping. With transitions disabled, the list is empty and the toast is removed at once (tested).
- **Security:** the message goes in through `textContent`, never `innerHTML`.
- **Sizes:** 24 px of travel and a 6 s timeout *(judgment)*.
- **Reduced motion:** the travel becomes 0 and the toast fades in and out.
- **RTL:** the region is pinned to the inline end, so it sits on the left in RTL. It enters from and leaves toward that edge (−24 px in RTL; tested).
- **Accessibility:**
  - `role="status"` announces insertions politely without moving focus *(sourced: WCAG 2.2 SC 4.1.3)*.
  - The timer pauses on hover and focus (tested).
  - Never auto-dismiss a toast that holds an action or an error.

**React + Motion: stacking toasts.** `layout` makes the remaining toasts close the gap when one leaves.

```jsx
import { AnimatePresence, motion, useReducedMotion } from 'motion/react';
import { dur, ease, inlineDir } from './motion-tokens.js';

// Drive these with Motion only: drop recipe 7's CSS transition and @starting-style rules.
export function Toasts({ toasts, onDismiss }) {
  const dx = useReducedMotion() ? 0 : 24 * inlineDir(); // from the inline-end edge
  return (
    <div className="toasts" role="status">
      <AnimatePresence initial={false}>
        {toasts.map((t) => (
          <motion.div
            key={t.id}
            layout
            className="toast"
            initial={{ opacity: 0, x: dx }}
            animate={{ opacity: 1, x: 0, transition: { duration: dur.overlay, ease: ease.enter } }}
            exit={{ opacity: 0, x: dx, transition: { duration: dur.overlayExit, ease: ease.exit } }}
          >
            <span>{t.message}</span>
            <button type="button" aria-label="Dismiss" onClick={() => onDismiss(t.id)}>
              <svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true">
                <path d="M6 6l12 12M18 6 6 18" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
              </svg>
            </button>
          </motion.div>
        ))}
      </AnimatePresence>
    </div>
  );
}
```

Keep the timer logic from the plain version: it is not motion.

---

## 8. Same-document View Transition with direction

**Use when:** content inside one page is replaced, and the change has a direction: a step-by-step flow, a gallery, a pager, a filtered view. **Avoid when:** the change is tiny (use a transition on the element) or happens many times a second.

**Tier and tokens:** overlay. The new state uses `--dur-overlay` with `--ease-enter`; the old state uses `--dur-overlay-exit` with `--ease-exit`.

```css
.step { view-transition-name: step; }
::view-transition-group(step) { animation-duration: var(--dur-overlay); }

/* Direction comes from the transition type; --dir turns "forward" into the inline end. */
html:active-view-transition-type(forward) { --vt-step: 1; }
html:active-view-transition-type(backward) { --vt-step: -1; }
@media (prefers-reduced-motion: no-preference) {
  html:active-view-transition-type(forward, backward)::view-transition-old(step) {
    animation: vt-slide-out var(--dur-overlay-exit) var(--ease-exit) both;
  }
  html:active-view-transition-type(forward, backward)::view-transition-new(step) {
    animation: vt-slide-in var(--dur-overlay) var(--ease-enter) both;
  }
}
@keyframes vt-slide-out {
  to { opacity: 0; translate: calc(var(--dir) * var(--vt-step) * -24px) 0; }
}
@keyframes vt-slide-in {
  from { opacity: 0; translate: calc(var(--dir) * var(--vt-step) * 24px) 0; }
}
```

```js
// Run a DOM update as a view transition when supported; otherwise just run it.
function transition(update, type) {
  if (!document.startViewTransition) return update();
  if ('types' in ViewTransition.prototype) {
    return document.startViewTransition({ update, types: [type] });
  }
  return document.startViewTransition(update); // engines without types: default cross-fade
}
```

Call it as `transition(() => renderStep(i + 1), 'forward')`, or with `'backward'`.

- **How it works:**
  - The type picks the sign (`--vt-step`), and `--dir` turns "forward" into the inline end.
  - Custom properties inherit into the `::view-transition-*` pseudo-elements, so one pair of keyframes covers four cases (tested).
- **Names:** every `view-transition-name` must be unique on the page at capture time. A duplicate cancels the transition *(sourced: MDN)*.
- **Sizes:** 24 px of travel, the top of the panel range in `motion-system.md` §2 *(judgment)*.
- **Reduced motion:** the slide rules are not declared, so the browser's default cross-fade runs. A direction-free fade is fine under `reduce` *(sourced: Chrome same-document guide)*.
- **RTL:** forward enters from the left (−24 px) and backward from the right (tested).
- **Fallbacks:**
  - With no View Transitions, the update runs synchronously with no errors.
  - With no `types` support, the callback form runs a plain cross-fade.
  - Both paths were tested by deleting the APIs in Chromium.
- **Accessibility:**
  - Move focus to the new content's heading if the old focused element was removed.
  - The pseudo-elements sit above the page during the transition, so keep it short.

**React + Motion: directional swap.** In React, a view transition needs the state update flushed inside the callback. `AnimatePresence` with `custom` direction is the simpler route.

```jsx
import { AnimatePresence, motion, useReducedMotion } from 'motion/react';
import { useState } from 'react';
import { dur, ease, inlineDir } from './motion-tokens.js';

const slide = {
  enter: (d) => ({ opacity: 0, x: 24 * d }),
  center: { opacity: 1, x: 0, transition: { duration: dur.overlay, ease: ease.enter } },
  exit: (d) => ({ opacity: 0, x: -24 * d, transition: { duration: dur.overlayExit, ease: ease.exit } }),
};

export function Stepper({ steps }) {
  const [[index, step], setState] = useState([0, 0]); // step: 1 forward, -1 backward
  const go = (s) => setState(([i]) => [Math.min(steps.length - 1, Math.max(0, i + s)), s]);
  const reduce = useReducedMotion();
  const d = reduce ? 0 : step * inlineDir(); // forward = toward the inline end; 0 = cross-fade

  return (
    <div className="stepper">
      <div style={{ position: 'relative' }}>
        <AnimatePresence mode="popLayout" initial={false} custom={d}>
          <motion.div key={index} className="step" custom={d} variants={slide} initial="enter" animate="center" exit="exit">
            {steps[index]}
          </motion.div>
        </AnimatePresence>
      </div>
      <button type="button" onClick={() => go(-1)}>Previous</button>
      <button type="button" onClick={() => go(1)}>Next</button>
    </div>
  );
}
```

- **`custom` on both elements:** passing `custom` to `AnimatePresence` as well lets the *leaving* element use the latest direction.
- **Reduced motion:** with `d = 0`, neither step moves and the swap is a cross-fade (tested).

---

## 9. Cross-document page transition

**Use when:** a multi-page site (server-rendered, static, CMS) moves between pages in a sequence, such as setup steps or articles in a series. **Avoid when:** navigation goes to another origin (it cannot animate), or the pages share no layout to anchor the eye.

**Tier and tokens:** overlay, with the same keyframes as recipe 8.

Put this on **both** pages:

```css
@view-transition { navigation: auto; }
main { view-transition-name: page; }
::view-transition-group(page) { animation-duration: var(--dur-overlay); }
```

Add recipe 8's type rules and keyframes, with `page` in place of `step`. Then put this classic script (not a module) in `<head>`, and give each page `data-order` on `<html>`:

```html
<html lang="en" data-order="2">
```

```js
// Classic script in <head>, so the listeners exist before the first render.
// Each page declares its place in the flow with data-order on <html>.
{
  const order = Number(document.documentElement.dataset.order);
  addEventListener('pageswap', () => sessionStorage.setItem('vt-from', order));
  addEventListener('pagereveal', (e) => {
    const from = Number(sessionStorage.getItem('vt-from'));
    if (!e.viewTransition || !from || from === order) return;
    e.viewTransition.types.add(order > from ? 'forward' : 'backward');
  });
}
```

- **How it works:**
  - The old page records its position as it leaves.
  - The new page compares positions and adds a type, so the same CSS gives forward and backward slides.
  - This works for link clicks and for the browser's Back button (both tested).
  - Setting types from script avoids the CSS `types` descriptor, whose separator varies between sources.
- **Why the header gets no name:** the header is captured as part of the root and only cross-fades, so a shared header stays put while `main` slides.
- **Reduced motion:** the slide rules are not declared, so a cross-fade runs.
- **RTL:** forward enters from the left in RTL (tested).
- **Requirements:** same-origin, and a user-initiated navigation. Without support, navigation is simply instant.
- **Accessibility:** the new page loads normally, so focus and announcements behave like any page load. Keep it under `--dur-overlay`, because rendering waits for the transition to start.

---

## 10. Scroll reveal

**Use when:** a long page has a few distinct blocks worth a small arrival: a feature row, a quote, a figure. **Avoid when:** you are tempted to reveal every section, which makes scrolling feel slow, or on Operate and Read surfaces.

**Tier and tokens:**
- The CSS version is scroll-linked and uses `linear`, because scroll position is the clock.
- The fallback uses `--dur-overlay` with `--ease-enter`.

```css
@keyframes reveal {
  from { opacity: 0; translate: 0 24px; }
}
@media (prefers-reduced-motion: no-preference) {
  @supports (animation-timeline: view()) {
    .reveal {
      animation: reveal linear both;
      animation-timeline: view(); /* after the shorthand, which resets it */
      animation-range: entry 0% cover 30%;
    }
  }
}

/* Fallback, only switched on by the script below. */
.reveal-io .reveal {
  transition:
    opacity var(--dur-overlay) var(--ease-enter),
    translate var(--dur-overlay) var(--ease-enter);
}
.reveal-io .reveal:not(.is-revealed) {
  opacity: 0;
  translate: 0 24px;
}
```

```js
const motionOK = matchMedia('(prefers-reduced-motion: no-preference)').matches;
if (motionOK && !CSS.supports('animation-timeline: view()') && 'IntersectionObserver' in window) {
  document.documentElement.classList.add('reveal-io');
  const io = new IntersectionObserver((entries) => {
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      entry.target.classList.add('is-revealed');
      io.unobserve(entry.target); // reveal once
    }
  }, { rootMargin: '0px 0px -10% 0px' });
  for (const el of document.querySelectorAll('.reveal')) io.observe(el);
}
```

- **Why scroll-driven first:**
  - Progress is computed from position, so content you jump straight to, as an anchor link or find-in-page does, is fully visible at once (tested by jumping the scroll position).
  - It runs off the main thread where supported, and needs no JavaScript.
  - A scroll-linked reveal plays backward if the reader scrolls back up past it. When an element must arrive once only, use the IntersectionObserver path everywhere.
- **Why `animation-timeline` comes second:** the `animation` shorthand resets it *(sourced: MDN)*.
- **The fallback** hides content only after the script has run, and it reveals each block once (tested by forcing it on in Chromium).
- **Sizes:** 24 px rise, the `entry 0% cover 30%` range and the −10% root margin *(judgment)*.
- **Reduced motion:** both paths are off, so every block is visible at load (tested).
- **RTL:** the motion is vertical, so nothing flips.
- **Native scroll:** nothing here listens to the wheel. Wheel scrolling moved `scrollY` in every mode (tested).
- **Content:** keep reveal blocks shorter than the viewport. With a tall block, reveal its heading instead.

---

## 11. Sticky scroll story

**Use when:** a Persuade or Explore page explains a process in steps while one visual stays in view and changes with progress. **Avoid when:** the content is reference material, the steps make sense alone, or there is no visual that changes.

**Tier and tokens:** the focal moment, scroll-linked, `linear`. This is the page's one authored moment; do not pair it with a hero entrance.

```html
<section class="story" aria-label="Roasting, step by step">
  <div class="story__stage">
    <div class="story__progress" aria-hidden="true"></div>
    <div class="story__visual" aria-hidden="true"><span></span><span></span><span></span></div>
  </div>
  <div class="story__steps">
    <article class="story__step"><div><h2>Drying</h2><p>Moisture leaves the green beans.</p></div></article>
    <article class="story__step"><div><h2>Browning</h2><p>Sugars and amino acids react.</p></div></article>
    <article class="story__step"><div><h2>Development</h2><p>The roaster decides when to stop.</p></div></article>
  </div>
</section>
```

```css
.story { view-timeline: --story block; }
.story__stage {
  position: sticky; /* native pinning: no scroll hijack, no JS */
  top: 0;
  block-size: 100svh;
  display: grid;
  place-items: center;
  overflow: clip;
}
.story__progress {
  position: absolute;
  inset-block-start: 0;
  inset-inline: 0;
  block-size: 4px;
  background: var(--accent);
  transform-origin: left;
}
.story__progress:dir(rtl) { transform-origin: right; }
.story__steps { position: relative; margin-block-start: -100svh; } /* steps scroll over the pinned stage */
.story__step {
  min-block-size: 100svh;
  display: grid;
  align-content: end;
  padding: var(--space-6);
}

@keyframes story-progress { from { scale: 0 1; } }
@keyframes story-pan {
  from { translate: calc(var(--dir) * -15%) 0; }
  to { translate: calc(var(--dir) * 15%) 0; }
}
@supports (animation-timeline: view()) {
  .story__progress { /* progress is information, so it stays under reduced motion */
    animation: story-progress linear both;
    animation-timeline: --story;
    animation-range: contain 0% contain 100%;
  }
  @media (prefers-reduced-motion: no-preference) {
    .story__visual {
      animation: story-pan linear both;
      animation-timeline: --story;
      animation-range: contain 0% contain 100%;
    }
  }
}
```

- **How it works:**
  - `position: sticky` pins the stage while the steps scroll over it, all in native scroll.
  - `contain 0% → 100%` maps exactly to the time the section fills the viewport, which is exactly when the stage is pinned (tested at 0, 50% and 100%).
  - An ancestor with `overflow: hidden` breaks `sticky`; use `clip` or nothing.
- **Sizes:** a ±15% pan *(judgment)*.
- **Reduced motion:** the visual stays still and the progress bar keeps tracking (tested).
- **RTL:** the pan runs right to left, and the bar grows from the right (tested).
- **Fallback:** without scroll timelines, the stage is still pinned and the steps are readable. The visual is static and the bar shows full (tested).
- **Accessibility:**
  - The steps are ordinary headings and paragraphs in reading order.
  - The stage is `aria-hidden` because it only illustrates them.
  - If the visual carries information, add it as text to each step.

**GSAP variant (ScrollTrigger).** Use it when the project already ships GSAP or the story needs a multi-part timeline. Keep the same HTML and the sticky CSS, and drop the `@keyframes` and `@supports` block. Do not use `pin: true`: `sticky` already pins without the extra spacer and scroll-jump risk.

```js
import { gsap } from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
gsap.registerPlugin(ScrollTrigger);

const dir = getComputedStyle(document.documentElement).direction === 'rtl' ? -1 : 1;
const story = { trigger: '.story', start: 'top top', end: 'bottom bottom', scrub: true };

// Progress is information: it runs in every mode. CSS sets transform-origin per direction.
gsap.fromTo('.story__progress', { scaleX: 0 }, { scaleX: 1, ease: 'none', scrollTrigger: story });

const mm = gsap.matchMedia();
mm.add('(prefers-reduced-motion: no-preference)', () => {
  gsap.fromTo('.story__visual',
    { xPercent: -15 * dir },
    { xPercent: 15 * dir, ease: 'none', scrollTrigger: story });
});
```

- **`scrub: true`** ties the animation straight to the scroll position. A numeric scrub adds lag on top of native scroll.
- **`gsap.matchMedia()`** reverts the pan if the reduced-motion setting changes while the page is open.
- **Results:** identical to the CSS version in every mode (tested).

---

## 12. Hero focal entrance

**Use when:** a Persuade page's headline is the one authored moment. **Avoid when:** on Operate or Read surfaces; on a page that already has a scroll story; or when the headline is long (over about 10 words, *(judgment)*).

**Tier and tokens:** focal, with `--dur-focal`, `--ease-focal` and `--stagger-focal`.

The rule: the headline is **readable within about 1 second**, and the whole moment ends by about 1.5 s *(judgment, see `motion-system.md` §5)*. Tested: at 1000 ms every word was at least 90% opaque and within 10% of its final place, and the sequence ended at 1080 ms.

```html
<h1 class="hero__title" data-split>Roasted to order, <span dir="ltr">shipped Monday</span></h1>
```

```css
/* The mask: each word clips its own rising copy. Generous insets keep accents and descenders. */
.word { display: inline-block; clip-path: inset(-0.3em -0.15em); }
.word > span { display: inline-block; }

@keyframes word-rise {
  from { opacity: 0; translate: 0 100%; }
}
@media (prefers-reduced-motion: no-preference) {
  .word > span {
    animation: word-rise var(--dur-focal) var(--ease-focal) backwards;
    animation-delay: calc(var(--i) * var(--stagger-focal));
  }
}
```

```js
// Split into words with Intl.Segmenter, never into letters: letter splits break joined scripts such as Arabic.
// Child elements stay whole, so wrap an embedded opposite-direction phrase in <span dir="…">.
function splitWords(el, maxSteps = 8) {
  const segmenter = new Intl.Segmenter(el.closest('[lang]')?.lang, { granularity: 'word' });
  const visual = document.createElement('span');
  visual.setAttribute('aria-hidden', 'true');
  let i = 0;
  let word = null; // the open word: punctuation joins it, so it never wraps away
  let hasWord = false;
  const addWord = (content) => {
    const outer = document.createElement('span');
    outer.className = 'word';
    outer.style.setProperty('--i', Math.min(i++, maxSteps));
    word = document.createElement('span');
    word.append(content);
    outer.append(word);
    visual.append(outer);
  };
  for (const node of el.childNodes) {
    if (node.nodeType !== Node.TEXT_NODE) { addWord(node.cloneNode(true)); hasWord = true; continue; }
    for (const { segment, isWordLike } of segmenter.segment(node.textContent)) {
      if (/^\s+$/.test(segment)) { visual.append(segment); word = null; } // spaces stay text, so lines wrap as before
      else if (!word || (isWordLike && hasWord)) { addWord(segment); hasWord = isWordLike; }
      else { word.append(segment); hasWord ||= isWordLike; }
    }
  }
  const label = document.createElement('span');
  label.className = 'sr-only';
  label.textContent = el.textContent;
  el.replaceChildren(label, visual);
}

if (matchMedia('(prefers-reduced-motion: no-preference)').matches) {
  document.querySelectorAll('[data-split]').forEach((el) => splitWords(el));
}
```

The `.sr-only` utility is defined in recipe 13.

- **Why words and not letters:**
  - Arabic letters join their neighbours. Per-word splitting left the Arabic text's width unchanged, which shows the joins held. A per-letter split changed it by 20%, which means broken joins (both tested).
  - `Intl.Segmenter` finds words in scripts written without spaces too. Chinese and Thai headings split into word units, wrapped at the same height as the plain text, and kept punctuation with its word (tested). Splitting on spaces alone would turn a whole Chinese or Thai sentence into one unbreakable box.
- **Mixed direction:** each word becomes an `inline-block`, and the bidi algorithm treats each inline-block as a neutral object. So an embedded English phrase inside Arabic, split word by word, comes out reversed ("Motion UI"; tested). Wrap such phrases in `<span dir="ltr">`, which is correct markup anyway. The splitter keeps child elements whole.
- **The mask:** `clip-path` with negative insets leaves room for Arabic marks and descenders. The finished text was pixel-identical to unclipped text, while a tight `inset(0)` cut it (tested). The insets are *(judgment)*.
- **Reduced motion:** the script does not split and the CSS does not animate. The heading is plain text (tested).
- **RTL:** the rise is vertical, so nothing mirrors. Word order follows the text.
- **Accessibility:**
  - Screen readers get one `.sr-only` copy of the sentence.
  - The animated words are `aria-hidden`.
  - Nothing waits on the animation, and the CTA below works at once.

**GSAP variant (SplitText, by line).** Use it when the project ships GSAP, or when you want lines rather than words. Line splitting is also safe for mixed-direction text, because each line keeps normal bidi ordering.

```js
import { gsap } from 'gsap';
import { SplitText } from 'gsap/SplitText';
gsap.registerPlugin(SplitText);

// Lines, not letters: safe for joined scripts and for mixed-direction text.
gsap.matchMedia().add('(prefers-reduced-motion: no-preference)', () => {
  SplitText.create('.hero__title', {
    type: 'lines',
    mask: 'lines',   // each line clips its own rising copy
    autoSplit: true, // re-split after font loads and resizes
    onSplit: (self) => gsap.from(self.lines, {
      yPercent: 100,
      opacity: 0,
      duration: 0.9,  // --dur-focal
      stagger: 0.06,  // --stagger-focal
      ease: 'expo.out', // close to --ease-focal
    }),
  });
});
```

- **Accessibility:** by default SplitText sets `aria-label` on the heading and `aria-hidden` on the pieces (seen in the installed package and in the test).
- **Arabic:** the summed line widths equalled the unsplit width minus the spaces at the line breaks, so the letters stayed joined (tested).
- **Reduced motion:** nothing is split at all (tested).

---

## 13. Text rotate and word swap

**Use when:** one slot in a sentence cycles through a few audiences or use cases ("We roast for cafés / offices / home brewers"). **Avoid when:** the rotating words are the only place important information appears, or the sentence is the page's main heading.

**Tier and tokens:** state. Enter is `--dur-state` with `--ease-enter`; exit is `--dur-state-exit` with `--ease-exit`. The rotation interval is 2.5 s *(judgment)*.

```html
<p class="rotator-line">
  <span class="sr-only">We roast for cafés, offices and home brewers.</span>
  <span aria-hidden="true">We roast for
    <span class="rotator">
      <span class="rotator__word is-active">cafés</span>
      <span class="rotator__word">offices</span>
      <span class="rotator__word">home brewers</span>
    </span>
  </span>
</p>
<button type="button" class="rotator-toggle" aria-pressed="false">Pause animation</button>
```

```css
.sr-only {
  position: absolute;
  inline-size: 1px;
  block-size: 1px;
  overflow: hidden;
  clip-path: inset(50%);
  white-space: nowrap;
}

/* All words share one grid cell, so the slot is as wide as the longest word: no layout shift. */
.rotator { display: inline-grid; color: var(--accent); }
.rotator__word {
  grid-area: 1 / 1;
  opacity: 0;
  translate: 0 calc(var(--motion) * 0.4em);
  transition:
    opacity var(--dur-state-exit) var(--ease-exit),
    translate var(--dur-state-exit) var(--ease-exit);
}
.rotator__word.is-leaving { translate: 0 calc(var(--motion) * -0.4em); }
.rotator__word.is-active {
  opacity: 1;
  translate: 0 0;
  transition-duration: var(--dur-state);
  transition-timing-function: var(--ease-enter);
}
.rotator-toggle[aria-pressed="true"] { background: var(--surface-2); }
```

```js
const rotator = document.querySelector('.rotator');
const toggle = document.querySelector('.rotator-toggle');
const words = [...rotator.children];
const reduce = matchMedia('(prefers-reduced-motion: reduce)');
let index = 0;
let timer = 0;
let paused = false;
let onScreen = true;

function advance() {
  words[index].classList.replace('is-active', 'is-leaving');
  index = (index + 1) % words.length;
  words[index].classList.add('is-active');
}
// Once a word has left, park it below again (invisibly), so it always re-enters from below.
rotator.addEventListener('transitionend', (e) => {
  if (e.propertyName === 'opacity' && !e.target.classList.contains('is-active')) {
    e.target.classList.remove('is-leaving');
  }
});
function sync() {
  const run = !paused && onScreen && !document.hidden && !reduce.matches;
  if (run && !timer) timer = setInterval(advance, 2500);
  if (!run && timer) { clearInterval(timer); timer = 0; }
}

toggle.addEventListener('click', () => {
  paused = !paused;
  toggle.setAttribute('aria-pressed', String(paused));
  sync();
});
new IntersectionObserver(([entry]) => { onScreen = entry.isIntersecting; sync(); }).observe(rotator);
document.addEventListener('visibilitychange', sync);
reduce.addEventListener('change', sync);
sync();
```

- **How it works:**
  - All the words are in the DOM, stacked in one grid cell, so the swap never shifts the rest of the line (tested: the slot width was constant).
  - Without JavaScript, the first word shows.
  - `.is-active` is declared after `.is-leaving`, so a word that briefly has both still shows in place.
  - The `transitionend` reset makes every swap over a full cycle enter from below (tested).
- **Self-moving content:**
  - It moves on its own for more than 5 s, so it needs a visible pause control *(sourced: WCAG 2.2 SC 2.2.2)*. The button stops it, with `aria-pressed` (tested).
  - It also stops off-screen, in hidden tabs, and when reduced motion is switched on (off-screen and resume tested).
- **Reduced motion:** no rotation. The first word stays static (tested).
- **RTL:** the motion is vertical, so nothing flips. Arabic words swap whole, so joining is unaffected.
- **Accessibility:** a screen reader reads one complete sentence that lists every option. The rotating copy is `aria-hidden`.
- **Typewriter or scramble variants:** step through text by grapheme, never by string index:

  ```js
  [...new Intl.Segmenter(lang, { granularity: 'grapheme' }).segment(text)]
  ```

  A word with Arabic vowel marks counted 8 code units but 4 graphemes, and a family emoji counted 8 code units but 1 grapheme (tested). Stepping by index would split them.

---

## 14. Marquee and ticker

**Use when:** a decorative strip of logos, names or tags shows breadth, and nothing in it must be read in time. **Avoid when:** it holds information or links the person needs. Use a static wrapped list.

**Tier and tokens:** none of the tiers apply; this is ambient motion (`motion-system.md` §10), `linear`. The speed is about 40 px/s whatever the content length *(judgment)*.

```html
<section class="marquee" aria-label="Cafés that pour our coffee">
  <button type="button" class="marquee__toggle" aria-pressed="false">Pause</button>
  <div class="marquee__viewport">
    <ul class="marquee__track">
      <li>Harbour Lane</li><li>Kiln &amp; Co.</li><li>North Field</li><li>Saltwater</li><li>The Long Table</li><li>Copper Pot</li>
    </ul>
    <ul class="marquee__track" aria-hidden="true">
      <li>Harbour Lane</li><li>Kiln &amp; Co.</li><li>North Field</li><li>Saltwater</li><li>The Long Table</li><li>Copper Pot</li>
    </ul>
  </div>
</section>
```

```css
.marquee__viewport { display: flex; overflow: clip; }
.marquee__track {
  display: flex;
  flex-wrap: wrap; /* static state: everything readable, nothing clipped */
  gap: var(--space-6);
  margin: 0;
  padding: 0;
  list-style: none;
}
.marquee__track[aria-hidden="true"] { display: none; } /* the copy only exists to close the loop */

@keyframes marquee {
  to { translate: calc(var(--dir) * -100%) 0; } /* toward the inline start */
}
@media (prefers-reduced-motion: no-preference) {
  /* data-ready is set by the script once the pause control works. */
  .marquee[data-ready] .marquee__track {
    flex-shrink: 0;
    flex-wrap: nowrap;
    min-inline-size: 100%;
    padding-inline-end: var(--space-6); /* same as the gap, so the loop is seamless */
    animation: marquee var(--marquee-duration, 40s) linear infinite;
  }
  .marquee[data-ready] .marquee__track[aria-hidden="true"] { display: flex; }
  /* Hover and focus pause from the strip only, so the focused Pause button cannot hold it paused. */
  .marquee:is([data-paused], [data-offscreen]) .marquee__track,
  .marquee__viewport:is(:hover, :focus-within) .marquee__track {
    animation-play-state: paused;
  }
}
```

```js
for (const marquee of document.querySelectorAll('.marquee')) {
  const toggle = marquee.querySelector('.marquee__toggle');
  toggle.addEventListener('click', () => {
    const paused = toggle.getAttribute('aria-pressed') !== 'true';
    toggle.setAttribute('aria-pressed', String(paused));
    marquee.toggleAttribute('data-paused', paused);
  });
  // Stop when off-screen; CSS animations already stop in background tabs.
  new IntersectionObserver(([entry]) => {
    marquee.toggleAttribute('data-offscreen', !entry.isIntersecting);
  }).observe(marquee);
  // Keep the speed constant (about 40 px/s) whatever the content length.
  const track = marquee.querySelector('.marquee__track');
  new ResizeObserver(() => {
    marquee.style.setProperty('--marquee-duration', `${track.offsetWidth / 40}s`);
  }).observe(track);
  marquee.dataset.ready = '';
}
```

- **How it works:**
  - Two identical tracks move by one track width. When the first has gone, the copy sits exactly where it started, so the loop is seamless (tested in both directions).
  - The animation exists only once the script has wired the pause button. Without JavaScript the list is static (tested).
- **Self-moving content:**
  - A visible Pause button *(sourced: WCAG 2.2 SC 2.2.2)*.
  - An off-screen pause (tested).
  - Hovering the strip pauses it too, as a convenience (tested). Hover alone is not a pause control: it does nothing for keyboard or touch users.
  - Focus inside the strip pauses it, for strips that hold links. The Pause button sits outside that scope. A button keeps focus after a click, so inside the scope it would hold the strip paused even after "resume" (tested).
- **Reduced motion:** a static, wrapped list with every item visible and the copy hidden (tested).
- **RTL:** the strip moves toward the inline start (rightward in RTL), so new items arrive from the inline end, in reading order (tested).
- **Accessibility:** the duplicate track is `aria-hidden`, so each name is read once. Keep links out of marquees where possible: a moving target is hard to hit.

---

## 15. Pointer spotlight and tilt

**Use when:** an Explore or Persuade surface has a few showcase cards, and a little physical response adds to them. **Avoid when:** the cards are in an Operate surface or a dense grid, or there are more than a handful on screen.

**Tier and tokens:** feedback. The pointer drives the card directly with no easing, and `--dur-state` with `--ease-standard` eases it back on leave. Tilt is at most 6° *(judgment)*.

```html
<a class="tilt" href="#lot-12">
  <div class="tilt__inner">
    <h2>Lot 12, Huila</h2>
    <p>Washed, 1,750 m, notes of red apple and panela.</p>
  </div>
</a>
```

```css
/* The outer card takes the pointer and never moves; the inner layer tilts. */
.tilt { display: block; perspective: 800px; color: inherit; text-decoration: none; border-radius: var(--radius-lg); }
.tilt__inner {
  position: relative;
  overflow: clip;
  border-radius: inherit;
  transform: rotateX(var(--tilt-x, 0deg)) rotateY(var(--tilt-y, 0deg));
  transition: transform var(--dur-state) var(--ease-standard);
}
.tilt:hover .tilt__inner { transition: none; } /* follow the pointer directly; ease back on leave */

/* Spotlight: a soft disc moved with translate (compositor), not a repainted gradient.
   Physical left/top on purpose: the offsets come from the pointer, which is physical. */
.tilt__inner::before {
  content: "";
  position: absolute;
  top: -10rem;
  left: -10rem;
  inline-size: 20rem;
  block-size: 20rem;
  border-radius: 50%;
  background: radial-gradient(closest-side, color-mix(in oklch, var(--accent) 22%, transparent), transparent);
  translate: var(--spot-x, -100vw) var(--spot-y, 0);
  pointer-events: none;
}
```

```js
const finePointer = matchMedia('(hover: hover) and (pointer: fine)');
const reduce = matchMedia('(prefers-reduced-motion: reduce)');
const MAX_TILT = 6; // degrees

for (const card of document.querySelectorAll('.tilt')) {
  const inner = card.querySelector('.tilt__inner');
  let frame = 0;
  let last;
  card.addEventListener('pointermove', (e) => {
    if (!finePointer.matches || reduce.matches) return;
    last = e;
    frame ||= requestAnimationFrame(() => { // at most one style write per frame
      frame = 0;
      const r = card.getBoundingClientRect();
      const x = (last.clientX - r.left) / r.width - 0.5; // -0.5 … 0.5, physical: never mirrored
      const y = (last.clientY - r.top) / r.height - 0.5;
      inner.style.setProperty('--tilt-x', `${(-y * MAX_TILT).toFixed(2)}deg`);
      inner.style.setProperty('--tilt-y', `${(x * MAX_TILT).toFixed(2)}deg`);
      inner.style.setProperty('--spot-x', `${last.clientX - r.left}px`);
      inner.style.setProperty('--spot-y', `${last.clientY - r.top}px`);
    });
  });
  card.addEventListener('pointerleave', () => {
    cancelAnimationFrame(frame);
    frame = 0;
    for (const p of ['--tilt-x', '--tilt-y', '--spot-x', '--spot-y']) inner.style.removeProperty(p);
  });
}
```

- **How it works:**
  - The edge under the pointer dips away.
  - The outer link never moves, so the hit area is stable (tested).
  - Twenty pointer events in one frame produced one round of style writes (tested).
  - The spotlight is a translated disc, not a gradient repainted on every move.
- **Sizes:** 6° of tilt, 800 px perspective and a 20 rem disc *(judgment)*.
- **Reduced motion:** no tilt and no spotlight (tested).
- **Touch and coarse pointers:** static (tested with touch emulation). Touch users get the plain card and its normal link behaviour.
- **RTL:** nothing flips. The pointer is physical, so the tilt follows the hand in both directions (tested: same sign in LTR and RTL).
- **Accessibility:**
  - The effect is decoration on top of a normal link.
  - Keyboard focus gets the standard focus ring, not a tilt.
  - Do not put text that must be read inside a strongly tilted layer.

---

## 16. Loading: skeleton and determinate progress

**Use when:** data takes long enough that the screen would otherwise look broken or frozen. **Avoid when:** loads finish in under a second. Show nothing; a flash of skeleton is worse than a short wait.

**Timing rules:**

| Expected wait | Show | Basis |
|---|---|---|
| Under 1 s | Nothing. The skeleton stays invisible for its first second. | *(sourced: NN/g response times)* |
| About 2–10 s | A skeleton in the shape of the content, or a spinner for small areas | *(sourced: NN/g skeleton screens, progress indicators)* |
| Over 10 s, or a known amount of work (uploads, imports) | A determinate progress bar with a percentage | *(sourced: NN/g progress indicators)* |

**Tier and tokens:**
- The fade-in uses `--dur-state` with `--ease-standard`.
- The sweep runs for 1.6 s: 60% moving, 40% resting *(judgment)*.
- Progress updates use `--dur-state` with `linear`.

```html
<section class="results" aria-busy="true" aria-label="Order history">
  <div class="skeleton" aria-hidden="true">
    <div class="skeleton__line"></div><div class="skeleton__line"></div><div class="skeleton__line"></div>
  </div>
  <p class="sr-only">Loading order history…</p>
</section>

<div class="progress" role="progressbar" aria-label="Uploading photos" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0">
  <div class="progress__bar"></div>
</div>
```

```css
/* ---------- Skeleton: hidden for the first second, so fast loads show nothing ---------- */
.skeleton {
  display: grid;
  gap: var(--space-2);
  animation: skeleton-in var(--dur-state) var(--ease-standard) 1s backwards;
}
@keyframes skeleton-in { from { opacity: 0; } }
.skeleton__line {
  position: relative;
  overflow: clip;
  block-size: 1em;
  border-radius: var(--radius-sm);
  background: var(--surface-2);
}
@media (prefers-reduced-motion: no-preference) {
  .skeleton__line::after { /* the sweep runs toward the inline end, in reading direction */
    content: "";
    position: absolute;
    inset: 0;
    background: linear-gradient(90deg, transparent, color-mix(in oklch, var(--surface) 70%, transparent), transparent);
    translate: calc(var(--dir) * -100%) 0;
    animation: skeleton-sweep 1.6s var(--ease-standard) infinite;
  }
}
@keyframes skeleton-sweep {
  60%, 100% { translate: calc(var(--dir) * 100%) 0; } /* sweep, then rest */
}
.results > * { transition: opacity var(--dur-state) var(--ease-standard); }
@starting-style { .results > * { opacity: 0; } }

/* ---------- Determinate progress ---------- */
.progress {
  block-size: 6px;
  overflow: clip;
  border-radius: var(--radius-pill);
  background: var(--surface-2);
}
.progress__bar {
  block-size: 100%;
  background: var(--accent);
  transform-origin: left;
  scale: var(--progress, 0) 1;
  transition: scale var(--dur-state) linear;
}
.progress__bar:dir(rtl) { transform-origin: right; }
```

```js
// Swap skeleton for content; the region stops being busy in the same step.
function showResults(region, nodes) {
  region.replaceChildren(...nodes);
  region.setAttribute('aria-busy', 'false');
}

// Update a determinate bar; fraction is 0 … 1.
function setProgress(el, fraction) {
  const f = Math.min(1, Math.max(0, fraction));
  el.querySelector('.progress__bar').style.setProperty('--progress', f);
  el.setAttribute('aria-valuenow', String(Math.round(f * 100)));
}
```

- **How it works:**
  - The skeleton's 1 s `animation-delay` *(sourced: NN/g response times)* with a `backwards` fill keeps it invisible for that second. No timer code is needed (tested: opacity 0 at 500 ms, 1 at 1300 ms).
  - The content that replaces it fades in through `@starting-style`.
  - The bar grows with `scale`, so no layout runs per frame.
- **Avoid a flash:** once a skeleton has appeared, keep it for at least ~300 ms before swapping in content *(judgment)*.
- **Reduced motion:** the sweep is not declared, so the skeleton is static. The fade-in and the progress bar stay, because they carry state (tested).
- **RTL:** the sweep runs toward the inline end (leftward), and the bar grows from the right (tested).
- **Accessibility:**
  - `aria-busy` on the region while it loads, plus a visually hidden "Loading…" line.
  - The bar is a `progressbar` with a label and `aria-valuenow`. Screen readers query it, so don't also announce every percent in a live region.
  - A sweep that keeps going past 5 s is auto-moving content *(sourced: WCAG 2.2 SC 2.2.2)*. That is another reason to switch to determinate progress for long waits.

---

## Sources

Versions and support data are in `platform-and-libraries.md`. Everything marked "tested" was observed in the recipe test harness, in Chromium only.

- MDN browser-compat-data and web-features (Baseline statuses): https://unpkg.com/@mdn/browser-compat-data/data.json and https://unpkg.com/web-features/data.json
- MDN, `@starting-style`: https://developer.mozilla.org/en-US/docs/Web/CSS/@starting-style
- MDN, `transition-behavior`: https://developer.mozilla.org/en-US/docs/Web/CSS/transition-behavior
- MDN, Using the Popover API (animating popovers): https://developer.mozilla.org/en-US/docs/Web/API/Popover_API/Using
- MDN, `interpolate-size`: https://developer.mozilla.org/en-US/docs/Web/CSS/interpolate-size
- MDN, Using CSS anchor positioning: https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_anchor_positioning/Using
- MDN, `animation-timeline`: https://developer.mozilla.org/en-US/docs/Web/CSS/animation-timeline
- MDN, CSS scroll-driven animations: https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_scroll-driven_animations
- MDN, `animation-range`: https://developer.mozilla.org/en-US/docs/Web/CSS/animation-range
- MDN, Using the View Transition API: https://developer.mozilla.org/en-US/docs/Web/API/View_Transition_API/Using
- MDN, `@view-transition`: https://developer.mozilla.org/en-US/docs/Web/CSS/@view-transition
- MDN, `:active-view-transition-type()`: https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Selectors/:active-view-transition-type
- MDN, `prefers-reduced-motion`: https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion
- Chrome for Developers, Same-document view transitions (reduced motion): https://developer.chrome.com/docs/web-platform/view-transitions/same-document
- Chrome for Developers, Cross-document view transitions: https://developer.chrome.com/docs/web-platform/view-transitions/cross-document
- CSSWG, CSS View Transitions Module Level 2 (Editor's Draft): https://drafts.csswg.org/css-view-transitions-2/
- W3C, WCAG 2.2 (SC 2.2.2 Pause, Stop, Hide; SC 4.1.3 Status Messages): https://www.w3.org/TR/WCAG22/
- W3C Internationalization, Structural markup and right-to-left text in HTML: https://www.w3.org/International/questions/qa-html-dir
- NN/g, Executing UX Animations: Duration and Motion Characteristics: https://www.nngroup.com/articles/animation-duration/
- NN/g, Response Times: The 3 Important Limits: https://www.nngroup.com/articles/response-times-3-important-limits/
- NN/g, Progress Indicators Make a Slow System Less Insufferable: https://www.nngroup.com/articles/progress-indicators/
- NN/g, Skeleton Screens 101: https://www.nngroup.com/articles/skeleton-screens/
- IBM Carbon, Motion: Choreography (stagger in small steps; whole sequence within 500 ms): https://carbondesignsystem.com/elements/motion/choreography/
- Motion documentation (`MotionConfig`, `AnimatePresence`, layout animations, springs): https://motion.dev/docs/react-accessibility and https://motion.dev/docs/react-layout-animations
- GSAP documentation (ScrollTrigger, SplitText, `gsap.matchMedia()`): https://gsap.com/docs/v3/ (SplitText options were checked against the installed package)
