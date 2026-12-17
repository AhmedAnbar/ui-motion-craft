# Design foundations

The numbers and patterns behind type, colour, space, hierarchy, states, forms, browser surfaces and tokens. Each value maps to a token in `assets/tokens.css`: change the token, not the call site.

Labels: *(sourced)* means a primary source in the list at the end; *(judgment)* means this skill's default, a starting point you may tune. Support data for newer CSS is in `platform-and-libraries.md`; this file names features without versions. Copy and microcopy guidance is in `direction-and-anti-slop.md` §7.

Contents:
1. Type: pairing, scale, fluid sizing, measure and leading, wrapping, numerals, RTL and Arabic
2. Colour: dosage, OKLCH ramps, `light-dark()`, dark mode, tinted neutrals, contrast
3. Space and layout
4. Hierarchy and cognitive load
5. States and forms
6. Browser surfaces
7. Tokens: DTCG JSON and Tailwind `@theme`

---

## 1. Type

### 1.1 Pairing

Give each family a role, then choose faces that differ on one axis and agree on the rest.

- **One or two families** *(judgment)*: a display face for headings and the focal moment, a text face for reading and all UI. One family with a wide weight range is often enough for Operate and Read.
- **Contrast on one axis only:** structure (serif against sans), width, or weight. Faces that differ in everything look accidental; faces that differ in nothing look like a mistake.
- **Match the rest.** Similar x-height and proportions let a heading and its lead read as one voice.
- **Choose from the subject, not the category.** Linking a genre to a letterform (literature to serifs, software to monospace) is a reflex, not a reason. A face earns its place through an era, tool or voice the subject really has (`direction-and-anti-slop.md` §2).
- **Mono only for real code, data and identifiers.** Set on headings to look technical, it is decoration pretending to be content.
- **Check script coverage first.** An Arabic, Hebrew, Cyrillic or Greek audience needs those glyphs in the face or a matched partner (1.7).
- **Load lean.** Subset, use `font-display: swap`, and shape the fallback with `size-adjust`, `ascent-override` and `descent-override` in `@font-face`, so the swap does not shift layout.

### 1.2 Scale

The seven fluid steps in `tokens.css` rise by 1.2× per step at the narrowest viewport and by about 1.33–1.5× at the widest, so headings gain drama only where there is room *(judgment)*.

| Token | Min → max | Use |
|---|---|---|
| `--step--1` | 0.83 → 0.94rem | captions, labels, meta, table headers |
| `--step-0` | 1 → 1.13rem | body and UI text; never below 1rem |
| `--step-1` | 1.2 → 1.5rem | lead paragraph, h4, card titles |
| `--step-2` | 1.44 → 2rem | h3 |
| `--step-3` | 1.73 → 2.8rem | h2; the top step on most Operate screens |
| `--step-4` | 2.07 → 4.2rem | h1 on Read and Operate pages |
| `--step-5` | 2.5 → 6rem | display: the hero or focal moment on Persuade and Explore |

- **Use the steps, never ad hoc sizes.** A page with eleven font sizes has no scale.
- **Skip steps to be decisive.** An h1 at `--step-5` over body at `--step-0` reads more clearly than `--step-2` over `--step-1`.
- **Compress the scale on Operate screens** (top step around `--step-3`); use the full range on Persuade *(judgment)*.

### 1.3 Fluid sizing with `clamp()`

1. **Min and max in rem,** so the user's font-size setting applies.
2. **Preferred value = rem + vw, never bare vw.** Browser zoom grows the rem part but not the vw part, so pure vw ignores zoom.
3. **Keep max ≤ 2.5 × min.** Browser zoom scales `rem` but not `vw`, so a wide fluid range can stop text from doubling at 200% zoom. Bounding the ratio guarantees it does *(sourced: Smashing Magazine, "Addressing Accessibility Concerns With Using Fluid Type", 2023; WCAG 1.4.4, AA)*. MDN's clamp page words a lower bound instead (max at least twice min); the published analysis supports the upper bound, and narrow ranges like `--step--1` to `--step-3` pass easily. Either way, prove it with the test in point 5.
4. **Keep the vw share small on display steps** *(judgment)*: it is the part zoom cannot grow.
5. **Test:** zoom the browser at a desktop width and confirm every step reaches double size without clipping or overlap.

Preferred value between viewport widths `v1` and `v2` (in rem):

```
slope     = (max - min) / (v2 - v1)
preferred = (min - slope × v1)rem + (slope × 100)vw
```

Example over 20rem → 80rem, i.e. 320 → 1280 px *(judgment)*: 1.44rem → 2rem gives `clamp(1.44rem, 1.25rem + 0.93vw, 2rem)`, close to `--step-2`.

### 1.4 Measure and leading

| Setting | Value | Basis |
|---|---|---|
| Body measure | 45–75 characters; `--measure: 68ch` | *(judgment)*, a long-standing typographic convention |
| Hard limit | 80 characters (40 for CJK) | *(sourced: WCAG 1.4.8, AAA)* |
| Body leading | `--leading-body: 1.55`; at least 1.5 | 1.5 floor *(sourced: WCAG 1.4.8)*; 1.55 *(judgment)* |
| Paragraph spacing | at least 1.5 × the line spacing | *(sourced: WCAG 1.4.8)* |
| Display leading | `--leading-tight: 1.1`; 1.2–1.3 for h3–h4 | *(judgment)* |

- **`ch` is the width of the digit 0,** usually wider than an average letter, so `68ch` holds more than 68 characters. Check by eye.
- **Never fix heights on text containers.** Text must survive user overrides of line height 1.5×, paragraph spacing 2×, letter spacing 0.12× and word spacing 0.16× *(sourced: WCAG 1.4.12, AA)*.
- **Align to the start; don't justify.** Browser justification leaves rivers, and 1.4.8 asks for unjustified text *(sourced)*.

### 1.5 Wrapping

- **`text-wrap: balance`** on headings, short captions and pull quotes: no heading ends on one stranded word. Engines cap how many lines they balance, so keep it to short text.
- **`text-wrap: pretty`** on body paragraphs: avoids a lone last word at a small layout cost.
- Both are enhancements; without support, text wraps normally (`platform-and-libraries.md`).
- **`hyphens: auto`** needs a correct `lang`; use it in narrow columns, never on headings.
- **`overflow-wrap: anywhere`** on user content (URLs, long codes), so it cannot force horizontal scrolling.

### 1.6 Numerals

| Need | CSS | Why |
|---|---|---|
| Tables, prices, timers, counters | `font-variant-numeric: tabular-nums` | equal-width digits align columns and stop changing numbers jittering |
| Codes and IDs | `slashed-zero` | separates 0 from O |
| Fractions | `diagonal-fractions` | real fraction glyphs instead of "1/2" |

- **End-align numeric columns** (`text-align: end`) so place values line up in both directions.
- **Format with `Intl.NumberFormat(locale)`.** Separators and digit shapes vary. Ask whether the audience expects Arabic-Indic or Western digits; many Arabic-language products use Western digits.

### 1.7 RTL and Arabic type

Arabic is joined, has no capitals, carries marks above and below the letters, and looks smaller than Latin at the same font size. Persian and Urdu share the script; Urdu in Nastaliq is taller still.

| Setting | Do | Why |
|---|---|---|
| Size | Set Arabic body somewhat larger than Latin; compare side by side per face | equal font sizes look unequal across scripts *(judgment)* |
| Leading | about 1.7–1.9 for body, at least 1.3 for headings *(judgment)* | tight leading clips or collides the marks |
| Letter spacing | always `normal`; scope tracking so it cannot reach Arabic | spacing letters apart breaks the joins (`motion-system.md` §8) |
| Hierarchy | size, weight and colour; no uppercase labels, no synthetic italics | Arabic has no case, and slanted Arabic is a distortion |
| Font stack | load an Arabic face; list Arabic-capable system faces before the generic | otherwise the fallback is arbitrary, with mismatched metrics |
| Direction | `dir="rtl"` on `<html>`, `dir="auto"` on inputs and user text, `<bdi>` around inserted names; never set base direction in CSS | the markup owns direction *(sourced: W3C i18n)* |

```css
/* Arabic overrides. Values are judgment; tune per face. "Brand …" = the web fonts you load. */
:root:lang(ar) {
  --font-body: "Brand Arabic Text", "Segoe UI", "Geeza Pro", "Noto Sans Arabic", system-ui, sans-serif;
  --font-display: "Brand Arabic Display", var(--font-body);
  --step-0: clamp(1.06rem, 1.02rem + 0.2vw, 1.2rem);
  --leading-body: 1.8;
  --leading-tight: 1.35;
}
.label:not(:lang(ar)) { letter-spacing: 0.04em; } /* tracking only where the script tolerates it */
```

---

## 2. Colour

### 2.1 Choose a dosage before any values

| Strategy | What it looks like | Fits |
|---|---|---|
| **Restrained** | tinted neutrals do almost everything; one accent for actions, focus and one highlight | Operate, Read; products whose content (photos, data) brings the colour |
| **Committed** | one saturated colour owns whole regions (hero band, navigation, a section); neutrals elsewhere | Persuade; brands with one strong colour |
| **Full palette** | three or four named roles, each with a job (product lines, data series) | Explore, children's products, categorical data |
| **Drenched** | the surface *is* the colour; text and UI are its tints and shades | one Persuade or Explore section; rarely a whole product |

Then name 4–6 roles *(judgment)* and only then pick values. `tokens.css` roles: `--surface`, `--surface-2`, `--text`, `--text-muted`, `--line`, `--accent`, `--accent-ink`, `--focus-ring`, `--danger`, `--success`.

### 2.2 OKLCH ramps

- **`oklch(L C H)`:** L is *perceived* lightness, so equal L steps look evenly spaced, unlike HSL *(sourced: MDN oklch)*; C is chroma (0 = grey); H is the hue angle.
- **Build a ramp:** fix H, step L, and let C peak mid-ramp and taper toward both ends. Very light and very dark colours cannot hold high chroma in sRGB, and the browser maps out-of-gamut values, which can shift them *(judgment)*.
- **Example for H 250,** L/C pairs, each inside sRGB *(judgment)*: 97/0.01, 92/0.03, 84/0.07, 72/0.12, 60/0.15, 52/0.13, 44/0.11, 34/0.085, 24/0.06, 17/0.035. For this hue chroma peaks near L 60; other hues peak elsewhere, so check each value in a gamut-aware picker.
- **Hover and pressed variants:** `color-mix(in oklch, …)` or relative colour syntax, `oklch(from var(--accent) calc(l - 0.06) c h)`; the 0.06 step is *(judgment)* (support: `platform-and-libraries.md`). A pair that needs a checked contrast ratio gets an explicit token.

### 2.3 `light-dark()` and `color-scheme`

`color-scheme: light dark` on `:root` (already in `tokens.css`) tells the browser to draw native inputs and scrollbars in the active scheme, and lets `light-dark()` resolve to its dark value. For a theme switch, change `color-scheme`, not the tokens; every `light-dark()` follows:

```css
:root[data-theme="light"] { color-scheme: light; }
:root[data-theme="dark"]  { color-scheme: dark; }
```

Default to the system setting and persist an explicit choice.

### 2.4 Pick dark or light from the scene of use

Write one sentence about who uses the screen, where and when, and let it pick the scheme, never the category. "A picker scanning shelves under warehouse lights" points to light and high contrast; "a sound engineer in a dim studio after midnight" points to dark; "it's a developer tool" is not a reason. If the product needs both, design both: neither is the inverse of the other.

Dark-scheme craft *(judgment: common practice, not a standard)*:
- a tinted near-black ground (tokens: L 17%), not pure black, so elevation steps stay visible;
- elevation by lighter surfaces, not shadows, which vanish on dark;
- accents with lower chroma and higher L, so they don't vibrate;
- every pair re-checked, because dark schemes fail in different places.

### 2.5 Tinted neutrals

- **Give greys a trace of the brand hue** (tokens: C 0.005–0.02 at `--hue`) so they belong to the palette *(judgment)*.
- **On a coloured section, derive secondary text from that section's hue** by moving L; grey on colour looks dirty *(judgment)*.
- **Prefer explicit surface tokens to stacked translucent overlays.** Stacked alpha makes contrast unpredictable and uncheckable.

### 2.6 Contrast

| Pair | Minimum | Basis |
|---|---|---|
| Body text | 4.5:1 | *(sourced: WCAG 1.4.3, AA)* |
| Large text: at least 18 pt (24 CSS px) or 14 pt bold (about 18.7 CSS px) | 3:1 | *(sourced: WCAG 1.4.3 and its "large scale" definition; CSS fixes 1pt = 4/3 px)* |
| UI boundaries, icons, focus indicators, chart marks | 3:1 against adjacent colours | *(sourced: WCAG 1.4.11, AA)* |
| Disabled controls | none: inactive components are exempt | *(sourced: WCAG 1.4.3)*; keep them legible anyway |
| Enhanced target | 7:1; 4.5:1 for large text | *(sourced: WCAG 1.4.6, AAA)* |

- **Claim conformance with WCAG 2 ratios only.** APCA is at most a design lens; the WCAG 3 draft has not chosen a contrast algorithm *(sourced: WCAG 3 Working Draft)*.
- **OKLCH L is not contrast.** For neutral greys OKLab L is roughly the cube root of luminance, which gives a rule of thumb *(judgment, derived from the WCAG formula)*: on white, 4.5:1 needs L ≤ about 56%; on a dark surface at L 17%, text needs L ≥ about 59%. Saturated hues drift from this, so measure.
- **`contrast-color()` gives back black or white and nothing else,** and MDN cautions that on mid-tone grounds a passing ratio can still be hard to read *(sourced: MDN)*. Treat it as a fallback.
- **Measure every pair** in both schemes and every state (hover, selected, disabled); the DevTools colour picker shows the ratio.
- **Never colour alone** *(sourced: WCAG 1.4.1, A)*: pair status colour with an icon and words, and keep underlines on links in body text.

---

## 3. Space and layout

### 3.1 The scale

`--space-1` to `--space-9` are 4, 8, 12, 16, 24, 32, 48, 64 and 96 px, a 4-based scale. Use them by relationship *(judgment)*:

| Relationship | Steps | Example |
|---|---|---|
| Inside a control | `--space-1`–`--space-3` | icon to label, input padding |
| Inside a group | `--space-2`–`--space-4` | label to field, list items |
| Between groups | `--space-5`–`--space-6` | fieldsets, cards in a grid |
| Between sections | `--space-7`–`--space-9` | page sections |

### 3.2 Rhythm

- **Vary the gaps on purpose.** Small gaps bind things together and large gaps separate them; when every gap is the same size, the page has no levels.
- **Give a heading more room before it than after it,** so it reads as the start of what follows, not the end of what came before:

  ```css
  :where(h2, h3) { margin-block: var(--space-7) var(--space-3); }
  :where(h2, h3):first-child { margin-block-start: 0; }
  ```

- **Space children with `gap`,** not margins: gaps never collapse unpredictably and need no RTL changes.

### 3.3 Let nearness group things before boxes do

Escalate one step at a time: proximity, alignment, a divider, a tinted surface, then a bordered card. Use a card only for a real unit (clickable as a whole, movable, or compared with siblings), and never nest cards: doubled padding makes depth meaningless.

### 3.4 Grid, containers and reflow

Grid columns follow the inline direction, so this mirrors in RTL without changes. The 72rem, 16rem and 32rem values are *(judgment)*.

```css
.page {                     /* content column with a full-bleed escape */
  display: grid;
  grid-template-columns:
    [full-start] minmax(var(--space-5), 1fr)
    [content-start] min(100% - 2 * var(--space-5), 72rem) [content-end]
    minmax(var(--space-5), 1fr) [full-end];
}
.page > * { grid-column: content; }
.page > .full-bleed { grid-column: full; }

.cards {                    /* cannot overflow at 320 px */
  display: grid;
  gap: var(--space-5);
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 16rem), 1fr));
}

.product { container-type: inline-size; }   /* adapts to its slot, not the viewport */
@container (min-width: 32rem) {
  .product__body { display: grid; grid-template-columns: 1fr 2fr; gap: var(--space-5); }
}
```

- **Media queries** for page layout and user preferences; **container queries** for components that live in different slots.
- **At a 320 CSS px wide viewport, nothing may need sideways scrolling** *(sourced: WCAG 1.4.10, AA)*: `min()` inside `minmax()`, `flex-wrap`, `overflow-wrap: anywhere`.
- **Add a breakpoint where the content breaks,** not at device widths, then verify at the widths in SKILL.md step 7.

### 3.5 The squint test

Blur the page and read the order: the primary action or heading first, supporting content second, details last. If not, fix hierarchy before colour. To automate it, inject `html { filter: blur(6px) }` with a browser driver and screenshot (6 px *(judgment)*).

---

## 4. Hierarchy and cognitive load

- **One primary action per view.** Secondary actions are visibly quieter (outline or text style); the rest go in a menu. Two filled buttons side by side ask the user to make a choice the design should have made.
- **Limit options at decision points.** Each added option slows the choice (the Hick–Hyman law). Show the few most people need, about 3–5 *(judgment)*, and move the rest behind "More".
- **Disclose progressively.** Show what the common case needs and reveal advanced settings on request (`<details>`, a side panel, a later step). Never hide what most people need on every visit: disclosure costs a click each time.
- **Let defaults work.** Pre-select the most common safe option, and never re-ask for information given earlier in the same process *(sourced: WCAG 3.3.7, A)*.
- **Chunk long tasks** into steps of related fields and show where the person is ("Step 2 of 4").
- **Spend hierarchy tools in order of cost** *(judgment)*: position, size, weight, colour, then decoration.
- **Same thing, same look, same place** across screens.

---

## 5. States and forms

### 5.1 The nine states

| State | It must say… | Build it with | Motion tier |
|---|---|---|---|
| Default | what it is, and that it's interactive | a real `<button>`, `<a href>` or `<input>` | none |
| Hover | "this responds" | rules inside `(hover: hover) and (pointer: fine)`, paired with focus | feedback |
| Focus-visible | where the keyboard is | `:focus-visible` ring in `--focus-ring`, never under sticky UI (§6) | none: instant |
| Active | "received" | `:active` shift or scale; `aria-pressed` on toggles | press |
| Disabled | "not now", ideally why | `disabled` plus a nearby reason; prefer enabled + validation to a dead submit | none |
| Loading | work in progress | §5.2; `aria-busy` on the region; stable layout | state |
| Empty | what will appear, and the first action | §5.4 | none |
| Error | what failed and how to fix it | §5.3 | state |
| Success | what happened and what's next | §5.4 | state |

```css
.btn {
  --btn-bg: var(--accent);
  background: var(--btn-bg);
  color: var(--accent-ink);
  border-radius: var(--radius-sm);
  min-block-size: 44px;   /* AAA target (WCAG 2.5.5); 24px is the AA floor (2.5.8) */
  transition-property: background-color, translate;
  transition-duration: var(--dur-feedback-out), var(--dur-press);
  transition-timing-function: var(--ease-standard);
}
.btn:focus-visible {
  --btn-bg: color-mix(in oklch, var(--accent) 88%, var(--text));
  outline: 2px solid var(--focus-ring);
  outline-offset: 2px;
}
@media (hover: hover) and (pointer: fine) {
  .btn:hover:not(:disabled) {
    --btn-bg: color-mix(in oklch, var(--accent) 88%, var(--text));
    transition-duration: var(--dur-feedback), var(--dur-press);  /* hover-in slower than out */
  }
}
.btn:active { translate: 0 calc(var(--motion) * 1px); }  /* vertical: no RTL flip; 0 under reduce */
.btn:disabled { opacity: 0.55; cursor: not-allowed; translate: none; }
```

Mixing toward `--text` darkens the accent in light mode and lightens it in dark mode. Reduced motion keeps the colour feedback and drops the 1 px press. The 88% mix and the 0.55 opacity are *(judgment)*.

### 5.2 Loading

| Wait | Show | Basis |
|---|---|---|
| under about 1 s | no looped indicator; keep the control in a pressed or busy state | *(sourced: NN/g)*: it would only flash |
| 2–10 s | a looped indicator for part of a page; a skeleton for a full-page load | *(sourced: NN/g)* |
| over 10 s | determinate progress (percent or steps) and a way to cancel or leave | *(sourced: NN/g)* |

- **The sources give no rule for 1–2 s.** Test with real latency and choose.
- **Response limits** *(sourced: NN/g)*: 0.1 s feels instant, 1 s keeps the flow of thought, 10 s loses attention.
- **Skeletons match the final layout,** so nothing shifts when content lands. They stay static under reduced motion and never shimmer forever (`direction-and-anti-slop.md` §5).
- **Announce it:** a `role="status"` region says "Loading results…", then "24 results", without moving focus *(sourced: WCAG 4.1.3, AA)*.

### 5.3 Errors

- **Show each error twice:** inline beside its field, and in a summary at the top that links to each field *(sourced: GOV.UK error message)*.
- **Say what is wrong and how to fix it,** in the field's terms: "Enter a date after 1 March", not "Invalid input". WCAG 3.3.1 (A) requires the error in text; 3.3.3 (AA) the fix when known *(sourced)*.
- **Wire it:** `aria-invalid="true"` and `aria-describedby` pointing at the message; move focus to the summary after a failed submit; never clear what the person typed.
- **Validate on submit, and on blur once a field has been edited;** don't flag a field while its first value is still being typed *(judgment)*.
- **Pair colour with an icon and text** (WCAG 1.4.1).
- **Page-level failures (network, server):** say what failed, whether data was saved, and the next step (`direction-and-anti-slop.md` §7).

### 5.4 Empty and success

Empty states *(judgment; no primary source was checked)*:
- **First use:** what will live here, and the action that creates the first item.
- **No results:** the query echoed back, why nothing matched if known, and how to widen (clear filters).
- **Cleared:** confirmation that empty is good ("All caught up").

Success: say what happened and what's next ("Invoice sent to Dana. Find it under Sent."), announced with `role="status"` without moving focus (WCAG 4.1.3). Never put an error, or anything people must act on, in an auto-dismissing toast. After a destructive action, offer undo rather than a confirmation in advance *(judgment)*.

### 5.5 Forms

- **A visible `<label for>` above every field.** Above handles long labels, translation, RTL and zoom *(judgment)*.
- **A placeholder is not a label:** it vanishes on input, often fails contrast, and looks like a filled value. Use it for a format example at most.
- **`<fieldset>` and `<legend>`** around radio and checkbox groups.
- **Mark the minority.** If most fields are required, mark the optional ones "(optional)" in the label text; never signal required by colour or an asterisk alone.
- **`autocomplete` tokens** (`name`, `email`, `tel`, `street-address`, `postal-code`, `cc-number`, `one-time-code`, `username`, `current-password`, `new-password`…) let browsers and password managers fill fields, and satisfy WCAG 1.3.5.
- **`type` and `inputmode` match the data:** `email`, `tel` and `url` types; `inputmode="numeric"` for codes; `type="number"` only for real quantities.
- **Allow paste everywhere,** especially passwords and codes; password managers depend on it (WCAG 3.3.8).
- **Hint text above the input,** linked with `aria-describedby`.
- **Size fields to the expected input:** a short postcode field and a long street field tell people what to enter.
- **Auto-growing textarea:** `field-sizing: content` as an enhancement (`platform-and-libraries.md`).

WCAG 2.2 criteria for errors, status messages, targets and authentication are tabulated in `accessibility.md` §1. Three more apply to every form *(sourced: WCAG 2.2)*:
- **1.3.5 Identify Input Purpose (AA):** fields about the user expose their purpose, which `autocomplete` does.
- **3.3.2 Labels or Instructions (A):** a label or instruction wherever input is needed.
- **2.5.3 Label in Name (A):** the accessible name contains the visible label text, so voice users can say what they see.

---

## 6. Browser surfaces

Style the pieces the browser supplies itself: selection, caret, scrollbars, focus, underlines. Each takes a line or two, and leaving them at defaults is what makes a careful page feel unfinished.

| Surface | CSS | Note |
|---|---|---|
| Selection | `::selection { background: color-mix(in oklch, var(--accent) 30%, transparent); }` | in `tokens.css`; keep selected text readable |
| Caret, native controls | `caret-color` and `accent-color: var(--accent)` | in `tokens.css`; covers checkbox, radio, range, progress |
| Controls and scrollbars per scheme | `color-scheme: light dark` | §2.3 |
| Focus ring | `outline: 2px solid var(--focus-ring); outline-offset: 2px` on `:focus-visible` | 3:1 against adjacent colours (1.4.11); 2 px matches the AAA appearance target (2.4.13) *(sourced)* |
| Focus under a sticky header | `scroll-padding-block-start` on `html` = header height plus a gap | focus must not be fully hidden by sticky UI *(sourced: WCAG 2.4.11, AA)* |
| Link underline | `text-underline-offset: 0.18em; text-decoration-thickness: from-font` | clears descenders (0.18em *(judgment)*); keep it in body text (1.4.1) |
| Numbers | `font-variant-numeric: tabular-nums` on data | §1.6 |
| Scrollbars | `scrollbar-color: var(--line) transparent; scrollbar-gutter: stable` | support varies (`platform-and-libraries.md`); never hide the scrollbar of a scrollable region |
| List markers | `::marker { color: var(--text-muted); }` | |

---

## 7. Tokens: DTCG JSON and Tailwind `@theme`

`tokens.css` is the source of truth; generate other formats from it rather than keeping a second set by hand.

### 7.1 What maps where

| `tokens.css` | DTCG 2025.10 type *(sourced: DTCG Format, Color and Resolver modules)* | Tailwind |
|---|---|---|
| `--dur-*` | `duration`: `{ "value": 250, "unit": "ms" }` (`ms` or `s`) | `duration-(--dur-state)` |
| `--ease-*` | `cubicBezier`: `[x1, y1, x2, y2]`, x in 0–1 | `ease-(--ease-enter)` |
| duration + ease pair | `transition` composite: `duration`, `delay`, `timingFunction`, all required | write it in CSS |
| springs (`motion-system.md` §4) | the format has no spring type; keep stiffness, damping ratio and mass as sibling `number` tokens in one group | none: JS only |
| colour roles | `color`: `{ "colorSpace": "oklch", "components": [L, C, H] }`, L from 0 to 1, not a percentage | `@theme inline` → `--color-*` |
| light / dark values | Resolver module: a `theme` modifier with `light` and `dark` contexts, each pointing at its own file | one `light-dark()` per role |
| `--space-*`, `--radius-*` | `dimension`: `{ "value": 1.5, "unit": "rem" }` (`px` or `rem` only) | `p-(--space-5)`; `rounded-sm/md/lg` already carry the token values (7.3) |
| `--font-*` | `fontFamily`: a name or an array of names | `font-(family-name:--font-display)` |
| `--leading-*` | `number` | `leading-(--leading-body)` |
| `--step-*` (fluid) | no fluid type: store min and max as `dimension`, build the `clamp()` in the build step | `@theme inline` → `--text-step-*` |
| `--measure` (`68ch`) | none: `ch` is not an allowed unit | keep in CSS |
| `--motion`, `--dir`, `--hue` | not design tokens but runtime switches | keep in `:root` |

### 7.2 DTCG JSON

Tokens use `$value` and `$type`; a `$type` on a group applies to every token in it; references are `{group.token}`; the media type is `application/design-tokens+json`. The format is a Final Community Group Report, not a W3C Standard *(sourced: DTCG)*.

```json
{
  "motion": {
    "duration": {
      "$type": "duration",
      "state":      { "$value": { "value": 250, "unit": "ms" } },
      "state-exit": { "$value": { "value": 200, "unit": "ms" } }
    },
    "ease": {
      "$type": "cubicBezier",
      "standard": { "$value": [0.2, 0, 0, 1] },
      "enter":    { "$value": [0.05, 0.7, 0.1, 1] }
    },
    "transition": {
      "$type": "transition",
      "state-enter": { "$value": {
        "duration": "{motion.duration.state}",
        "delay": { "value": 0, "unit": "ms" },
        "timingFunction": "{motion.ease.enter}"
      } }
    },
    "spring": {
      "$type": "number",
      "standard-default": {
        "stiffness":     { "$value": 700 },
        "damping-ratio": { "$value": 0.9 },
        "mass":          { "$value": 1 }
      }
    }
  },
  "color": {
    "$type": "color",
    "accent": { "$value": { "colorSpace": "oklch", "components": [0.52, 0.17, 250] } }
  }
}
```

The spring values are Material 3's standard default *(sourced via `motion-system.md` §4)*. Configure your translation tool's name transform so `motion.duration.state` emits `--dur-state`: the recipes depend on the `tokens.css` names.

### 7.3 Tailwind `@theme`

Rules of Tailwind's CSS-first configuration *(sourced: Tailwind theme docs)*; version support is in `platform-and-libraries.md`.

- **`@theme` must be top-level,** never under a selector or media query. So `tokens.css` stays in `:root`, where `--motion`, `--dir` and the `light-dark()` colours can respond to selectors and media queries.
- **Namespaced variables become utilities:** `--color-*` (`bg-*`, `text-*`), `--text-*` (font size), `--leading-*`, `--font-*`, `--radius-*`, `--ease-*`. There is no duration namespace: use `duration-(--dur-state)`.
- **Use `@theme inline` for `var()` references,** so each utility carries the value itself instead of resolving at the wrong element.
- **Never map a token to its own name** (`--leading-body: var(--leading-body)`): Tailwind emits it as a self-reference in its theme layer. Use the variable syntax instead: `leading-(--leading-body)`, `font-(family-name:--font-display)`, `rounded-(--radius-pill)`.
- **Shared names already resolve to the tokens.** Tailwind's default theme also defines `--radius-sm`, `--radius-md`, `--radius-lg`, `--leading-tight` and `--font-mono`, but inside a cascade layer. The unlayered `tokens.css` wins, so `rounded-sm/md/lg` give 6, 10 and 18 px, `leading-tight` gives 1.1 and `font-mono` gives the token stack, not the values in Tailwind's docs.
- **Tailwind's `p-5` is not `--space-5`.** Its base step is 0.25rem, so `p-6` equals `--space-5` (1.5rem). For the named step write `p-(--space-5)`.

```css
@import "tailwindcss";
@import "./tokens.css";

@theme inline {
  --color-surface: var(--surface);
  --color-surface-2: var(--surface-2);
  --color-text: var(--text);
  --color-text-muted: var(--text-muted);
  --color-line: var(--line);
  --color-accent: var(--accent);
  --color-accent-ink: var(--accent-ink);
  --color-danger: var(--danger);
  --color-success: var(--success);
  --text-step-0: var(--step-0);
  --text-step-3: var(--step-3);
  --text-step-5: var(--step-5);
}
```

```html
<button class="bg-accent text-accent-ink rounded-sm transition-colors duration-(--dur-feedback) ease-(--ease-standard)">
  Reserve this drill
</button>
```

Tailwind's `motion-safe:` and `motion-reduce:` variants are the `no-preference` and `reduce` gates; still route travel distances through `--motion` (`motion-system.md` §9).

---

## Sources

All accessed 2026-12-15.

- Smashing Magazine, "Addressing Accessibility Concerns With Using Fluid Type" (2023): the max ≤ 2.5 × min bound. https://www.smashingmagazine.com/2023/11/addressing-accessibility-concerns-fluid-type/
- MDN, `clamp()`, Accessibility section. https://developer.mozilla.org/en-US/docs/Web/CSS/clamp
- MDN, `oklch()`. https://developer.mozilla.org/en-US/docs/Web/CSS/color_value/oklch
- MDN, `contrast-color()`. https://developer.mozilla.org/en-US/docs/Web/CSS/color_value/contrast-color
- W3C, WCAG 2.2 Recommendation (1.3.5, 1.4.1, 1.4.3, 1.4.4, 1.4.6, 1.4.8, 1.4.10–1.4.13, 2.4.11, 2.4.13, 2.5.3, 2.5.5, 2.5.8, 3.3.1–3.3.3, 3.3.7, 3.3.8, 4.1.3). https://www.w3.org/TR/WCAG22/
- W3C, WCAG 3.0 Working Draft (contrast algorithm not yet chosen). https://www.w3.org/TR/wcag-3.0/
- W3C Internationalization, Structural markup and right-to-left text in HTML. https://www.w3.org/International/questions/qa-html-dir
- NN/g, Response Times: The 3 Important Limits. https://www.nngroup.com/articles/response-times-3-important-limits/
- NN/g, Progress Indicators Make a Slow System Less Insufferable. https://www.nngroup.com/articles/progress-indicators/
- NN/g, Skeleton Screens 101. https://www.nngroup.com/articles/skeleton-screens/
- GOV.UK Design System, Error message. https://design-system.service.gov.uk/components/error-message/
- Design Tokens Community Group, Format, Color and Resolver Modules 2025.10. https://www.designtokens.org/TR/2025.10/format/ , https://www.designtokens.org/TR/2025.10/color/ , https://www.designtokens.org/TR/2025.10/resolver/
- W3C, CSS Values and Units Level 4, absolute lengths (1pt = 1/72in, 1px = 1/96in). https://www.w3.org/TR/css-values-4/#absolute-lengths
- Tailwind CSS, Theme variables (namespaces, `inline`, top-level rule). https://tailwindcss.com/docs/theme
- Tailwind CSS, transition-duration and transition-timing-function (custom-property syntax). https://tailwindcss.com/docs/transition-duration
