#!/usr/bin/env python3
"""Static audit for motion and accessibility mistakes in front-end code.

Usage:
    python3 audit_motion.py <files or dirs...> [--format text|json]
    python3 audit_motion.py --self-test

Reads .css .scss .html .htm .js .mjs .jsx .ts .tsx .vue .svelte. Directories are
walked recursively, skipping node_modules, dist, build, .git, .next, vendor and
*.min.* files. All scanned files form one "set": guards such as
prefers-reduced-motion count wherever they appear, so scan one project per run.

The rules are regex heuristics, not a parser. Each finding is a prompt to look,
and each rule documents its known false positives. Python 3.9+, stdlib only.
Exit status: 1 if any error-severity finding, else 0 (2 for usage errors).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from dataclasses import asdict, dataclass, field
from typing import Dict, Iterator, List, Optional, Sequence, Tuple

EXTS = {".css", ".scss", ".html", ".htm", ".js", ".mjs", ".jsx", ".ts", ".tsx", ".vue", ".svelte"}
SKIP_DIRS = {"node_modules", "dist", "build", ".git", ".next", "vendor"}
MARKUP_EXTS = {".html", ".htm", ".vue", ".svelte"}
JSX_EXTS = {".jsx", ".tsx"}

# ---------------------------------------------------------------- set-level signals
RM_GUARD = re.compile(r"prefers-?reduced-?motion|useReducedMotion|reducedMotion\s*=|MotionConfig"
                      r"|gsap\.matchMedia|matchMedia\([^)]*reduce", re.I)
PAUSE_GUARD = re.compile(r"animation-play-state|IntersectionObserver|visibilitychange|document\.hidden"
                         r"|\.pause\s*\(|useInView|aria-label\s*=\s*[\"'][^\"']*\b(?:pause|stop)\b"
                         r"|<button[^>]*>\s*(?:pause|stop)\b", re.I)
# Note: `direction` only counts when compared to 'rtl'/'ltr', so flex-direction never satisfies it.
RTL_GUARD = re.compile(r"--dir\b|:dir\(\s*rtl|\[dir\s*=\s*[\"']?rtl|\bdir\s*[!=]==?\s*[\"']rtl"
                       r"|\bdirection\s*[!=]==?\s*[\"'](?:rtl|ltr)|\bisRtl\b|\bisRTL\b")
RTL_LANG = re.compile(r"\bdir\s*=\s*[\"']?rtl\b|\blang\s*=\s*[\"']?(?:ar|he|fa|ur)\b")
JOINED_SIGNAL = re.compile(r"[֐-׿؀-ۿݐ-ݿࢠ-ࣿऀ-෿"
                           r"יִ-﷿ﹰ-﻿]|\bdir\s*=\s*[\"']?rtl\b"
                           r"|\blang\s*=\s*[\"']?(?:ar|he|fa|ur|hi)\b")
HOVER_GATE = re.compile(r"@media[^{]*\(\s*(?:any-)?hover\s*:\s*hover")
REVEAL_FALLBACK = re.compile(r"<noscript\b|@media[^{]*scripting\s*:\s*none|@starting-style", re.I)
INTERP_SIZE = re.compile(r"interpolate-size|calc-size\(")

# ---------------------------------------------------------------- shared patterns
STATE = re.compile(r":(?:hover|focus|focus-visible|focus-within|active|checked|target|popover-open|open)\b"
                   r"|\.(?:is|has)-[\w-]+|\.(?:open|active|show|shown|visible|in|current|selected)\b"
                   r"|\.[\w-]*animat[\w-]*|\.[\w-]+-(?:enter|leave|exit|appear)(?:-[a-z]+)?(?![\w-])"
                   r"|\[(?:aria-[\w-]+|data-state|open)", re.I)
# Physical and logical (RTL-aware) box properties: animating any of them re-runs layout every frame.
LAYOUT_PROP = re.compile(r"^(?:(?:min-|max-)?(?:width|height|inline-size|block-size)|top|left|right|bottom"
                         r"|inset(?:-[a-z-]+)?|font-size|margin(?:-[a-z-]+)?|padding(?:-[a-z-]+)?)$")
TRIVIAL_PROPS = {"color", "background-color", "border-color", "outline-color", "text-decoration-color",
                 "fill", "stroke", "opacity"}
TIMING_WORDS = {"ease", "ease-in", "ease-out", "ease-in-out", "linear", "step-start", "step-end",
                "allow-discrete", "normal"}
CSS_WIDE = {"inherit", "initial", "unset", "revert", "revert-layer"}
LOADER = re.compile(r"spin|loader|loading|progress|busy|skeleton", re.I)
MOTION_LIB = re.compile(r"from\s+[\"'](?:gsap|framer-motion|motion(?:/[\w-]+)?|animejs|@react-spring/[\w-]+)[\"']"
                        r"|require\(\s*[\"'](?:gsap|framer-motion|motion|animejs)[\"']"
                        r"|\bgsap\.(?:to|from|fromTo|timeline)\s*\(|<motion\.\w|\.animate\s*\(\s*[\[{]")
ZOOM_TARGET = re.compile(r"canvas|domElement|renderer|viewer|map|globe|stage|svg|\bgl\b", re.I)
ZOOM_BODY = re.compile(r"zoom|scale|ctrlKey|fov|dolly|camera", re.I)
SCROLL_DRIVE = re.compile(r"scrollTo\s*[(:]|scrollBy\s*\(|\.scroll(?:Top|Left)\s*[-+]?=(?!=)")
GLOBAL_TARGET = {"", "window", "document", "document.body", "document.documentElement", "globalThis", "self",
                 "body", "html", "document.scrollingElement"}
TEXT_ID = (r"(?:[\w$]+\.)*(?:text|str|string|word|title|label|heading|headline|caption|letters?|chars?|copy"
           r"|[\w$]*(?:Text|Str|String|Word|Title|Label|Heading|Headline|Caption|Letters?|Chars?|Copy"
           r"|textContent|innerText))")
SPLIT_CHARS = re.compile(r"\.split\(\s*(?:''|\"\"|``)\s*\)|\[\s*\.\.\.\s*" + TEXT_ID + r"\s*\]"
                         r"|(?<![\w$])Array\.from\(\s*" + TEXT_ID + r"\s*\)"
                         r"|\bSplit(?:Text|Type)\b[^;]{0,300}?\btypes?\s*:\s*[\"'][^\"']*\bchars\b")


@dataclass
class Finding:
    path: str
    line: int
    severity: str  # error | warn | info
    rule: str
    message: str
    fix: str


@dataclass
class Rule:
    """One CSS block: selector, enclosing preludes, own declarations (nested blocks blanked)."""
    sel: str
    ctx: Tuple[str, ...]
    body: str
    pos: int  # offset of body[0] in the source text

    @property
    def full(self) -> str:
        return " ".join([p for p in self.ctx if not p.startswith("@")] + [self.sel])

    def in_ctx(self, word: str) -> bool:
        return any(word in p for p in self.ctx)


@dataclass
class Source:
    """A file plus same-length views of it, so every offset maps to the original line."""
    path: str
    text: str
    clean: str = ""          # comments blanked
    css: str = ""            # only stylesheet / <style> text kept
    js: str = ""             # only script text kept
    noncss: str = ""         # clean minus CSS
    inline: List[Tuple[int, int]] = field(default_factory=list)  # style="" attribute values
    rules: List[Rule] = field(default_factory=list)

    def line(self, pos: int) -> int:
        return self.text.count("\n", 0, pos) + 1


# ---------------------------------------------------------------- text helpers
def _blank(s: str) -> str:
    return re.sub(r"[^\n]", " ", s)


def _keep(text: str, spans: Sequence[Tuple[int, int]]) -> str:
    """Return text with everything outside `spans` blanked (newlines kept)."""
    out, last = [], 0
    for a, b in sorted(spans):
        out += [_blank(text[last:a]), text[a:b]]
        last = b
    out.append(_blank(text[last:]))
    return "".join(out)


def strip_css_comments(s: str, scss: bool = False) -> str:
    s = re.sub(r"/\*.*?\*/", lambda m: _blank(m.group()), s, flags=re.S)
    if scss:  # `//` only at line start or after whitespace/;{} so url(http://...) survives
        s = re.sub(r"(?:(?<=^)|(?<=[\s;{}]))//[^\n]*", lambda m: _blank(m.group()), s, flags=re.M)
    return s


def strip_js_comments(s: str) -> str:
    """Blank // and /* */ comments; strings, template literals and regex literals are kept.

    shortcut: `${}` nesting inside template literals is not tracked, and a regex literal
    is guessed from the previous significant character; upgrade to a tokenizer if it misfires.
    """
    out: List[str] = []
    i, n, prev = 0, len(s), ""
    while i < n:
        c = s[i]
        if c in "\"'`":
            j = i + 1
            while j < n and s[j] != c and (c == "`" or s[j] != "\n"):
                j += 2 if s[j] == "\\" else 1
            out.append(s[i:j + 1]); prev, i = c, j + 1
            continue
        if c == "/" and i + 1 < n:
            if s[i + 1] == "/":
                j = s.find("\n", i)
                j = n if j < 0 else j
                out.append(" " * (j - i)); i = j
                continue
            if s[i + 1] == "*":
                j = s.find("*/", i + 2)
                j = n if j < 0 else j + 2
                out.append(_blank(s[i:j])); i = j
                continue
            if prev == "" or prev in "(,=:[!&|?{};+-*%<>~^":
                j, cls = i + 1, False
                while j < n and s[j] != "\n" and (cls or s[j] != "/"):
                    if s[j] == "\\":
                        j += 1
                    elif s[j] in "[]":
                        cls = s[j] == "["
                    j += 1
                out.append(s[i:j + 1]); prev, i = "/", j + 1
                continue
        out.append(c)
        if not c.isspace():
            prev = c
        i += 1
    return "".join(out)


def balanced(s: str, i: int, cap: int = 1500) -> str:
    """Return s[i:j+1] where s[i] opens a bracket and s[j] closes it (strings skipped, capped)."""
    depth, q, end = 0, "", min(len(s), i + cap)
    j = i
    while j < end:
        c = s[j]
        if q:
            if c == "\\":
                j += 1
            elif c == q:
                q = ""
        elif c in "\"'`":
            q = c
        elif c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
            if depth == 0:
                return s[i:j + 1]
        j += 1
    return s[i:end]


def split_top(value: str, sep: str = ",") -> List[str]:
    """Split on `sep` outside parentheses (keeps cubic-bezier(a, b, c, d) whole)."""
    parts, depth, cur = [], 0, []
    for c in value:
        depth += (c == "(") - (c == ")")
        if depth == 0 and (c == sep or (sep == " " and c.isspace())):
            parts.append("".join(cur)); cur = []
        else:
            cur.append(c)
    parts.append("".join(cur))
    return [p.strip() for p in parts if p.strip()]


def transition_props(prop: str, value: str) -> List[str]:
    """Property names a transition / transition-property declaration animates."""
    if value.strip().lower() in ("none", "0", "0s"):
        return []
    if prop == "transition-property":
        return [p.lower() for p in split_top(value)]
    props = []
    for seg in split_top(value):
        toks = split_top(seg, " ")
        names = [t.lower() for t in toks if re.match(r"^-?[a-z][\w-]*$", t, re.I) and t.lower() not in TIMING_WORDS]
        if names and names[0] not in CSS_WIDE:
            props.append(names[0])
        elif names or any(t.startswith(("var(", "$", "#{", "@")) for t in toks):
            props.append("unknown")  # var(), SCSS/Less variable or CSS-wide keyword: not provably `all`
        else:
            props.append("all")  # only durations/easings: the property defaults to all
    return props


def decls(rule: Rule) -> Iterator[Tuple[str, str, int]]:
    """Yield (property, value, absolute offset) for each declaration of a rule."""
    for m in re.finditer(r"(?<![\w-])(-?[a-zA-Z][\w-]*)\s*:\s*([^;]*)", rule.body):
        yield m.group(1).lower(), re.sub(r"\s*!\s*important\s*$", "", m.group(2).strip(), flags=re.I), \
            rule.pos + m.start()


def css_rules(css: str) -> List[Rule]:
    """Brace-depth walk of a CSS view. shortcut: braces inside CSS strings are not handled."""
    rules: List[Rule] = []
    stack: list = []  # [prelude, body_start, prelude_start, child_spans]
    last = 0
    for m in re.finditer(r"[{};]", css):
        ch, c = m.start(), m.group()
        if c == "{":
            stack.append([css[last:ch].strip(), ch + 1, last, []])
        elif c == "}" and stack:
            sel, start, pstart, kids = stack.pop()
            body = css[start:ch]
            for a, b in kids:
                body = body[:a - start] + _blank(body[a - start:b - start]) + body[b - start:]
            if stack:
                stack[-1][3].append((pstart, ch + 1))
            rules.append(Rule(sel, tuple(f[0] for f in stack), body, start))
        last = ch + 1
    return rules


def load(path: str, text: str) -> Source:
    """Split a file into comment-free CSS / JS / markup views."""
    ext = os.path.splitext(path)[1].lower()
    src = Source(path, text)
    css_spans: List[Tuple[int, int]] = []
    js_spans: List[Tuple[int, int]] = []
    if ext in (".css", ".scss"):
        src.clean = strip_css_comments(text, ext == ".scss")
        css_spans = [(0, len(text))]
    else:
        if ext in MARKUP_EXTS:
            clean = re.sub(r"<!--.*?-->", lambda m: _blank(m.group()), text, flags=re.S)
            for m in re.finditer(r"<script\b[^>]*>(.*?)</script\s*>", clean, re.S | re.I):
                js_spans.append(m.span(1))
                clean = clean[:m.start(1)] + strip_js_comments(m.group(1)) + clean[m.end(1):]
        else:  # plain JS/TS and JSX/TSX: the whole file is script
            clean = strip_js_comments(text)
            js_spans = [(0, len(text))]
        if ext in MARKUP_EXTS or ext in JSX_EXTS:
            for m in re.finditer(r"<style\b[^>]*>(.*?)</style\s*>", clean, re.S | re.I):
                css_spans.append(m.span(1))
                clean = clean[:m.start(1)] + strip_css_comments(m.group(1)) + clean[m.end(1):]
            src.inline = [m.span(1) if m.group(1) is not None else m.span(2) for m in
                          re.finditer(r"\sstyle\s*=\s*(?:\"([^\"]*)\"|'([^']*)')", clean)]
        src.clean = clean
    src.css = _keep(src.clean, css_spans)
    src.js = _keep(src.clean, js_spans) if js_spans else _blank(src.clean)
    src.noncss = _blank_spans(src.clean, css_spans)
    src.rules = css_rules(src.css) + [Rule("[style]", (), src.clean[a:b], a) for a, b in src.inline]
    return src


def _blank_spans(text: str, spans: Sequence[Tuple[int, int]]) -> str:
    for a, b in spans:
        text = text[:a] + _blank(text[a:b]) + text[b:]
    return text


# ---------------------------------------------------------------- the audit
def motion_segments(src: Source) -> Iterator[Tuple[int, str]]:
    """Yield (offset, text) of motion-library call arguments and Motion JSX props.

    Only these segments are searched for `x:`, `width:`, `repeat:` keys, because three.js and
    ordinary objects use the same keys. False positives: gsap.to(camera.position, {x}) is 3D,
    not UI motion.
    """
    js = src.js
    if re.search(r"\bgsap\b", js):
        for m in re.finditer(r"(?<!Array)\.\s*(?:to|from|fromTo)\s*\(", js):
            yield m.start(), balanced(js, m.end() - 1)
    if re.search(r"from\s+[\"'](?:framer-motion|motion(?:/[\w-]+)?)[\"']", js):
        for m in re.finditer(r"(?<![\w$.])animate\s*\(", js):
            yield m.start(), balanced(js, m.end() - 1)
    for m in re.finditer(r"\.animate\s*\(\s*[\[{]", js):  # Web Animations API / jQuery
        yield m.start(), balanced(js, js.index("(", m.start()))
    if re.search(r"<motion\.\w|from\s+[\"'](?:framer-motion|motion/react)[\"']", js):  # animate={{ x: 100 }}
        for m in re.finditer(r"\s(?:animate|initial|exit|transition|while[A-Z]\w*)\s*=\s*\{\{", js):
            yield m.start() + 1, balanced(js, m.end() - 1)


def audit(files: Sequence[Tuple[str, str]]) -> List[Finding]:
    """Run every rule over one set of (path, text) pairs and return the findings."""
    srcs = [load(p, t) for p, t in sorted(files)]
    every = "\n".join(s.clean for s in srcs)
    has = {k: bool(rx.search(every)) for k, rx in [
        ("rm", RM_GUARD), ("pause", PAUSE_GUARD), ("rtl", RTL_GUARD), ("rtl_lang", RTL_LANG),
        ("joined", JOINED_SIGNAL), ("hover_gate", HOVER_GATE), ("reveal_fb", REVEAL_FALLBACK),
        ("interp", INTERP_SIZE)]}
    out: List[Finding] = []

    def add(src: Source, pos: int, sev: str, rule: str, msg: str, fix: str) -> None:
        out.append(Finding(src.path, src.line(pos), sev, rule, msg, fix))

    motion_sites: List[Tuple[Source, int, bool]] = []  # (src, pos, trivial)
    static_wc: List[Tuple[Source, int]] = []
    rm_selectors = " ".join(r.full for s in srcs for r in s.rules
                            if any(re.search(r"prefers-reduced-motion\s*:\s*reduce", p) for p in r.ctx))

    # Every selector in the set, so a focus twin written as its own rule is found.
    norm = lambda sel: re.sub(r"\s+", " ", sel.strip())
    all_sels = {norm(p) for s in srcs for r in s.rules for p in r.full.split(",")}
    for src in srcs:
        hover_sites: List[int] = []
        nofocus_sites: List[int] = []
        seen_kf = set()
        for rule in src.rules:
            in_kf = rule.in_ctx("keyframes")
            if rule.sel.startswith("@") and "keyframes" in rule.sel:
                motion_sites.append((src, rule.pos, False))
            all_decls = list(decls(rule))
            animated = set()
            for prop, val, pos in all_decls:
                if prop in ("transition", "transition-property"):
                    props = transition_props(prop, val)
                    animated.update(props)
                    if props:
                        motion_sites.append((src, pos, all(p in TRIVIAL_PROPS for p in props)))
                    # Rule 1. Heuristic: `all` in transition / transition-property, or a shorthand with no
                    # property name. False positive: `transition: all 0s` (effectively none).
                    if "all" in props:
                        add(src, pos, "warn", "transition-all",
                            "transition on `all` also animates layout and paint properties that change later",
                            "List the properties: `transition: transform var(--dur-feedback) var(--ease-standard), "
                            "opacity var(--dur-feedback) var(--ease-standard)`.")
                    # Rule 2. Heuristic: exact layout property names in the transition list; width/height
                    # are allowed when the set opts into interpolate-size/calc-size(). False positive:
                    # a one-off, small-area height transition that was measured and is acceptable.
                    bad = [p for p in props if LAYOUT_PROP.match(p)
                           and not (has["interp"] and p in ("width", "height"))]
                    if bad:
                        add(src, pos, "warn", "layout-property-animation",
                            "transition animates layout property " + ", ".join(bad) + " (layout every frame)",
                            "Animate transform/opacity; use FLIP or View Transitions for moves, "
                            "grid-template-rows 0fr->1fr for height: auto.")
                elif prop in ("animation", "animation-name") and val.lower() != "none":
                    animated.add("animation")
                    motion_sites.append((src, pos, False))
                if prop in ("animation", "animation-iteration-count") and re.search(r"(?<![\w-])infinite(?![\w-])", val):
                    # Rule 5. Heuristic: `infinite` plus no pause signal anywhere in the set; loader and
                    # spinner names are skipped (they stop when the work ends). False positive: a pause
                    # mechanism named in a way the PAUSE_GUARD regex does not know.
                    if not has["pause"] and not LOADER.search(rule.full + " " + val):
                        add(src, pos, "warn", "infinite-without-pause",
                            "infinite animation and no pause path anywhere in the scanned set",
                            "Add a visible pause control (WCAG 2.2.2) and pause off-screen "
                            "(IntersectionObserver) and on visibilitychange.")
                if in_kf and LAYOUT_PROP.match(prop) and rule.ctx[-1] not in seen_kf:
                    seen_kf.add(rule.ctx[-1])
                    add(src, pos, "warn", "layout-property-animation",
                        rule.ctx[-1] + " animates layout property " + prop,
                        "Keyframe transform/opacity instead; animate size with scale or FLIP.")
            moving = in_kf or rule.in_ctx("@starting-style") or bool(STATE.search(rule.sel)) or bool(
                animated & {"transform", "translate", "all", "animation"})
            for prop, val, pos in all_decls:
                # Rule 6. Heuristic: non-zero x translation in a moving rule (keyframes, state selector,
                # or transitioned transform) and no RTL signal in the set; static centering
                # (translateX(-50%) outside keyframes) is skipped. False positive: direction-neutral
                # motion such as a horizontal error shake.
                xs = []
                if prop == "translate":
                    xs = split_top(val, " ")[:1]
                elif prop == "transform":
                    xs = [m.group(1) for m in re.finditer(r"translate(?:X|3d)?\(\s*([^,)]+(?:\([^)]*\))?[^,)]*)", val)]
                for x in xs:
                    x = x.strip()
                    centred = not in_kf and re.fullmatch(r"-?50%", x)
                    if moving and not centred and not re.fullmatch(r"[-+]?(?:0*\.?0+)(?:px|%|r?em|vw)?|none", x) \
                            and "--dir" not in x and not has["rtl"]:
                        add(src, pos, "warn" if has["rtl_lang"] else "info", "physical-direction-no-rtl",
                            "horizontal motion `" + prop + ": " + val[:40] + "` has no RTL counterpart in the set",
                            "Multiply the x offset by var(--dir) (:root:dir(rtl) { --dir: -1 }).")
                # Rule 8. False positive: a few long-lived layers (a sticky header) are fine.
                if prop == "will-change" and val.lower() != "auto" and not in_kf:
                    if any(p.strip() == "*" or p.strip().endswith(" *") or re.fullmatch(
                            r"html|body|:root|div|section|main|article|img|p|a|span|li|ul|button|svg", p.strip())
                           for p in rule.full.split(",")):
                        add(src, pos, "info", "will-change-static",
                            "will-change on a broad selector keeps a compositor layer for every match",
                            "Add will-change in a state class just before animating and remove it after.")
                    elif not STATE.search(rule.full):
                        static_wc.append((src, pos))
                # Rule 9. Heuristic: :hover rule changing transform with no (hover: hover) query in the
                # set; first site per file, with a count. False positive: a gate applied by a build
                # step or a framework (Tailwind v4 gates hover: variants itself).
                if prop in ("transform", "translate", "scale", "rotate") and ":hover" in rule.full \
                        and not has["hover_gate"]:
                    hover_sites.append(pos)
                # Rule 9b. A hover that moves something needs the same move on keyboard focus: in the same
                # selector list, or as a separate rule with :hover swapped for :focus-visible. False positive:
                # a twin written another way (:focus-within on a parent, a JS class).
                if prop in ("transform", "translate", "scale", "rotate") and ":hover" in rule.full:
                    parts = [norm(p) for p in rule.full.split(",") if ":hover" in p]
                    if parts and not re.search(r":focus(?:-visible|-within)?\b", rule.full) and not all(
                            p.replace(":hover", ":focus-visible") in all_sels or p.replace(":hover", ":focus") in all_sels
                            for p in parts):
                        nofocus_sites.append(pos)
                # Rule 10. False positive: classes that JS removes before first paint.
                if prop == "opacity" and re.fullmatch(r"(?:0+(?:\.0*)?|\.0+)%?\s*(?:!important)?", val) and not in_kf \
                        and not has["reveal_fb"] and "animation" not in animated:
                    names = [t for t in re.findall(r"[.#][\w-]+|\[[^\]]+\]", rule.full)
                             if re.search(r"reveal|fade|animat|hidden-until|appear|aos", t, re.I)]
                    sel_no_not = re.sub(r":not\([^)]*\)", "", rule.full)
                    if names and not STATE.search(sel_no_not) and not re.search(
                            r"\.(?:js|has-js|js-enabled|js-loaded|js-ready)(?![\w-])", rule.full) \
                            and not any(re.search(re.escape(n) + r"(?![\w-])", rm_selectors) for n in names):
                        add(src, pos, "warn", "opacity-zero-reveal-without-fallback",
                            "`" + rule.sel[:60] + "` starts at opacity: 0 and needs script to appear; "
                            "if JS fails it stays invisible",
                            "Hide only when JS runs (`.js " + names[0] + "`), add a <noscript> or "
                            "@media (scripting: none) override, or use @starting-style.")
        if hover_sites:
            add(src, hover_sites[0], "info", "hover-not-gated",
                "%d :hover transform rule(s) in this file and no @media (hover: hover) in the set; "
                "hover sticks after a tap on touch screens" % len(hover_sites),
                "Wrap hover motion in @media (hover: hover) and (pointer: fine).")
        if nofocus_sites:
            add(src, nofocus_sites[0], "info", "hover-no-focus-twin",
                "%d :hover rule(s) move something with no :focus-visible in the same selector; "
                "keyboard users never see that signal" % len(nofocus_sites),
                "Key both on the element that takes focus: `.btn:is(:hover, :focus-visible) .icon { … }`.")

        js = src.js
        for m in MOTION_LIB.finditer(js):
            motion_sites.append((src, m.start(), False))
        # Rule 1, markup and JS: Tailwind class and style objects / el.style assignments. False
        # positive: the class name inside a string that is not a class list (docs, test labels).
        for m in re.finditer(r"(?<![\w.-])transition-all(?![\w-])", src.noncss):
            add(src, m.start(), "warn", "transition-all", "Tailwind `transition-all` animates every property",
                "Use `transition-[transform,opacity]` or `transition-transform`.")
        for m in re.finditer(r"transition(?:Property)?[\"']?\s*[:=]\s*[\"'`]\s*all(?![\w-])", js):
            add(src, m.start(), "warn", "transition-all", "inline transition on `all`",
                "List the properties instead of `all`.")
        for pos, seg in motion_segments(src):
            m = re.search(r"(?<![\w$.\-])[\"']?(width|height|top|left)[\"']?\s*:", seg)
            if m:
                add(src, pos, "warn", "layout-property-animation",
                    "motion library animates `" + m.group(1) + "` (heuristic; layout every frame)",
                    "Animate x/y/scale, or use Motion `layout` / GSAP Flip for size changes.")
            if re.search(r"\brepeat\s*:\s*(?:-1|Infinity)\b|\biterations\s*:\s*Infinity\b", seg) \
                    and not has["pause"]:
                add(src, pos, "warn", "infinite-without-pause", "endless library animation and no pause path in the set",
                    "Pause it off-screen and on visibilitychange, and offer a visible pause control.")
            for x in re.finditer(r"(?<![\w$.])(?:x|xPercent)\s*:\s*([^,}\n]+)", seg):
                v = x.group(1)
                if not has["rtl"] and not re.fullmatch(r"\s*[\"']?-?0+(?:\.0+)?(?:px|%)?[\"']?\s*", v) \
                        and not re.search(r"dir|rtl", v, re.I):
                    add(src, pos, "warn" if has["rtl_lang"] else "info", "physical-direction-no-rtl",
                        "horizontal library motion `" + x.group(0).strip()[:40] + "` ignores writing direction",
                        "Multiply x by dir = getComputedStyle(document.documentElement).direction === 'rtl' ? -1 : 1.")
                    break
        # Rule 7. False positive: .split('') on non-text strings (hex colours, codes).
        for m in SPLIT_CHARS.finditer(js):
            add(src, m.start(), "warn" if has["joined"] else "info", "split-joined-script",
                "per-character split `" + m.group(0)[:40] + "`" + (
                    "; the set has Arabic/Hebrew/Indic text, where this breaks letter joins" if has["joined"]
                    else "; harmless for Latin text, breaks Arabic/Indic joins"),
                "Split by word or line with Intl.Segmenter(locale, {granularity: 'word'}), or reveal with clip-path.")
    out += scroll_hijack(srcs)

    # Rule 3. Heuristic: any transition/animation/keyframes or motion-library use, and no guard
    # string anywhere in the set; colour/opacity-only transitions drop to info. False positives:
    # a guard living in an unscanned file (a shared package), or a guard string in a test file.
    if motion_sites and not has["rm"]:
        trivial = all(t for _, _, t in motion_sites)
        src, pos, _ = next((x for x in motion_sites if not x[2]), motion_sites[0])
        add(src, pos, "info" if trivial else "error", "missing-reduced-motion",
            "only colour/opacity transitions and no reduced-motion handling; usually fine under reduce"
            if trivial else "motion found but nothing in the scanned set handles prefers-reduced-motion",
            "Add @media (prefers-reduced-motion: reduce) { :root { --motion: 0 } } and multiply distances "
            "by var(--motion); in JS use matchMedia, MotionConfig reducedMotion=\"user\" or gsap.matchMedia().")
    if len(static_wc) > 3:
        src, pos = static_wc[0]
        add(src, pos, "info", "will-change-static",
            "%d will-change declarations on non-state selectors (each holds a layer permanently)" % len(static_wc),
            "Keep will-change for elements about to animate; set it in a state class or from JS.")
    uniq = {(f.path, f.line, f.rule, f.message): f for f in out}
    return sorted(uniq.values(), key=lambda f: (f.path, f.line, f.rule))


def scroll_hijack(srcs: List[Source]) -> List[Finding]:
    """Rule 4: wheel/touchmove listeners that cancel or drive scrolling.

    Heuristic: a listener on an element whose name or handler suggests zoom (canvas, map,
    camera, scale) is downgraded to warn, because zoom surfaces legitimately cancel the wheel.
    Known false positive: a custom scroller inside an element named like a canvas.
    """
    out: List[Finding] = []
    alljs = "\n".join(s.js for s in srcs)
    driven = False  # a non-zoom wheel listener exists
    for src in srcs:
        js = src.js
        # Patterns here start with a literal: blanked views hold long space runs, and a leading
        # `\s*` or optional group makes the regex quadratic on them.
        for m in re.finditer(r"addEventListener\(\s*[\"'](wheel|mousewheel|DOMMouseScroll|touchmove)[\"']\s*,\s*", js):
            t = re.search(r"([\w$][\w$.]*)\s*\.\s*$", js[max(0, m.start() - 120):m.start()])
            target = t.group(1) if t else ""
            call = balanced(js, m.start() + len("addEventListener"), cap=20000)
            body = call
            ref = re.compile(r"(?:this\.)?([\w$]+)\s*[,)]").match(js, m.end())
            if ref:  # a named handler: find its definition anywhere in the set
                name = re.escape(ref.group(1))
                d = re.search(r"function\s+" + name + r"\s*\([^)]*\)\s*\{|\b" + name
                              + r"\s*[:=]\s*(?:async\s*)?(?:function\b[^{]*|\([^)]*\)\s*=>\s*|[\w$]+\s*=>\s*)\{"
                              r"|^[ \t]*" + name + r"\s*\([^)]*\)\s*\{", alljs, re.M)
                body = call + (balanced(alljs, d.end() - 1, cap=20000) if d else "")
            prevent = re.search(r"preventDefault\s*\(", body)
            passive_false = m.group(1) != "touchmove" and re.search(r"passive\s*:\s*false", call)
            drives = SCROLL_DRIVE.search(body)
            zoom = not drives and (target not in GLOBAL_TARGET and bool(ZOOM_TARGET.search(target))
                                   or bool(ZOOM_BODY.search(body)))
            if not zoom and m.group(1) != "touchmove":
                driven = True
            why = []
            if prevent:
                why.append("calls preventDefault()")
            if passive_false:
                why.append("registers with {passive: false}")
            if drives:
                why.append("drives scroll position from the wheel")
            if why:
                out.append(Finding(src.path, src.line(m.start(1)), "warn" if zoom else "error", "scroll-hijack",
                                 "`" + m.group(1) + "` listener on " + (target or "window") + " " + " and ".join(why)
                                 + ("; fine only if this is a zoom surface (canvas/map)" if zoom else ""),
                                 "Keep scroll native: read scroll position (scroll-driven animations, "
                                 "IntersectionObserver, passive listeners) and pin with position: sticky."))
    if driven:
        for src in srcs:
            hits = [pos for r in src.rules if re.search(r"(?:^|,)\s*(?:html|body|:root)\s*(?:,|$)", r.sel)
                    for prop, val, pos in decls(r) if prop in ("overflow", "overflow-y") and val.startswith("hidden")]
            for pos in hits[:1]:
                out.append(Finding(src.path, src.line(pos), "error", "scroll-hijack",
                                   "html/body overflow is hidden while a wheel listener runs: scrolling is replaced "
                                   "by script", "Let the document scroll natively; drive effects from scroll "
                                   "position, not wheel deltas."))
    return out


# ---------------------------------------------------------------- CLI
def collect(paths: Sequence[str]) -> List[str]:
    """Expand files and directories into the list of files to scan."""
    found: List[str] = []
    for p in paths:
        if os.path.isdir(p):
            for root, dirs, names in os.walk(p):
                dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
                found += [os.path.join(root, n) for n in sorted(names)
                          if os.path.splitext(n)[1].lower() in EXTS and ".min." not in n]
        elif os.path.isfile(p):
            if os.path.splitext(p)[1].lower() in EXTS:
                found.append(p)
            else:
                print("audit_motion: skipping unsupported file " + p, file=sys.stderr)
        else:
            print("audit_motion: no such file or directory: " + p, file=sys.stderr)
            raise SystemExit(2)
    return found


def summary(findings: Sequence[Finding]) -> Dict[str, int]:
    return {sev: sum(f.severity == sev for f in findings) for sev in ("error", "warn", "info")}


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Static audit for motion and accessibility mistakes.")
    ap.add_argument("paths", nargs="*", help="files or directories to scan (one project per run)")
    ap.add_argument("--format", choices=("text", "json"), default="text")
    ap.add_argument("--self-test", action="store_true", help="run the embedded fixtures")
    args = ap.parse_args(argv)
    if args.self_test:
        return self_test()
    if not args.paths:
        ap.error("give at least one file or directory, or --self-test")
    files = collect(args.paths)
    sources = []
    for path in files:
        with open(path, encoding="utf-8", errors="replace") as fh:
            sources.append((path, fh.read()))
    findings = audit(sources)
    counts = summary(findings)
    if args.format == "json":
        print(json.dumps({"findings": [asdict(f) for f in findings],
                          "summary": dict(counts, files=len(files))}, indent=2, ensure_ascii=False))
    else:
        for f in findings:
            print("%s:%d: %s: %s: %s\n    fix: %s" % (f.path, f.line, f.severity, f.rule, f.message, f.fix))
        print("audit_motion: %d error(s), %d warning(s), %d info in %d file(s)"
              % (counts["error"], counts["warn"], counts["info"], len(files)))
    return 1 if counts["error"] else 0


# ---------------------------------------------------------------- self-test
RM = "@media (prefers-reduced-motion: reduce) { :root { --motion: 0; } }\n"

GOOD_HTML = """<!doctype html>
<html lang="ar" dir="rtl">
<head>
<style>
/* transition: all 1s; will-change: transform; addEventListener('wheel') */
:root { --motion: 1; --dir: 1; }
:root:dir(rtl) { --dir: -1; }
@media (prefers-reduced-motion: reduce) { :root { --motion: 0; } }
.hero { background: url(http://example.com/hero.png); }
.card { transition: transform var(--dur-feedback) var(--ease-standard),
                    opacity var(--dur-feedback) var(--ease-standard); }
@media (hover: hover) and (pointer: fine) {
  .card:is(:hover, :focus-visible) { transform: translateY(calc(var(--motion) * -2px)); }
}
.step { translate: calc(var(--dir) * var(--motion) * 24px) 0;
        transition: translate var(--dur-state) var(--ease-enter); }
.step.is-current { translate: 0 0; }
.toast { position: fixed; left: 50%; transform: translateX(-50%); }
.panel { display: grid; grid-template-rows: 0fr;
         transition: grid-template-rows var(--dur-state) var(--ease-standard); }
.panel.is-open { grid-template-rows: 1fr; }
.ticker { animation: drift 40s linear infinite; }
.ticker.is-paused { animation-play-state: paused; }
@keyframes drift { to { translate: calc(var(--dir) * -100%) 0; } }
.reveal { opacity: 0; transition: opacity var(--dur-state) var(--ease-enter); }
.reveal.is-visible { opacity: 1; }
.btn.is-animating { will-change: transform; }
</style>
</head>
<body>
<noscript><style>.reveal { opacity: 1; }</style></noscript>
<h1 class="reveal">مرحبا بالعالم</h1>
<button type="button" aria-label="Pause the ticker">II</button>
<script src="app.js"></script>
</body>
</html>
"""

GOOD_JS = """// window.addEventListener('wheel', (e) => e.preventDefault(), { passive: false });
import { animate } from 'motion';
const home = 'http://example.com/#/path'; /* block comment: transition: all */
const slashes = /\\/\\/+/g;
const rm = matchMedia('(prefers-reduced-motion: reduce)');
const dir = getComputedStyle(document.documentElement).direction === 'rtl' ? -1 : 1;
const words = [...new Intl.Segmenter('ar', { granularity: 'word' }).segment(heading.textContent)];
animate('.sheet', { x: 24 * dir, opacity: 1 }, { duration: rm.matches ? 0 : 0.3 });
window.addEventListener('wheel', () => { progress = window.scrollY; }, { passive: true });
const io = new IntersectionObserver((entries) => entries.forEach((e) => e.target.classList.toggle('is-visible')));
"""

# Look-alikes taken from real three.js projects: none of these may be flagged, even with no guards.
LOOKALIKE_HTML = """<html lang="ar"><body><p>نص عربي</p>
<style>
.card { position: fixed; left: 50%; transform: translateX(-50%); display: flex; flex-direction: column;
        line-height: 1.5; border-left: 1px solid; }
.menu { transition: none; }
html, body { overflow: hidden; }
.x { background: url(http://example.com/a.png); }
</style>
<script>
const parts = [...r, r[0]], items = [...document.querySelectorAll('li')], ctx = [...context];
const buf = Uint8Array.from(atob(b), (c) => c.charCodeAt(0));
const w = s.split(' '), v = s.split(/\\s+/);
const mesh = { position: { x: 1, y: 2 }, width: 3, opacity: 0, repeat: -1 };
canvas.addEventListener('wheel', onZoom, { passive: true });
function onZoom(e) { camera.zoom *= 1.1; }
</script></body></html>
"""

FIXTURES: List[Tuple[str, Dict[str, str], set]] = [
    ("good", {"index.html": GOOD_HTML, "app.js": GOOD_JS}, set()),
    ("lookalikes", {"index.html": LOOKALIKE_HTML}, set()),
    ("transition-all css", {"a.css": RM + ".a { transition: all .2s; }"}, {("transition-all", "warn")}),
    ("transition-all tailwind", {"a.html": '<div class="p-4 md:transition-all">x</div>'},
     {("transition-all", "warn")}),
    ("layout transition", {"a.css": RM + ".a { transition: width .3s, opacity .3s; }"},
     {("layout-property-animation", "warn")}),
    ("layout keyframes", {"a.css": RM + "@keyframes grow { from { height: 0 } to { height: 8rem } }\n"
                                        ".a { animation: grow .3s; }"}, {("layout-property-animation", "warn")}),
    ("layout logical transition", {"a.css": RM + ".a { transition: inline-size .3s, opacity .3s; }"},
     {("layout-property-animation", "warn")}),
    ("layout logical keyframes", {"a.css": RM + "@keyframes slide { from { inset-inline-start: 0 } "
                                                "to { inset-inline-start: 4rem } }\n.a { animation: slide .3s; }"},
     {("layout-property-animation", "warn")}),
    ("layout gsap", {"a.js": "gsap.matchMedia();\ngsap.to('.bar', { width: 240, duration: 0.3 });"},
     {("layout-property-animation", "warn")}),
    ("reduced-motion missing", {"a.css": ".a { transition: transform .2s; }"},
     {("missing-reduced-motion", "error")}),
    ("reduced-motion trivial", {"a.css": ".a { transition: color .2s, background-color .2s; }"},
     {("missing-reduced-motion", "info")}),
    ("hijack preventDefault", {"a.js": "window.addEventListener('wheel', (e) => { e.preventDefault(); },"
                                       " { passive: false });"}, {("scroll-hijack", "error")}),
    ("hijack overflow", {"a.css": "html, body { overflow: hidden; }",
                         "a.js": "window.addEventListener('wheel', onWheel);\n"
                                 "function onWheel(e) { target += e.deltaY; }"}, {("scroll-hijack", "error")}),
    ("hijack scrollTo", {"a.js": "document.addEventListener('wheel', function (e) {\n"
                                 "  window.scrollTo(0, next(e.deltaY));\n});"}, {("scroll-hijack", "error")}),
    ("hijack zoom canvas", {"a.js": "renderer.domElement.addEventListener('wheel', (e) => {\n"
                                    "  e.preventDefault(); zoom(e.deltaY);\n}, { passive: false });"},
     {("scroll-hijack", "warn")}),
    ("infinite css", {"a.css": RM + ".badge { animation: float 3s ease-in-out infinite; }\n"
                                    "@keyframes float { 50% { translate: 0 -4px; } }"},
     {("infinite-without-pause", "warn")}),
    ("infinite gsap", {"a.js": "gsap.matchMedia();\ngsap.to('.dot', { rotation: 360, repeat: -1 });"},
     {("infinite-without-pause", "warn")}),
    ("physical rtl page", {"a.html": '<html lang="ar"><style>' + RM + ".drawer { transform: translateX(100%);"
                                     " transition: transform .3s; }</style></html>"},
     {("physical-direction-no-rtl", "warn")}),
    ("physical css", {"a.css": RM + ".drawer { transform: translateX(100%); transition: transform .3s; }"},
     {("physical-direction-no-rtl", "info")}),
    ("physical motion", {"a.js": "import { animate } from 'motion';\n"
                                 "const rm = matchMedia('(prefers-reduced-motion: reduce)');\n"
                                 "animate('.sheet', { x: 120 });"}, {("physical-direction-no-rtl", "info")}),
    ("physical jsx", {"a.jsx": "<MotionConfig reducedMotion=\"user\">"
                               "<motion.div animate={{ x: 80 }} /></MotionConfig>"},
     {("physical-direction-no-rtl", "info")}),
    ("split arabic", {"a.html": '<p lang="ar">مرحبا</p><script>const chars = title.split("");</script>'},
     {("split-joined-script", "warn")}),
    ("split latin", {"a.js": "const letters = [...headlineText].map(wrap);"}, {("split-joined-script", "info")}),
    ("split SplitText", {"a.js": "SplitText.create('.h1', { type: 'words, chars' });"},
     {("split-joined-script", "info")}),
    ("will-change broad", {"a.css": "* { will-change: transform; }"}, {("will-change-static", "info")}),
    ("will-change count", {"a.css": ".a { will-change: transform } .b { will-change: opacity }\n"
                                    ".c { will-change: transform } .d { will-change: transform }"},
     {("will-change-static", "info")}),
    ("hover ungated", {"a.css": RM + ".card { transition: transform .2s; }\n.card:hover { transform: scale(1.02); }"},
     {("hover-not-gated", "info"), ("hover-no-focus-twin", "info")}),
    ("hover child no focus", {"a.css": RM + "@media (hover: hover) { .btn:hover .icon { translate: 0 2px; } }"},
     {("hover-no-focus-twin", "info")}),
    ("hover child with focus", {"a.css": RM + "@media (hover: hover) { .btn:is(:hover, :focus-visible) .icon "
                                            "{ translate: 0 2px; } }"}, set()),
    ("hover child separate twin", {"a.css": RM + "@media (hover: hover) { .btn:hover .icon { translate: 0 2px; } }\n"
                                               ".btn:focus-visible .icon { translate: 0 2px; }"}, set()),
    ("reveal no fallback", {"a.css": RM + ".fade-in { opacity: 0; transition: opacity .3s; }\n"
                                          ".fade-in.is-visible { opacity: 1; }"},
     {("opacity-zero-reveal-without-fallback", "warn")}),
    ("transition unknowns", {"a.scss": RM + ".a { transition: var(--card-transition); }\n.b { transition: inherit; }\n"
                                          ".c { transition: $t; }"}, set()),
    ("none !important", {"a.css": ".a { transition: none !important; animation: none !important; }"}, set()),
    ("infinite motion jsx", {"a.js": "import { motion, MotionConfig } from 'motion/react';\n"
                                     "<MotionConfig reducedMotion=\"user\"><motion.div animate={{ rotate: 360 }}\n"
                                     "  transition={{ repeat: Infinity, duration: 2 }} /></MotionConfig>"},
     {("infinite-without-pause", "warn")}),
    ("marquee keyframes", {"a.css": RM + ".ticker { animation: m 20s linear infinite; }\n"
                                        ".ticker:hover { animation-play-state: paused; }\n"
                                        "@keyframes m { to { transform: translateX(-50%); } }"},
     {("physical-direction-no-rtl", "info")}),
    ("reveal reduce override", {"a.css": ".fade-in { opacity: 0; transition: opacity .3s; }\n"
                                         "@media (prefers-reduced-motion: reduce) { .fade-in { opacity: 1; } }"}, set()),
    ("reveal no-preference", {"a.css": RM + "@media (prefers-reduced-motion: no-preference) {\n"
                                            "  .reveal { opacity: 0; transition: opacity .3s; } }"},
     {("opacity-zero-reveal-without-fallback", "warn")}),
]


def self_test() -> int:
    """Run every fixture; a fixture passes when its (rule, severity) set matches exactly."""
    failed = 0
    for name, files, expected in FIXTURES:
        got = audit(list(files.items()))
        ok = {(f.rule, f.severity) for f in got} == expected
        failed += not ok
        print(("PASS " if ok else "FAIL ") + name)
        if not ok:
            print("     expected %s" % sorted(expected))
            for f in got:
                print("     got %s:%d %s %s: %s" % (f.path, f.line, f.severity, f.rule, f.message))
    print("self-test: %d/%d passed" % (len(FIXTURES) - failed, len(FIXTURES)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
