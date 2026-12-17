<p align="center">
  <img src="docs/images/logo.svg" width="112" alt="">
</p>

<h1 align="center">ui-motion-craft</h1>

A Claude skill for designing and building web interfaces that look *decided* rather than defaulted, with motion that *explains* rather than decorates. It is accessible, performant and right-to-left aware by default.

It covers:
- visual direction;
- type, colour and layout foundations;
- every UI state;
- a tiered motion system: durations, easing, springs, choreography;
- tested recipes in plain CSS/JS, React + Motion, and GSAP;
- three.js / React Three Fiber;
- WCAG 2.2 accessibility;
- Core Web Vitals;
- a static audit script that catches common motion mistakes.

## What it builds

Four pages Claude built with the skill during testing, each from a one-paragraph brief. The brands are made up, and every picture in these screenshots is drawn in code.

<table>
<tr>
<td width="50%"><img src="docs/images/hot-sauce.jpg" alt="Dark landing page for a small-batch hot sauce brand: three drawn bottles stand on glowing embers beside a large headline and an order button."><br><b>Hot sauce landing page.</b> Drawn bottles over a live ember bed, with a pause control visible from the first frame.</td>
<td width="50%"><img src="docs/images/eclipse.jpg" alt="Scroll story of a total solar eclipse over the Nile at Luxor: the corona around a black Moon, a chapter card titled The corona, and a live readout of totality time left."><br><b>Cinematic scroll story.</b> Scroll drives eclipse day from noon glare to totality. With reduced motion, each chapter is one still.</td>
</tr>
<tr>
<td width="50%"><img src="docs/images/clinic.jpg" alt="Light front-desk dashboard for a physiotherapy clinic: today's appointments with status badges, late and waiting alerts, and check-in buttons."><br><b>Clinic dashboard (React).</b> Live status, check-in with undo, and keyboard focus that stays put after each check-in and undo.</td>
<td width="50%"><img src="docs/images/arabic-coffee.jpg" alt="Right-to-left Arabic landing page for a coffee subscription: a three.js coffee bag among floating beans, an Arabic headline and subscription facts."><br><b>Arabic right-to-left page with 3D.</b> A three.js coffee bag you can turn, mirrored layout and arrows, and Arabic type that keeps its letters joined.</td>
</tr>
</table>

## Install

Install it as a Claude Code plugin. This repository is its own marketplace:

```bash
claude plugin marketplace add AhmedAnbar/ui-motion-craft
claude plugin install ui-motion-craft@ui-motion-craft
```

Or run the same two steps inside Claude Code:

```
/plugin marketplace add AhmedAnbar/ui-motion-craft
/plugin install ui-motion-craft@ui-motion-craft
```

To update later, run `claude plugin marketplace update ui-motion-craft` and then `claude plugin update ui-motion-craft@ui-motion-craft`. Restart Claude Code afterwards.

You can also copy the folder into a skills directory instead:

```bash
# Claude Code (personal)
cp -r ui-motion-craft ~/.claude/skills/

# or per project
cp -r ui-motion-craft .claude/skills/
```

Use one method, not both: two copies of the same skill compete.

The skill triggers on requests to design, build, polish or animate a site, page, dashboard, component or 3D section.

## Does it help?

Each test brief was built twice by Claude Opus 5.5: once with the skill and once without it. Browser scripts then checked each page (contrast on rendered pixels, reduced motion, tap targets, layout animation, scroll hijacking), and separate grader agents made the judgement calls.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/benchmark-dark.svg">
  <img src="docs/images/benchmark-light.svg" alt="Bar chart of checks passed in round 5. With the skill: 100% on four tests and 95% on the portfolio, 99% on average. Without the skill: between 64% and 86%, 75% on average.">
</picture>

| Test | With the skill | Without |
|---|---|---|
| Hot sauce landing page | 14/14 | 9/14 |
| Clinic dashboard (React) | 18/18 | 15/18 |
| Arabic RTL page with 3D | 22/22 | 19/22 |
| Cinematic scroll story | 16/16 | 12/16 |
| Portfolio from own photos | 21/22 | 15/22 |
| **Average** | **99.1%** | **75.4%** |

- **Small sample:** one build per test (round 5, December 2026), so read the gap as a signal, not a guarantee.
- **Slower builds:** the skill renders, reviews and fixes its own work, so builds took about twice as long (47 minutes on average, against 24) for about 7% more tokens.

## What's inside

```
ui-motion-craft/
├── SKILL.md                      workflow: context → surface job → direction → tokens → build → motion → finish and review → verify
├── assets/tokens.css             starter tokens: fluid type, OKLCH colour, motion tiers, --motion and --dir switches
├── assets/review-prompt.md       the blind reviewer's prompt and scoring anchors
├── references/
│   ├── direction-and-anti-slop.md   choosing a direction; generic "tells" and what to do instead
│   ├── design-foundations.md        type, colour, space, hierarchy, states, forms, tokens
│   ├── motion-system.md             tiers, easing, springs, stagger, hover, RTL motion, reduced motion
│   ├── motion-recipes.md            browser-tested recipes (CSS/JS, React + Motion, GSAP)
│   ├── 3d-webgl.md                  when 3D is worth it, and how to ship it safely
│   ├── images.md                    when to use pictures, choosing a source (Codex, OpenAI API, free photos, SVG)
│   ├── accessibility.md             WCAG 2.2 criteria that matter for UI and motion
│   ├── performance.md               Core Web Vitals, frame budget, lazy-loading heavy runtimes
│   ├── platform-and-libraries.md    browser support + library notes (dated; re-check)
│   ├── finish-and-review.md         finish criteria by surface job; the cross-model review loop
│   └── review-checklist.md          render matrix and motion failure shapes
└── scripts/
    ├── audit_motion.py           static linter (Python 3.9+, stdlib only): python3 scripts/audit_motion.py <paths>
    ├── screenshot.mjs            desktop/phone tiles, load frames, click states, plus contrast, tap-target and overflow checks (needs Playwright)
    ├── review_round.py           one blind review round by another model's CLI (stdlib only; --self-test)
    ├── gen_image.py              detect image sources; one image via Codex or the OpenAI Image API (stdlib only; --self-test)
    └── free_photo.py             search and save openly licensed photos from Openverse, with credits (stdlib only; --self-test)
```

`docs/images/` holds the pictures in this README; the skill does not use them.

## Sourcing

Numbers in the references are labelled:
- **sourced:** taken from primary documentation;
- **judgment:** this skill's default;
- **observed practice:** measured on public, MIT-licensed showcase items.

The primary sources are:
- W3C / WCAG 2.2;
- MDN and web.dev;
- the Material Design 3 motion specification and token source;
- Apple Human Interface Guidelines and WWDC sessions;
- Nielsen Norman Group;
- IBM Carbon Design System;
- the documentation of Motion, GSAP, three.js and React Three Fiber.

Browser-support facts and library versions were verified on 2026-12-15 and live in one file, `references/platform-and-libraries.md`, so they are easy to re-check.

## Prior art and thanks

This skill was written from scratch. Studying these projects shaped its thinking, and they deserve credit:

- **Taste Skill** (MIT): the idea of tokenised motion and of varying design choices to avoid sameness.
- **Impeccable** (Apache-2.0): surface "modes", a quality floor, fresh-context review and motion verification by filmstrip.
- **UI UX Pro Max** (MIT): breadth of searchable design knowledge across stacks.
- **ThreeUI** free items (MIT): showcase items that disclose runtime, render passes, asset weight and frame rate.
  - It also has a model reduced-motion fallback that lands on the final frame.

No text, code or data was copied from these projects. Ideas are restated in this skill's own words.

## Licence

MIT. See [LICENSE](LICENSE).
