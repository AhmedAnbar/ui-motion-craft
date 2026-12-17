# Direction and anti-slop

How to choose a look that belongs to the subject, how to tell when output has slid into the generic, and how to write the words on the page. Read it when starting new visual work, when reviewing whether something looks generated, and when writing copy.

Labels: *(sourced)* means a primary source in the list at the end; *(judgment)* means this skill's default. The clusters and tells below describe what generated UI tends to fall into at the time of writing. They are calibration, not law: habits shift and these lists age, and a brief that asks for one of these looks always wins.

Contents:
1. Surface jobs
2. Finding a direction from the subject's world (method and three worked examples)
3. Anti-convergence
4. Default clusters
5. Tells by area: layout, type, colour, components, motion, copy, imagery
6. Over-correction
7. Copy
8. Imagery and icons

---

## 1. Surface jobs

Sort each screen by what the person on it is trying to get done (SKILL.md step 1). The job sets the ceiling for ambition and motion. The brief can lower it; only a clear reason raises it. Values in this table are *(judgment)*; the measure and leading figures are explained in `design-foundations.md` §1.4.

| | Persuade | Operate | Read | Explore |
|---|---|---|---|---|
| The person is here to | decide and act | finish a task fast | understand | be inside the work |
| Ambition | bold, one memorable idea | precise and quiet | typographic and calm | highest: the medium is the message |
| Density | low: one idea per screen | high where work happens: compact rows, tables, tight groups | medium, bounded by the measure | varies by piece |
| Type | characterful display up to `--step-5`, wide scale contrast | one UI text face, tabular numerals, top step around `--step-3` | a text face built for long reading, 45–75 characters, leading of at least 1.5 | expressive; may break the scale on purpose |
| Colour | any dosage; committed or drenched suit it | restrained; colour reserved for status, selection and the primary action | restrained; links unmistakable | any; full palette or drenched |
| Motion | one focal moment, plus feedback and continuity | feedback and state continuity only; nothing on load | feedback only; no reveals | rich, but interruptible, reducible and pausable, with a static fallback |

- **Decide per screen.** A pricing page persuades and the checkout after it operates. Don't let the landing page's ambition leak into the settings screen.
- **Spot a misjudged job:** an Operate screen with a hero banner, a Read page that animates its paragraphs, or a Persuade page that looks like an admin panel.

---

## 2. Finding a direction from the subject's world

Distinctive choices come from things only this subject has. Templates come from things every subject has.

1. **Name the job** (§1). It caps how far the direction can go.
2. **Collect 10–15 concrete nouns** *(judgment)* from five places: materials, tools and artefacts, places, rituals and processes, and the audience's own words. Ask the user, or read their existing material; otherwise derive them from what the product does. Collect nouns, not adjectives: "pegboard" gives you something to design with, "modern" gives you nothing.
3. **Turn the nouns into moves:**
   - **Colour:** what colours do these things actually have?
   - **Type:** what lettering exists in this world? Stencils, signage, ledgers, handwriting, manuscripts.
   - **Layout:** what structures organise it? A board, a chart, a timetable, a page of verse.
   - **Motion:** how do things move there? They hang, settle, ebb, get stamped, get scrolled.
4. **Write three directions in one sentence each,** each anchored on a different noun.
5. **Filter them** (§3). Drop any direction that can be guessed from the category. For each survivor, check whether it arrived at a cluster in §4 by default. Then pick one of the two that remain.
6. **Write the compact plan** (SKILL.md step 2.4): a dosage and 4–6 OKLCH values *(judgment)*, type roles, the layout concept, the one memorable element, and the motion plan.

### Example A: a neighbourhood tool library (Persuade: the membership page)

- **Vocabulary:** pegboard walls, painted tool outlines on shadow boards, luggage-tag labels, due-date stamps, hi-vis yellow, the workbench, and borrowers saying "I only need it once".
- **Directions:**
  1. Hardware-store orange and black with chunky industrial type. *Dropped: you could guess it from "tools".*
  2. Shadow board. The hero is a board of painted outlines, each tool hanging in its own outline, and each outline is a category link.
  3. Due-date stamp. The membership card is the hero, and big stamped return dates are the type motif across the page.
- **Survivors: 2 and 3. Pick 2:** its memorable element is also the navigation, while the stamp is a motif that sits on top of an ordinary layout.
  - **Colour:** committed. A pegboard-brown band carries the board, white surrounds it, and safety yellow appears only on tags and the primary action.
  - **Type:** a stencil face for tag numbers only, and a sturdy grotesk for everything else.
  - **Memorable element:** the board.
  - **Motion:**
    - On first load, the tools settle into their outlines once, within the focal tier.
    - On hover, a tool lifts from its outline. An inner layer moves; the hit area stays still.
    - Under reduced motion the tools are simply in place.

### Example B: an island ferry and tide timetable (Operate)

- **Vocabulary:** tide curves, chart datum, depth soundings, harbour notices, the magenta that nautical charts use for routes and lights, signal flags, and an early-morning quay.
- **Scene of use:** residents on an open quay in daylight, sometimes at dawn. That calls for a light scheme with high contrast.
- **Directions:**
  1. Navy and white stripes with an anchor. *Dropped: guessable.*
  2. Nautical chart. Chart-paper neutrals, small upright numerals like soundings, and today's tide curve as the timeline that every sailing hangs from.
  3. Harbour chalkboard: a slate ground with chalk handwriting.
- **Survivors: 2 and 3. Pick 2:** this is an Operate screen, and handwritten times slow down the one thing people come to do. Restrained, with these values *(judgment; contrast checked: text 15:1, accent 5.8:1 on the surface)*:
  - `--surface`, chart white: `oklch(98% 0.006 220)`
  - `--surface-2`, shallows: `oklch(92% 0.035 220)`
  - `--text`, sounding ink: `oklch(25% 0.03 240)`
  - `--accent`, chart magenta for routes and the primary action: `oklch(52% 0.2 340)`
  - land buff, used only for map fills: `oklch(88% 0.05 85)`
- **Status:** shown with signal-flag patterns *plus* text, never colour alone.
- **Type:** one text face with tabular numerals.
- **Motion:** feedback and continuity only. The "now" marker moves along the curve when the time changes. Nothing animates on load.

### Example C: an archive of recorded Arabic oral poetry (Read, with an Explore layer; RTL)

- **Vocabulary:** the two half-lines of a classical verse set across a central gap, the rhyme letter that closes every line, majlis gatherings, cassette-era recordings, and commentary written in manuscript margins.
- **Directions:**
  1. Gold arabesque borders on deep green, with ornamental calligraphy everywhere. *Dropped: guessable from "Arabic".*
  2. The verse as the layout. Half-lines face each other across a central gutter, the recording's waveform runs down that gutter, and commentary sits in the margin like a manuscript gloss.
  3. Cassette nostalgia with tape labels and worn print.
- **Survivors: 2 and 3. Pick 2:** it is built from the poems' own structure, while the cassette look is about the recording medium.
  - **Colour:** restrained. Ink on a cool ground, with one accent reserved for the verse being recited.
  - **Type:**
    - a Naskh text face at generous size and leading (`design-foundations.md` §1.7);
    - a display face for poem titles only;
    - a Latin partner for transliteration.
  - **Motion:**
    - The highlight moves line by line with the audio, in the state tier.
    - It never moves per letter, which would break the joins (`motion-system.md` §8).
    - Media controls keep their usual orientation.

---

## 3. Anti-convergence

Generators converge because each choice is the most probable one. Counter that with a procedure, not willpower.

1. **Always write three candidates** *(judgment)*. One idea is a default; three force a comparison.
2. **Run the category test.** Hide the subject's name and read each direction. Drop any that someone could guess from a stock association: fintech means navy and a gradient, Arabic means gold arabesque, tools mean orange.
3. **Run the default test.** Compare the survivors with §4. If one sits in a cluster, ask whether this subject earned it. If not, make it specific to the subject, or leave the look and replace what it gave you (§4). Say what you changed.
   - If fewer than two directions survive the two tests, write new ones until two do. Choosing between two is the point of the exercise.
4. **Prefer content over decoration.** Choose the direction whose memorable element comes from the content itself (the tide curve, the verse layout) over one that comes from ornament.
5. **Vary your picks across projects.** You cannot remember earlier builds, so look for evidence of them:
   - `DESIGN.md` or a decision log;
   - other pages in the repo;
   - earlier turns of the conversation.

   Don't reuse the same cluster, palette family or type genre on consecutive projects. If nothing is visible and two candidates tie, take the one with more to build from in the subject's own world: more materials, objects and words to turn into detail.
6. **Record the decision** in `DESIGN.md` or the project's design doc, if there is one: the direction, dosage, type roles and memorable element. The next build can then vary from it.
7. **Let the brief win.**
   - If the brief or pinned brand guidelines specify a look, use it, even if it sits in a cluster.
   - Apply this file to execution quality (contrast, states, motion discipline), not to the aesthetic.
   - Mention once, briefly, what you would have done differently. Don't argue.

When the user wants to choose, show the two survivors in a sentence each and let them pick (SKILL.md step 2).

---

## 4. Default clusters

These are the looks generated UI falls into when nothing pushes back. Being in one is not the mistake. Arriving there by default, and executing it thinly, is. So the question is "chosen or defaulted?", not "in a cluster or not?" *(judgment)*.

- **Chosen:** you can say, in the subject's terms, why this look fits. The subject's own colours, materials, objects and words are visible in it, so it could not be moved onto a competitor unchanged.
- **Defaulted:** it would look the same for any subject in the category.

When a look has arrived by default, there are two good moves:

1. **Keep it and make it specific.** Pull its colours, textures, objects and words from this subject until it belongs to nobody else.
2. **Leave it, and replace what it gave you.** Each look supplies real qualities, such as warmth, depth, drama or energy. Removing the look without putting those qualities back produces a plain page, and a plain page loses to the cliché *(judgment)*. Each entry lists what the look gives, so you know what its replacement must also give.

Two moves that don't work:

- **Swapping to a neighbouring stock look** (§6).
- **Subtracting:** a quieter palette, fewer effects, flatter surfaces, and nothing added. Restraint means fewer loud moves, not less finish.

### 4.1 Warm paper editorial

A parchment-toned page, a display serif with dramatic thick-thin strokes and a fondness for italics, a baked-clay orange for emphasis, and spaced-out small capitals as labels.
- **Why the drift:** it signals taste without requiring any knowledge of the subject. Anything gentle, literary or aimed at families tends to slide toward it.
- **Right when:** the client is a literary journal or a print publisher, or the existing brand is built on these colours.
- **What it gives:** warmth, a printed and handmade feel, a calm reading rhythm, and a display face with character.
- **Done with craft:** the paper, ink and accent are this subject's actual materials. Typographic detail is real: proper figures, considered italics, and a hierarchy beyond size. Imagery has texture and light, not flat fills.

### 4.2 Dark terminal neon

An almost-black page, a single electric accent, outlines that bloom with light, and monospace for every label.
- **Why:** the reflex that equates software with darkness. Bright-on-black flatters a screenshot, and the halo effects cover for a weak hierarchy.
- **Right when:** the scene of use is genuinely dark (a studio, a cinema, night work), or the brand is built on it.
- **What it gives:** drama, a lit subject against shadow, and focus.
- **Done with craft:** a scheme chosen from the scene of use (`design-foundations.md` §2.4). Surfaces are tinted, with stepped elevation so depth reads. Glow appears only where something actually gives off light, and that light falls on its surroundings. The accent carries meaning.

### 4.3 Broadsheet rules

Thin ruled lines dividing every block, miniature monospace captions in capitals, sections numbered like chapters, and a column grid borrowed from print newspapers.
- **Why:** it signals rigour cheaply, and borders are the easiest structure to generate.
- **Right when:** the product is a real publication, a financial report or dense reference documentation.
- **What it gives:** rigour, density and the feel of a reference.
- **Done with craft:** rules separate comparable rows and carry structure. Hierarchy still comes from type size and space. Numbering appears only for real sequences, and mono only for code and data.

### 4.4 Sticker brutalism

Loud solid colour blocks, every element outlined in heavy black, shadows shifted sideways with no blur, labels styled like stickers, and squeezed extra-bold type.
- **Why:** it is the quickest way to look loud and fun, and the trend left plenty of examples behind.
- **Right when:** the brief asks for playful, zine or brutalist, or the product is a game or a youth brand.
- **What it gives:** energy, loudness and play.
- **Done with craft:** scale contrast, a committed colour dosage and one unexpected layout move. Offsets and outlines are tied to a physical idea from the subject, such as misregistered print for a print shop, rather than applied to everything.

### 4.5 Violet glow glass

Purple fading into blue or pink, panels that blur whatever is behind them, borders that glow, and headlines filled with a gradient.
- **Why:** it is heavily over-represented among launch pages, so it is the most probable version of "modern".
- **Right when:** the brand colour really is violet, or the brief deliberately references that era.
- **What it gives:** luminosity, depth through layers, and a sense of newness.
- **Done with craft:** the hue belongs to the brand or the subject and is used with a job. Translucency appears where something really sits over moving content, such as a sheet over a map. Light has a source, and text stays solid.

### 4.6 Template SaaS stack

A centred hero with two buttons, a logo strip, a grid of identical icon-title-blurb cards, three testimonials, three pricing tiers and an FAQ accordion.
- **Why:** it is the median landing page, and each section is an easy self-contained block.
- **Right when:** the items really are parallel and equal, as pricing tiers are.
- **What it gives:** a complete, familiar persuasion sequence: offer, proof, features, price and answers.
- **Done with craft:** keep the sequence if it fits, but compose each section for its content.
  - Rank the features.
  - Give the first one room and real evidence: the actual UI doing the task, or the actual object.
  - List the rest compactly.
  - Vary the section rhythm.

---

## 5. Tells by area

Each row gives the tell, what to do instead, and why. One tell is rarely fatal; three or more together read as "generated" *(judgment)*.

The rows mix two kinds of tell. Treat them differently.

- **Harm tells hurt people:** low contrast, colour-only status, motion that won't stop, emoji as icons, clickable `div`s, invented proof. Fix them every time.
- **Taste tells are habits:** a centred hero, a gradient, colour blobs, a familiar face, cards. Flag them only when they are reflexive. When you replace one, the replacement must be at least as rich as what it replaces (§4).

### Layout

| Tell | Replace with | Why |
|---|---|---|
| Every section centred, paragraphs included | A shared start edge. Centre only a short, single-focus moment. | Centred paragraphs have two ragged edges to scan. A start edge gives the eye a rail, and it mirrors cleanly in RTL. |
| The same padding and height for every section | Rhythm set by the content: dense sections tight, the focal one generous | Equal spacing tells the reader that everything matters equally. |
| Content boxed into cards by default | Proximity, alignment and dividers first. A card only for a unit that is clickable, movable or compared. | Every box adds border, padding and shadow noise, and eats width. |
| Cards nested inside cards | One container level, with inner structure from space | Doubled padding, and depth that means nothing |
| Hero of headline, subline, two buttons and a tilted product mock | Open with evidence: the real interface doing a real task, the actual object, or an outcome | The arrangement reads as a template before a word is read. |
| Tiles in random sizes | Tile size that encodes importance or content length | Arbitrary sizes imply a hierarchy that does not exist. |
| Full-viewport sections on Operate and Read screens | Sections as tall as their content, dense where the work happens | Tall empty sections push the task out of view. |

### Type

| Tell | Replace with | Why |
|---|---|---|
| One geometric sans in two weights for everything | A display and text pair with clear roles, or one family with a wide, deliberate weight range | Hierarchy needs contrast. |
| The face every generator reaches for first | A face from the subject's world (its era, signage or tool marks) that covers the scripts you need | A default face says nothing about the subject. |
| Gradient-filled heading text | Solid ink. Emphasis from size, weight or one word in the accent. | Contrast varies across the gradient and cannot be checked as one value. |
| Small tracked capitals above every heading | A label only where it adds information: a category, a step, a status | Repeated labels are filler, and Arabic has no capitals to track. |
| Body text small and mid-grey | `--step-0` (at least 1rem) in `--text` or `--text-muted` at 4.5:1 or better *(sourced: WCAG 1.4.3, AA)* | Small, low-contrast text is the most common readability failure. |
| A heading that ends on one stranded word | `text-wrap: balance` on headings | A lone word reads as an afterthought. |

### Colour

| Tell | Replace with | Why |
|---|---|---|
| Pure black text on pure white | Tinted neutrals (`--text`, `--surface`) | Extreme contrast glares, and tinted greys tie the neutrals to the palette. |
| The accent on links, icons, borders, badges and backgrounds at once | Pick the dosage first (`design-foundations.md` §2.1). The accent goes on actions and one highlight. | An accent used everywhere stops signalling anything. |
| Stacked translucent white or black overlays for every surface | Named surface tokens with explicit values | Stacked alpha makes contrast unpredictable. |
| Grey secondary text on a coloured section | Secondary text tinted from the section's own hue | Neutral grey looks dirty on colour. |
| A dark mode made by inverting the light one | A dark scheme designed from the scene of use, with elevation from lighter surfaces | Inverted shadows mean nothing, and saturated accents vibrate on dark. |
| Status shown by colour alone | Colour plus an icon plus words | Required by WCAG 1.4.1 (A) *(sourced)*. Colour-blind readers and monochrome screens lose the meaning otherwise. |
| Blurred colour blobs behind the hero | Colour with a job: a band, a surface, a data series | Blobs fill space without meaning, and they cost paint. |

### Components

| Tell | Replace with | Why |
|---|---|---|
| Emoji or Unicode symbols used as icons | One icon family (§8) | They render differently per platform, ignore your colours, and screen readers announce them by name. |
| Two filled buttons side by side | One primary; the other visibly quieter | The design should make the choice it is asking for. |
| A modal for every task | Inline expansion, a page or a popover. A modal only for a decision that must interrupt. | Modals hide context and add focus management. |
| Clickable `div`s | `<button>` and `<a href>` | Native elements give keyboard, focus and screen-reader support for free. |
| Essential information inside a tooltip | Visible text, or a disclosure | Touch has no hover, and tooltips hide what people need. |
| The same large radius on every element | Radius by hierarchy: `--radius-sm` for controls, `--radius-lg` for surfaces | One radius everywhere flattens the structure. |
| Form errors in a toast | Inline errors plus a summary (`design-foundations.md` §5.3) | Toasts vanish before the person has fixed the field. |
| Auto-rotating carousels and tabs for key content | Show the items and let people choose | Hidden slides are rarely seen, and auto-advance needs a pause control. |

### Motion

| Tell | Replace with | Why |
|---|---|---|
| Every section fades up on scroll | Content already present when it scrolls in. Animate only the focal moment or a real list (`motion-system.md` §5). | Repeated reveals slow scanning and make the page feel sluggish. |
| Bounce or overshoot on menus, dialogs and toggles by reflex | Decelerating entrances and critically damped springs. Overshoot only for momentum gestures (`motion-system.md` §3–4). | Overshoot reads as wobble and delays the settled state. |
| Perpetual pulse, shimmer or glow on buttons, badges or skeletons | Static states, with motion only on change. Any loop rests, pauses off-screen, and gets a pause control if it runs past 5 s (`motion-system.md` §10). | Constant motion competes with reading. WCAG 2.2.2 (A) requires pause, stop or hide for auto-motion over 5 s *(sourced)*. |
| Scroll hijacking: wheel or touch captured to drive a scene, or snapping that fights the user | Native scroll, a `position: sticky` stage and scroll-driven progress (`motion-recipes.md`) | Capturing the wheel takes away the user's own tools: dragging the scrollbar, Page Down and Space, trackpad inertia, in-page links and screen-reader navigation. |
| Content held at `opacity: 0` until a script reveals it | Visible by default. Hide only once the reveal script is running, and land on the final state under reduced motion (`motion-recipes.md`, scroll reveal). | If the script fails or loads late, whole sections ship blank. |
| Parallax on many layers, or on text | At most one depth layer, inside the focal moment, removed under reduced motion | Parallax is a vestibular trigger *(sourced: W3C, Understanding 2.3.3)*, and it costs frames. |
| A hover that moves the element under the pointer | Move an inner layer and keep the hit area still (`motion-system.md` §6) | The edge slides away and flickers between states. |
| `transition: all` | Name the properties. | It animates layout properties by accident. |
| Hovers and presses on slow, page-level durations | Tier tokens: `--dur-feedback`, `--dur-feedback-out`, `--dur-press` | Slow feedback feels like lag. |
| An entrance that replays when scrolled back into view | Entrances that run once (`motion-system.md` §5) | Replays make content feel unstable. |

### Copy

Details are in §7.

| Tell | Replace with | Why |
|---|---|---|
| Adjectives with no object: "seamless", "powerful", "next-level" | A verb and a result the reader can check | Filler fits any product, so it says nothing about this one. |
| "Get started", "Learn more", "Submit" | A verb plus its object | People scan buttons to predict what will happen. |
| Invented numbers, logos and testimonials | Real and sourced, or absent. Sample data marked as sample. | Fabricated proof is a trust problem and a legal risk. |

### Imagery

| Tell | Replace with | Why |
|---|---|---|
| Stock photos of people pointing at screens | The real product, place or team, or no photo | Stock reads as a placeholder and undermines trust. |
| Abstract 3D shapes or gradient meshes as the hero image | The subject itself | Abstraction avoids showing what is on offer. |
| Dashboards full of invented metrics | Real UI with realistic sample data, labelled as sample | Fake UI misrepresents the product. |
| A logo strip of companies that are not customers | Real customers, shown with permission, or nothing | It misleads, and it is easy to check. |
| Mixed icon styles (filled and outline, different strokes) | One family, one style per hierarchy level | The inconsistency reads as assembled, not designed. |

---

## 6. Over-correction

A banned habit tends to come back as its nearest substitute. Check the fix as hard as the original.

| Banned habit | Returns as | Spot it by | Real fix |
|---|---|---|---|
| Violet gradient glow | The same gradient blobs in teal, orange or green | The colour field still has no job. | Remove the role, not just the hue. If a colour field means nothing, delete it. |
| Fade-up on every section | Slide-in, blur-in or scale-in on every section | Most sections animate on entry. | Leave sections present and animate one focal moment. |
| Everything centred | Everything start-aligned in one column with identical spacing | The rhythm is still flat. | Vary spacing and width by content. |
| A grid of identical cards | Identical bordered rows, or equal-weight tiles in a mosaic | Every unit still carries the same weight. | Rank the items, and give the first one room and evidence. |
| The usual default face | Another over-used face, or a serif or mono picked only to signal a genre | You cannot say why this face fits, in the subject's terms. | Choose from the subject's world (§2). |
| One default cluster (§4) | A neighbouring cluster: warm editorial turns into broadsheet rules or dark neon | The new pick is just as defaulted. | Go back to the vocabulary list. |
| One default cluster (§4) | A plain page: the look removed and nothing put in its place | Flat surfaces, thin drawings, sections that repeat one block. It looks less finished than the cliché it avoided. | Put back what the look gave (§4), or keep the look and make it specific. |
| Any named substitute | The substitute becomes the new default: the same "safe alternative" palette or face on every project | Your last few builds share it. | Derive each choice from this subject's nouns (§2). |
| Emoji icons | Unicode arrows, stars and check marks | Characters sit in the markup where an icon should be. | An icon component marked `aria-hidden`, next to a text label |
| Bounce easing | A long, slow ease-out on everything | Feedback takes longer than the state tier. | Use the tier tokens. |
| Parallax | Pointer-following tilt on every card | Cards move with the pointer for no reason. | Static cards, and one focal moment. |
| Perpetual pulse | A perpetual gradient drift behind the content | Something is still moving after the page settles. | Stop it, or give it rests, an off-screen pause and a pause control. |
| Filler words | Their synonyms: "frictionless", "effortless", "supercharge" | Adjectives with no measurable object | A verb plus a result |

---

## 7. Copy

### 7.1 Rules

- **Open a Persuade page so the brand and the product are unmistakable:** what it is, who it is for, and one concrete result. Show the thing itself, in detail, not only a sentence about it.
- **Use specific verbs.** Write "Reserve a drill", "Download today's tides" and "Send invoice", not "Explore", "Discover" or "Get started".
- **Make buttons say what happens:** a verb plus its object. The label should match the title of the result: "Send invoice" leads to "Invoice sent".
- **On destructive actions, say exactly what goes and what that means:** "Delete N photos". Where possible, offer undo instead of asking for confirmation first.
- **Write errors in four parts,** in the user's terms and without blame:
  - what failed;
  - why, if known;
  - whether their work is safe;
  - how to fix it.
- **Make empty states say what goes here and what the first step is.**
- **Cut filler:** intensifiers, "just", "simply", and any sentence that would fit a competitor's page unchanged.
- **Never invent proof:** reviews, ratings, customer names or logos, sales figures, press quotes. Use real, sourced ones or leave them out.
- **Give owner facts realistic placeholders:** price, sizes, shipping, dates, opening hours. Design around a realistic value, mark it in the markup (for example `data-placeholder="price"`), and list it in your report (`finish-and-review.md` §3).
- **Label sample data as sample.**
- **Write for translation.**
  - Use whole sentences, never strings glued together from fragments.
  - Handle plurals with `Intl.PluralRules` or ICU messages.
  - Leave room for longer translations.
- **Use sentence case** for headings and buttons *(judgment)*. It scans faster and translates cleanly.

### 7.2 Copy tells and their replacements

| Tell | Replace with |
|---|---|
| "Elevate", "unlock", "seamless", "supercharge" | The concrete outcome the reader can check |
| "Get started" on every button | What starts: "Create an account", "Book a tool" |
| "Learn more" | The destination: "Read how lending works" |
| "Submit", "OK", "Yes" | The action: "Send application", "Delete draft", "Keep editing" |
| "Oops! Something went wrong." | "We couldn't save your changes because the connection dropped. Your edits are still here. Try again." |
| "Invalid input" | "Enter a postcode, for example SW1A 1AA" |
| One-word slogan triplets ("Fast. Simple. Secure.") | One specific claim, with its evidence |
| Headlines framed as a correction ("More than just a tool") | What it is, stated plainly and shown |
| A rhetorical question as the headline | A statement of what it does |
| "Welcome to [Product]" as a heading | The person's next task, or the product's purpose |
| Unsourced crowd claims ("Trusted by teams everywhere") | A named customer with permission, a sourced figure, or nothing |

---

## 8. Imagery and icons

**Icons**
- **Use one family.** If the project already ships an icon package (check `package.json`), use it. Otherwise choose one maintained library and stay with it.
- **Keep one style per hierarchy level** (outline or filled), one stroke weight, and a size tied to the text: about 1–1.25em *(judgment)*.
- **Pair icons with labels by default.**
  - Use icon-only buttons only for widely known actions such as close, search and menu, and give each one an accessible name (`aria-label` or visually hidden text).
  - Mark decorative icons `aria-hidden="true"`.
- **Never use emoji or Unicode symbols as icons.**
  - They render differently on each platform.
  - They carry colours that ignore your palette and colour scheme.
  - They cannot be styled.
  - Screen readers announce their names.
- **Mirror directional icons in RTL** (back, forward, chevrons, "send"). Do not mirror media controls, clocks or check marks (`motion-system.md` §8).

**Imagery**
- **Show the real thing:** the product, the place, the people. If you need placeholders, mark them as placeholders, both visibly and in the markup.
- **Never present generated or stock images as photos of a real place, product or person.**
- **Never fake the product or its proof.**
  - Screenshots show the real product, or are clearly labelled mockups.
  - No invented metrics, growth charts, ratings, customer logos or testimonials.
- **Keep one illustration style,** drawn from the subject's own idiom (§2).
- **Write alt text that gives the purpose, not the appearance:** "Ferry route from the north quay to the mainland". Decorative images get `alt=""`.
- **Reserve each image's space** with `width` and `height` or `aspect-ratio`, so nothing shifts when it loads. Lazy-load images below the fold, but never the hero.

---

## Sources

All accessed 2026-12-15.

- W3C, WCAG 2.2 Recommendation (1.4.1 Use of Color; 1.4.3 Contrast (Minimum); 2.2.2 Pause, Stop, Hide). https://www.w3.org/TR/WCAG22/
- W3C WAI, Understanding SC 2.3.3 Animation from Interactions (parallax and vestibular triggers). https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions.html
