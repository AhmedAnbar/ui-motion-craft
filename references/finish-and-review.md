# Finish and review

How to take a page from "correct" to "finished", and how to have a different model score it in fresh sessions until it is good. Read it before calling any new visual work done (SKILL.md step 6).

Labels: *(sourced)* means a primary source in the list at the end; *(judgment)* means this skill's default.

Contents:
1. Why this step exists
2. Finish criteria by surface job
3. Concrete content without invented proof
4. Screenshots
5. The cross-model review loop
6. When no second model can run
7. What to report

---

## 1. Why this step exists

Two things go wrong at the end of a build.

- **Correct but plain.** A page can pass every accessibility and motion check and still look unfinished: flat surfaces, thin drawings, the same block repeated down the page, and no concrete reason to act. Avoiding generic looks by taking things away produces exactly this. The person who asked for the page judges it by how it looks and sells, not by its audit.
- **The builder grades its own work kindly.** You know what you meant, so you see the intention instead of the pixels. A reviewer who has never seen the page, and doesn't know who made it, sees what a visitor sees.

So this step has two parts: a finish pass you do yourself against §2, then an independent review loop (§5) that keeps going until a fresh reviewer scores the page highly.

---

## 2. Finish criteria by surface job

These are the self-check and also the reviewer's criteria (`assets/review-prompt.md` maps them to six scores: fit, first screen, finish, composition, content, phone). Read them through the surface job from SKILL.md step 1. What makes a landing page finished would make a work tool worse.

**Every job**
- **The brief's own words are visible.** List the adjectives and nouns the user used ("premium", "smooth", "for staff all day", "handmade") and point at where each one shows on screen. A word you can't point at is unfinished.
- **One level of finish throughout.** The last section gets the same care as the first screen. Uneven polish reads as a template with a nice hero.
- **Nothing reads as placeholder.** No grey boxes, lorem text, stray default styles, or misaligned edges.
- **Safety controls are present but quiet.** Pause controls, skip links and focus rings meet the floor and look like part of the design (`motion-system.md` §10).

**Persuade** (landing pages, launches, pricing)
- **The first screen makes the brand and the offer unmistakable.** It shows the thing itself (the product, the place, the output), in detail, not only a sentence about it.
- **The first screen is alive at rest.** With no input at all, something from the subject's world moves slowly: it drifts, rises or turns. A scene that only moves when touched or scrolled reads as a still image to most visitors *(judgment)*. Keep it inside the ambient rules (`motion-system.md` §10).
- **Depth and light.** Surfaces sit at different depths. Light comes from a consistent direction, and shadows agree with it. A flat field of colour behind everything is a missed opportunity, not restraint.
- **Material and detail at close range.** Texture, edges, labels and highlights drawn from the subject's own world. Drawings hold up when you zoom in.
- **Each section is composed for its content.** The same heading, paragraph and row block repeated down the page is the most common sign of an unfinished page *(judgment)*.
- **Concrete content.** What you get, what it costs or how to get it, how much, how long. See §3 for facts only the owner knows.
- **A closing action section** that is as designed as the hero, not a row of plain links.

**Operate** (dashboards, admin, app screens, forms)
- **The key information is visible without hunting:** the current state, what needs attention next, and the main action.
- **The layout uses the screen deliberately:** centred, or using the full width with a purpose. Not stranded against one edge with dead space on the other.
- **Live, useful detail:** the current time, counts, how long something has waited, who is responsible. These details turn a table into a tool.
- **Density and alignment are consistent.** Numbers align, rows have one rhythm, and status uses colour plus an icon plus words.
- **Narrow screens get a real layout,** such as stacked cards, not a clipped table.
- **Notes about the data stay quiet,** for example "sample data": a footnote, not a banner.

**Read** (docs, articles, help)
- A comfortable measure and leading, a clear heading hierarchy, and an obvious way to find your place and move on. Decoration only where it helps reading.

**Explore** (portfolios, showcases, 3D)
- Atmosphere and craft carry the page. Navigation and content stay findable, and the static fallback looks intentional.

---

## 3. Concrete content without invented proof

A persuasive page needs specifics, but some specifics are claims about the real world. Treat the two kinds differently.

- **Proof is never invented:** reviews, ratings, customer names or logos, sales figures, press quotes, awards. Use real, sourced ones or leave them out.
- **Facts about a real person or company come from their material.** Roles, clients, dates, places, team size, years of experience: each one traces to a line in the profile, brief or notes the user gave you. Labels, captions and section names count. If the layout wants a fact the material lacks, use a neutral label or ask; don't fill the gap with a plausible guess.
- **Owner facts get realistic placeholders:** price, sizes, shipping terms, dates, batch numbers, opening hours. Leaving them out makes the page weaker, and the owner will replace them anyway.
  - Design around a realistic value.
  - Mark each one in the markup, for example `data-placeholder="price"`.
  - List them in your report as "replace before launch".
- **Sample data in work tools** is labelled as sample, quietly.

---

## 4. Screenshots

Both the finish pass and the review loop work from screenshots of the rendered page, not from the code.

```
node scripts/screenshot.mjs <url | index.html | folder> --out <shots-dir>
```

- It writes these screenshots:
  - **Desktop:** viewport tiles from top to bottom (`desktop-N.png`).
  - **Phone:** viewport tiles (`mobile-N.png`).
  - **Load frames:** the first screen a few moments after load (`motion-N.png`).
- Add `--click "<selector>"` once per important state: an open drawer, menu or dialog, an error or a success message. It writes `state-N.png`. States and frames matter because stills hide everything that happens after a click.
- Use viewport tiles, not one tall full-page image. Image readers shrink tall images until detail is gone.
- It needs Playwright (`npm i -D playwright && npx playwright install chromium`). It also accepts `PLAYWRIGHT_MODULE` and `--browser`. If no browser can run, say so: neither the finish pass nor the review can be done properly without seeing the page.

Look at every screenshot yourself before sending anything to a reviewer. Fix what you can already see.

---

## 5. The cross-model review loop

A different model, in a brand-new session each time, scores the current design. You improve the page and send it to another fresh session. Repeat until a reviewer scores it highly.

### 5.1 Choose the reviewer

The reviewer should be a **different model from the one building the page**. Its taste and blind spots differ from yours, which is the point.

Check what is installed with `python3 scripts/review_round.py detect`. Being installed does not mean being logged in: a failed round reports why.

1. **A reviewer the user named** comes first.
2. **Otherwise, a different model from your own provider.** Screenshots then stay with the provider the user already uses. Examples:
   - the Claude Code CLI with another model alias (`--backend claude --model <alias>`; `claude --help` lists the aliases);
   - your host's subagent tool, if it lets you choose the model.
3. **Another vendor's CLI** (for example `--backend codex`) only if the user asked for one or agreed once. Sending screenshots there shares the design with that vendor.
   - Ask once per project, and say which vendor.
   - If a CLI's configured default model is rejected, ask the user which model to use. Don't guess model names.
4. **Any other CLI** works through `--backend command --command '<template>'`, with `{prompt_file}`, `{dir}` and `{images}` placeholders.

If two different reviewers are available, alternate between them across rounds, so one model's taste does not become the target.

If only your own model can run, tell the user. Use a fresh same-model session only with their agreement: pass `--allow-same-model` and label the result as same-model in your report.

### 5.2 One round

1. **Take fresh screenshots** of the current build into a shots folder that holds only the current images (§4).
2. **Write the brief file once,** at the start: the user's own words, plus any answers they gave you.
   - Leave out your plan, your design rationale and your opinion of the result. Those lead the reviewer toward your intent instead of what is on screen.
3. **Run one round:**

   ```
   python3 scripts/review_round.py run --backend <claude|codex|command> --model <reviewer> \
     --builder-model <your model, if known> --shots <shots-dir> --brief <brief-file> \
     --job <persuade|operate|read|explore> --out <log-dir>/round-N.json
   ```

   - The script copies the images into a new temporary folder outside the project. It starts a new reviewer session there with read-only access and nothing saved.
   - It sends the prompt from `assets/review-prompt.md` and checks that the reply holds valid scores.
   - It writes the scores, the strengths to keep, the fixes, the duration and whether the round passed.
   - Run it in the foreground and wait; a round takes a few minutes. If you background it and end your turn, some hosts never wake you when it finishes, and the loop stalls.
4. **Read the result** and act on it (§5.4).

If your host has a subagent tool and no CLI, you can run the same round by hand. Start a new subagent on a different model and give it `assets/review-prompt.md` filled in with the brief, the job and the image paths, and nothing else.

### 5.3 Keep every reviewer blind

Each round is judged fresh, so the score measures the page and not the story of its revisions.

- **A brand-new session every round.** Never send a second message to the session that scored the last round.
- **The reviewer sees only:**
  - the current screenshots;
  - the user's brief;
  - the screen's job.
- **The reviewer never sees:**
  - earlier scores or feedback;
  - earlier screenshots;
  - what you changed;
  - a round number;
  - any hint that this is a revision.
- **Name images neutrally** (`desktop-1.png`, not `after-fix-3.png`). The script renames anything else.
- **Keep your log** (§5.6) outside the shots folder.

### 5.4 Act on a review

Treat each fix as a hypothesis from a sharp but uninformed critic.

- **Apply the two or three highest-impact fixes** that fit the brief and the quality floor *(judgment)*. A round that changes everything at once can't be read.
- **Protect the `keep` list.** A revision that loses a named strength often scores lower overall.
- **Decline fixes that conflict with the brief or the floor,** and write down why. Examples:
  - removing a pause control or focus ring;
  - lowering contrast;
  - adding motion everywhere;
  - inventing testimonials or customer logos;
  - giving an Operate screen a hero banner.
- **Rerun the floor checks after every round:** the static audit, plus the render checks in SKILL.md step 7. A higher score never buys a broken floor.
- **Never resubmit an unchanged page** to fish for a better score.

### 5.5 When to stop

- **A round passes** when `overall` ≥ 8 and every criterion ≥ 7 *(judgment; the user can set other bars)*. Eight is the anchor for "a strong studio would ship it".
- **One passing round ends the loop.** A second confirming reviewer costs a full round, and in testing it disagreed by about a point, which kept loops running to the cap without improving the page *(judgment)*.
- **Cap the loop at 3 review calls** *(judgment)*. Most of the gain comes in the first two rounds. At the cap, stop and report the open fixes and the last scores. The user can ask for more rounds.
- **Don't ship unscored design changes.** After the last scored round, make only floor fixes (audit, contrast, focus, overflow). A visible design change needs a review call of its own, if one is left.
- **Stop at a plateau** too: two rounds in a row with no gain in `overall`. Reviewers disagree by about a point *(judgment)*, so don't chase one noisy number.

### 5.6 Keep a log for yourself

- **Keep a `review/` folder next to your work,** never inside the shots folder:
  - each round's result JSON;
  - a copy of that round's screenshots (`review/round-N/`);
  - one line per fix you applied or declined.
- **The user sees the progression,** and you can explain each change.
- **Record reviewer time separately.** Reviewer calls are not part of your own token count, so report how many calls ran and how long they took.

---

## 6. When no second model can run

If your host can't start another session or CLI, do the finish pass in §2 yourself, as strictly as a stranger would:
- take the screenshots;
- score the six criteria against the anchors in `assets/review-prompt.md`;
- fix the lowest scores.

Then tell the user that the independent review did not run, and why.

---

## 7. What to report

- **A table of rounds:** reviewer backend and model, `overall`, the lowest criterion, and pass or not.
- **The fixes you applied, and the ones you declined** with the reason.
- **Which providers saw screenshots.**
- **Placeholders to replace before launch** (§3).
- **What the screenshots could not show:** motion timing, other browsers, real devices.

---

## Sources

- W3C, WCAG 2.2 (2.2.2 Pause, Stop, Hide; 2.5.8 Target Size (Minimum); 1.4.11 Non-text Contrast). https://www.w3.org/TR/WCAG22/
