# ui-motion-craft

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
