# Images: when to use them and where they come from

Pictures are often what separates a finished page from a plain one: a real-looking place, product, dish or material carries the subject's world in a way that type and gradients can't. Pictures also bring the two biggest risks on a page, fake proof and heavy files. This file covers both, and how to choose where the pictures come from.

## Contents

1. Does the page need pictures?
2. A picture is never proof
3. Prompts that match the direction
4. Choosing the source: the owner's photos, Codex, the OpenAI Image API, free-licence photos, SVG drawn by you
5. Putting images on the page
6. Motion with images
7. Review and report

## 1. Does the page need pictures?

Use pictures when the subject is physical or atmospheric and the page would otherwise fake it with shapes: a place, food, a product in use, a material, a season, a mood. This is common on Persuade and Explore surfaces and rare on Operate and Read ones.

Don't make pictures for:
- **Icons.** Use one icon family.
- **Logos and wordmarks.** These are the owner's, and they are vector.
- **Screenshots of the product's own interface.** Charts, data and diagrams are better as HTML or SVG.
- **Anything with words in it.** Put the words in HTML instead: that text can be translated, read by a screen reader and scaled. Generated lettering is often garbled.
- **Small textures and grain.** CSS or SVG is lighter.

If the project already has the owner's photos, use them. Look in the project first, then ask about photos elsewhere on their computer (§4).

## 2. A picture is never proof

A generated picture may show *the kind of thing* the page is about, such as a bowl of ramen, a dune at dusk or hands shaping clay. It must not pose as the owner's own:
- people (staff, founders, doctors, customers);
- premises ("our clinic", "our roastery");
- products, as if this were the real item;
- results (before/after);
- endorsements (press, awards, certificates).

Visitors take those as evidence, and generating them is fabricating evidence. When the page needs one of those pictures:
- leave a clearly marked slot, or generate a neutral stand-in and mark it `data-placeholder="owner photo: <what to shoot>"`;
- write alt text that describes what is shown without claiming it is real;
- list it in the report as something the owner must replace.

The same holds for free-licence photos: a stock photo of a clinic is not the owner's clinic, and a stranger in a stock photo is not their customer.

**Real places.** Photos of the owner's own city or area are welcome, its famous landmarks included: they show where the business really is.
- **Take the location from the brief** and search free-licence photos there first, for example "<town> harbour" or "<city> old town". Use real photos for this, not generated lookalikes.
- **If the brief doesn't say where the owner is,** ask the user for the location, in the same question as the picture source (§4).
- **With no one to ask, or when no good local photo turns up,** use generic scenes where nothing pins down the place: a quay, a beach, a lane of houses.
- **Never show a different recognisable place,** such as another town's harbour or another city's famous street or landmark. Visitors who know it read it as the owner's location, and a label doesn't undo that.
- **A local street is still not the owner's building.** The premises rule above still applies.

Also never generate:
- real people's likenesses;
- real brands, logos or copyrighted characters;
- lookalikes of real, identifiable places presented as the owner's.

## 3. Prompts that match the direction

- **One shared style line for the whole set.** Reuse it word for word in every prompt. Cover:
  - the medium: photograph, illustration or 3D render;
  - the light;
  - the lens and angle;
  - the palette, in plain colour words close to the plan's colours;
  - texture or grain;
  - the mood.

  A shared line makes a set look like one shoot instead of five stock photos.
- **Then, per image:**
  - the subject;
  - the slot's aspect ratio;
  - where the page's text will sit, so that side stays calm (negative space);
  - a phone crop: keep the subject where a tall crop won't cut it.
- **Always add** "no text, no letters, no logos, no watermark".
- **On RTL pages,** any direction in the picture (a gaze, a road, motion) should follow the reading direction or stay neutral.
- **Make the anchor image first,** usually the hero. Check it, then pass it as a style reference for the others so the set stays consistent.
- **Look at every image before using it.** Common faults:
  - warped hands or faces;
  - extra objects;
  - fake lettering;
  - wrong cultural details, such as the wrong script on a sign or the wrong dress.

  Regenerate with one targeted change. After two retries, use the best version or drop that image.

Save each prompt in a small text file next to the work (for example `prompts/hero.txt`), so the set can be regenerated or extended later.

## 4. Choosing the source

### Ask once, before the first picture

When the plan's Imagery line needs pictures, find out what this machine offers:

```
python3 scripts/gen_image.py detect
```

It spends nothing. When `OPENAI_API_KEY` is set, it makes one free call that lists the image models the key can use; the key's value is never shown. Inside Codex, your built-in image tool is available whatever `detect`'s `ready` says: that field is about reaching Codex from Claude Code.

| Source | Available when | Cost | Gives |
|---|---|---|---|
| Codex's image tool | In Codex: built in. In Claude Code: `detect` says `ready` | The user's Codex plan | Generated photos or illustrations |
| OpenAI Image API | `openai_models` is not empty | Billed per image to that key | Generated images, with exact sizes |
| Free-licence photos (Openverse) | Network access | Free; credits required | Real photos of real things |
| SVG drawn by you | Always | Free, offline | Illustration, never a photo |

Then ask the user one question, before you find or generate any picture. It is part of the single question in SKILL.md step 1, which also asks for the motion level. The picture part covers three things:
1. **Their own photos.** Do they already have photos on their computer for this page? If so, which folder? Their own photos come first; the other sources only fill the gaps.
2. **The source for the gaps.**
   - List only the sources this machine offers, each with its cost.
   - Recommend one and say why. For example: a photographic direction points to a generator or real photos; a flat, graphic or editorial direction often suits SVG.
   - Mixing is fine, for example SVG patterns with a photographic hero.
3. **The location,** when the pictures may show places and the brief doesn't say where the owner is (§2).

Leave out any part the user or the brief has already answered.

Each source has its own cost, licence and look, so keep to the user's choice:
- **If the chosen source fails,** stop and ask again. Don't move to another source on your own.
- **When there is no one to ask** (a scheduled, headless or batch run), use only free sources: SVG drawn by you, or free-licence photos where a real photo is essential. Never use a billed source without a yes. Say in the report which source you used and why. Use photos already in the project (§1), but don't search the user's computer for others.

### The owner's own photos

- **Read only the folder the user named.** Look at each photo, then match photos to the plan's slots.
- **Use only pictures the user owns or may use.** A folder often also holds pictures saved from the web: other people's portraits, other photographers' work, stock, screenshots, small reposted files. Ask before using any that look like that. With no one to ask, leave them out. If file names or content show a picture was generated, say so in the report: whether a generated portrait of the user goes on the page is the user's call.
- **Check where each file came from, if the system recorded it.** Browsers and operating systems often note a download's source:
  - macOS: `mdls -raw -name kMDItemWhereFroms <file>`;
  - Windows: the `Zone.Identifier` stream (`Get-Content <file> -Stream Zone.Identifier` in PowerShell; read `HostUrl` and `ReferrerUrl`);
  - Linux: extended attributes such as `user.xdg.origin.url` (`getfattr -d <file>`).

  Embedded credits (EXIF `Artist` or `Copyright`, IPTC credit) and AI-made labels (C2PA Content Credentials) are hints too. Treat all of these as hints, not proof:
  - A web source, such as a social, stock or pin site, is a reason to ask, not to drop the file. People download their own uploads.
  - A missing record proves nothing either way. Copied, synced or edited files lose it.

  With no one to ask, leave out files whose source points away from the owner. Say what you found in the report.
- **Copy, never move or edit, the originals.** Put the copies in the project's image folder, then resize and convert them (§5).
- **Remove location and camera data from the copies.** Photos often carry GPS coordinates. `cwebp` drops it by default, and ImageMagick drops it with `-strip`. Check that the copies have none.
- **These photos may show the owner's own people, premises and products.** That is what they are for: §2's placeholder rule doesn't apply to them, and they need no credit line.
- **Fill only the gaps** with the chosen source, matching the owner's photos in light and palette.
- **Keep them on this machine.** Don't send an owner's photo to a generator (for example as a `--ref`) unless the user agrees: that uploads it to another company.

### Codex's image tool

**In Codex (this skill installed in Codex):**
- Use your own built-in image tool. The `imagegen` system skill describes it, including transparent backgrounds and reference images.
- Don't use MCP, app or connector generators: they are other services, with their own costs.
- Copy each chosen image into the project. Codex saves images under `$CODEX_HOME/generated_images/`. Copy the file to something like `assets/hero.png`; a page must never point into `$CODEX_HOME`.

**In Claude Code with the Codex plugin:**

```
python3 scripts/gen_image.py generate --prompt-file prompts/hero.txt --out assets/hero.png
python3 scripts/gen_image.py generate --prompt-file prompts/market.txt --out assets/market.png --ref assets/hero.png
```

- **`detect`** reports `ready: true` only when all three hold:
  - the Codex plugin is enabled in Claude Code;
  - the `codex` CLI is on PATH;
  - it is logged in.

  Otherwise `reason` says what is missing; usually the fix is to run `/codex:setup`.
- **Each `generate` is a fresh Codex session** that may use only Codex's built-in image tool. The user's Codex config, MCP servers and connectors are not loaded, so no paid or third-party generator can be reached.
- **On success it prints JSON** with the file path and its pixel size. Use the size for the `width` and `height` attributes.
- **One image can take a minute or more.** Run it in the foreground and wait for it.
- **Exit 3 means Codex ran but made no image.** Codex's reason is printed. Usually its session was not offered the image tool, for example because the account's plan does not include it. Which accounts and models get it is decided on Codex's side and changes over time. Ask the user to check their Codex plan.
  - Don't retry in a loop: the same answer holds for the whole session.
  - If the user knows a Codex model that makes images for them, pass it with `--model`.
- **Exit 2 means `--out` already exists.** Pick a new name such as `hero-v2.png`.

### The OpenAI Image API

```
python3 scripts/gen_image.py generate --via openai --prompt-file prompts/hero.txt --out assets/hero.webp --size 1536x1024
python3 scripts/gen_image.py generate --via openai --prompt-file prompts/market.txt --out assets/market.webp --ref assets/hero.webp
```

- **Every image is billed** to the key's account. Make the anchor image first and check it before making the rest, so a wrong style line costs one image, not ten.
- **The key stays in the environment.** The script reads `OPENAI_API_KEY` itself. Never print the key, write it into a file, or put it on a command line. A 401 means the key was refused: tell the user to check it.
- **The model** defaults to the newest `gpt-image` model the key can use, and the JSON output names it. Pass `--model` to choose another, for example a faster or cheaper variant from `detect`'s list.
- **`--size`** is `WIDTHxHEIGHT` or `auto`. The standard sizes are `1536x1024` (wide), `1024x1536` (tall) and `1024x1024`. Newer models also accept other sizes whose sides are divisible by 16. Pick the slot's aspect ratio.
- **The file format follows `--out`:** `.webp`, `.png` or `.jpg`. WebP is the lightest for the page, but the API still returns 1–2 MB files, so resize and compress them (§5).
- **A reference passes on more than style.** The new picture often keeps the reference's setting and props too. When a picture must differ, name what to leave out.
- `OPENAI_BASE_URL` is honoured, for an OpenAI-compatible gateway.
- Exit codes match the Codex route: 1 the API refused or failed, 2 bad usage or `--out` exists, 4 timeout.

### Free-licence photos (Openverse)

```
python3 scripts/free_photo.py search "lighthouse" --wide
python3 scripts/free_photo.py get <id> --out assets/hero-dunes.jpg
```

- **Only licences that allow commercial use and changes:** CC0, the public domain mark, CC BY and CC BY-SA. A page crops, resizes and converts its photos, so non-commercial and no-derivatives licences are left out.
- **Search simply.** Short, concrete words find more ("sand dunes", not "sand dunes at dusk, warm"). The shared style line still guides the choice: pick photos whose light and palette match each other.
- **The default asks for large images** and mostly returns full-size originals from Wikimedia Commons. `--photos-only` narrows to Openverse's "photograph" category, which often serves small copies; `--any-size` widens the search.
- **Look before you choose.** Each result has a thumbnail URL and a source page. `get` two or three candidates into a scratch folder, look at them, then `get` the one you want into the project.
- **Check the real size.** `get` reports the downloaded file's `width` and `height`; `source_size` is the original's. Some sources serve a smaller copy, so make sure the file is big enough for its slot.
- **`get` saves into the project** (never hotlink a photo) and adds its credit line to `CREDITS.md` in the same folder.
- **Show credits on the page** when `needs_credit` is true (CC BY, CC BY-SA). Put them in a short caption or a photo-credits line in the footer, linking to the source page and the licence. A CC BY-SA photo, including your crop of it, stays under CC BY-SA; say so in the report.
- **Licences are as the source recorded them.** Openverse does not verify them. List each photo's source page in the report so the owner can check before publishing.
- **Avoid identifiable people, logos and trademarks.** §2 applies: a stock photo is never the owner's own.
- **Openverse allows about 100 requests a minute and 1,000 a day without a key.** A few well-chosen searches are enough.

### SVG drawn by you

- **It suits illustration, not photographs.** Good uses:
  - flat, graphic, editorial or geometric directions;
  - scenes built from shapes, such as layered hills, a skyline or a product silhouette;
  - patterns, maps and decorative marks.

  An SVG imitating a photo looks fake: for a photographic subject, choose another source or leave a marked slot.
- **Write it by hand with a `viewBox`.** Take colours from the page's tokens through `currentColor` or CSS custom properties, so the art follows dark mode.
- **Keep each file under about 30 KB.** Inline it when it animates or uses the page's tokens; otherwise save it in `assets/`.
- **No words inside the art.** Put them in HTML (§1).
- **Accessibility:** `role="img"` with a `<title>` when the art carries meaning; `aria-hidden="true"` when it is decorative.
- **Group the layers you will animate,** and move them with transforms, following `motion-system.md`.
- **Render it and look at it** at phone and desktop widths before review round 1.
- Icons still come from one icon family (§1). This route is for scene art.

### With no picture source

- **Build the page without pictures,** using the direction's own means: type, colour, CSS or SVG shapes, canvas. Make it rich, not plain (`direction-and-anti-slop.md` §4).
- **Keep a marked slot only where a real photo is essential,** with `data-placeholder`.
- **Say so in the report:** which sources were missing, and how to add one (log in to Codex, set `OPENAI_API_KEY`, or allow network access for free-licence photos).

## 5. Putting images on the page

- **Where and what name.** Save files in the project's image folder (or `assets/`), with descriptive names such as `hero-dunes.png`. Never overwrite an existing asset; add `-v2`. Keep `CREDITS.md` next to any free-licence photos.
- **Weight.** Generated PNGs are often 1–2 MB.
  - Resize to the largest size shown, and convert to WebP or AVIF with a tool the project or machine already has: sharp, squoosh, `cwebp`, ImageMagick, or `sips` on macOS.
  - Aim for a hero under about 250 KB and other images under about 150 KB.
  - If no converter is available, say so in the report.
- **Stable layout.** Give every `<img>` `width` and `height` attributes (or an `aspect-ratio`), so nothing jumps while it loads.
- **Loading priority.** The hero gets `fetchpriority="high"` and is never lazy. Images below the fold get `loading="lazy" decoding="async"`.
- **`alt` text.** Say what the picture shows in context. Use `alt=""` for a purely decorative image.
- **"Single file" deliverables.**
  - Keep images in an `assets/` folder next to `index.html`, and tell the user to keep the folder together. Relative paths open fine from disk.
  - Embed images as base64 data URIs only when the user needs one self-contained file, and only after compressing them: base64 adds about a third to the size.
- **Dark mode.** Check each image on both themes, or swap sources with `<picture>` and `prefers-color-scheme`.

## 6. Motion with images

- **A still can carry the "alive at rest" moment:** a slow scale or pan, done with `transform` only, at 20 s or slower.
  - It pauses off-screen and under reduced motion.
  - If it runs longer than 5 s, it needs a quiet pause control (`motion-system.md` §10).
- **Layered scenes give real depth** for scroll parallax or a sticky story. Generate the background, subject and foreground separately, with transparent backgrounds for the cut-out layers.
- **Bake the look into the image** rather than animating `filter` on a large image every frame.

## 7. Review and report

- **Put the images in before review round 1,** so the screenshots include them. Regenerating or swapping an image after the last scored round is a design change that needs a fresh round (`finish-and-review.md` §5.5).
- **Report:**
  - each image file and its source: the owner's folder (with the original's name), Codex, the OpenAI API with its model, a free-licence photo with its credit and source page, or SVG drawn by you;
  - which images are placeholders for the owner's own photos;
  - any image you could not optimise.
