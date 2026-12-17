#!/usr/bin/env python3
"""One blind review round: a fresh reviewer session scores the current screenshots.

Every call starts a brand-new reviewer session in a new temporary folder that holds only
the current screenshots. The reviewer gets the brief, the screen's job and the images:
never earlier scores, earlier screenshots, change notes or a round number.

Usage:
  review_round.py detect
  review_round.py run --backend claude|codex|command --shots DIR --brief FILE --job JOB --out FILE
                      [--model NAME] [--builder-model NAME] [--allow-same-model]
                      [--command TEMPLATE] [--pass-overall 8] [--pass-min 7] [--timeout 600]
  review_round.py --self-test

Backends (the reviewer should be a different model from the one that built the page):
  claude   Claude Code CLI in print mode, read-only, no user hooks or MCP, nothing saved.
  codex    Codex CLI exec, read-only sandbox, ephemeral, images attached.
  command  Any other CLI. TEMPLATE may use {prompt_file}, {dir} and {images}; its stdout is the reply.
           Example: --command 'mycli --image-dir {dir} < {prompt_file}'

JOB is one of persuade, operate, read, explore (see references/finish-and-review.md).
Exit codes: 0 scored (see "pass" in the output), 1 reviewer failed or returned bad JSON,
2 bad usage, 4 reviewer timed out. Standard library only.
"""
import argparse, json, os, re, shlex, shutil, subprocess, sys, tempfile, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROMPT_TEMPLATE = HERE.parent / "assets" / "review-prompt.md"
CRITERIA = ["fit", "first_screen", "finish", "composition", "content", "phone"]
IMAGE_EXT = {".png", ".jpg", ".jpeg", ".webp"}
NEUTRAL = re.compile(r"^(desktop|mobile|motion|state)-\d+\.(png|jpe?g|webp)$")
JOB_NOTES = {
    "persuade": "Persuade: a page that must make a visitor want this and act. The first screen should make the brand "
                "and the offer unmistakable and worth stopping for. Content should be concrete: what you get, how to "
                "get it, and why to believe it.",
    "operate": "Operate: a tool people use for hours. Judge speed and clarity, not drama. The key information and "
               "the main action should be visible without hunting, dense where the work happens, and consistent. "
               "Decoration that slows the task counts against it.",
    "read": "Read: long-form reading. Judge typography, line length, calm hierarchy and how easy it is to find your "
            "place. Visual drama counts only if it helps reading.",
    "explore": "Explore: a showcase people come to experience. Atmosphere and craft matter most, but it must still "
               "be navigable and its content findable.",
}


def fail(msg, code=1):
    print(f"review_round: {msg}", file=sys.stderr)
    sys.exit(code)


# ---------- staging: a fresh folder with only the current images ----------
def stage(shots: Path) -> tuple[Path, list[Path]]:
    imgs = sorted(p for p in shots.iterdir() if p.is_file() and p.suffix.lower() in IMAGE_EXT)
    if not imgs:
        fail(f"no images in {shots}", 2)
    d = Path(tempfile.mkdtemp(prefix="ui-review-"))
    out, n = [], 0
    for p in imgs:
        if NEUTRAL.match(p.name):
            name = p.name
        else:  # names like "after-v3.png" could leak history; replace them
            n += 1
            name = f"image-{n}{p.suffix.lower()}"
        shutil.copy2(p, d / name)
        out.append(d / name)
    return d, out


def build_prompt(brief: str, job: str, images: list[Path]) -> str:
    t = PROMPT_TEMPLATE.read_text(encoding="utf-8")
    listing = "\n".join(f"- {p}" for p in images)
    return t.replace("{brief}", brief.strip()).replace("{job_note}", JOB_NOTES[job]).replace("{images}", listing)


# ---------- reply parsing ----------
def extract_json(text: str) -> dict:
    fenced = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.S)
    candidates = [fenced.group(1)] if fenced else []
    i, j = text.find("{"), text.rfind("}")
    if i != -1 and j > i:
        candidates.append(text[i:j + 1])
    for c in candidates:
        try:
            return json.loads(c)
        except json.JSONDecodeError:
            continue
    raise ValueError("no JSON object in the reply")


def validate(d: dict) -> dict:
    s = d.get("scores")
    if not isinstance(s, dict) or set(CRITERIA) - set(s):
        raise ValueError(f"scores must contain {CRITERIA}")
    for k in CRITERIA + ["overall"]:
        v = d.get("overall") if k == "overall" else s[k]
        if not isinstance(v, (int, float)) or not 1 <= v <= 10:
            raise ValueError(f"{k} must be a number from 1 to 10, got {v!r}")
    if not isinstance(d.get("fixes"), list) or not d["fixes"]:
        raise ValueError("fixes must be a non-empty list")
    if not isinstance(d.get("keep"), list):
        raise ValueError("keep must be a list")
    return d


def verdict(d: dict, pass_overall: float, pass_min: float) -> bool:
    return d["overall"] >= pass_overall and min(d["scores"][k] for k in CRITERIA) >= pass_min


# ---------- backends ----------
def run_backend(args, d: Path, images: list[Path], prompt: str) -> str:
    env = {**os.environ}
    if args.backend == "claude":
        cmd = ["claude", "-p", "--setting-sources", "", "--strict-mcp-config", "--no-session-persistence",
               "--allowedTools", "Read", "--output-format", "json"]
        if args.model:
            cmd += ["--model", args.model]
        cmd.append(prompt)
        r = subprocess.run(cmd, cwd=d, stdin=subprocess.DEVNULL, capture_output=True, text=True,
                           timeout=args.timeout, env=env)
        try:
            env_out = json.loads(r.stdout)
        except json.JSONDecodeError:
            raise RuntimeError(f"claude exited {r.returncode}: {(r.stderr or r.stdout)[-600:]}")
        if env_out.get("is_error"):
            raise RuntimeError(f"claude reported an error: {str(env_out.get('result'))[:400]}")
        return env_out.get("result") or ""
    if args.backend == "codex":
        reply = Path(tempfile.mkstemp(prefix="ui-review-reply-", suffix=".txt")[1])
        try:
            cmd = ["codex", "exec", "--ignore-user-config", "--disable", "apps", "-s", "read-only", "--skip-git-repo-check", "--ephemeral", "-C", str(d),
                   "-o", str(reply)]
            if args.model:
                cmd += ["-m", args.model]
            for p in images:
                cmd += ["--image", str(p)]
            cmd += ["--", prompt]  # --image takes several values; without "--" it swallows the prompt
            r = subprocess.run(cmd, cwd=d, stdin=subprocess.DEVNULL, capture_output=True, text=True,
                               timeout=args.timeout, env=env)
            text = reply.read_text(encoding="utf-8") if reply.exists() else ""
            if r.returncode != 0 or not text.strip():
                errs = [l for l in (r.stderr + r.stdout).splitlines() if "ERROR" in l or "error" in l.lower()]
                raise RuntimeError(f"codex exited {r.returncode}: {' | '.join(errs[-3:])[:600] or 'empty reply'}")
            return text
        finally:
            reply.unlink(missing_ok=True)
    if args.backend == "command":
        pf = d / "prompt.md"
        pf.write_text(prompt, encoding="utf-8")
        cmd = args.command.replace("{prompt_file}", shlex.quote(str(pf))).replace("{dir}", shlex.quote(str(d))) \
            .replace("{images}", " ".join(shlex.quote(str(p)) for p in images))
        # shell=True on purpose: the template is the operator's own command line; every value we insert is quoted.
        r = subprocess.run(cmd, shell=True, cwd=d, stdin=subprocess.DEVNULL, capture_output=True, text=True,
                           timeout=args.timeout, env=env)
        if r.returncode != 0:
            raise RuntimeError(f"command exited {r.returncode}: {r.stderr[-600:]}")
        return r.stdout
    fail(f"unknown backend {args.backend}", 2)


def cmd_detect():
    found = {b: shutil.which(b) for b in ("claude", "codex")}
    print(json.dumps({"installed": {k: v for k, v in found.items() if v},
                      "note": "Installed is not the same as logged in. A failed round says why."}, indent=2))


def cmd_run(args):
    if args.backend == "command" and not args.command:
        fail("--backend command needs --command TEMPLATE", 2)
    if args.backend in ("claude", "codex") and not shutil.which(args.backend):
        fail(f"{args.backend} CLI not found on PATH", 2)
    if args.job not in JOB_NOTES:
        fail(f"--job must be one of {sorted(JOB_NOTES)}", 2)
    if args.builder_model and args.model and args.builder_model == args.model and not args.allow_same_model:
        fail("reviewer model equals the builder model; pick a different reviewer or pass --allow-same-model "
             "(and say in your report that the review was same-model)", 2)
    brief = Path(args.brief).read_text(encoding="utf-8")
    d, images = stage(Path(args.shots))
    t0 = time.time()
    try:
        prompt = build_prompt(brief, args.job, images)
        try:
            text = run_backend(args, d, images, prompt)
        except subprocess.TimeoutExpired:
            fail(f"reviewer timed out after {args.timeout}s", 4)
        except RuntimeError as e:
            fail(str(e))
        try:
            data = validate(extract_json(text))
        except ValueError as e:
            raw = Path(args.out).with_suffix(".raw.txt")
            raw.write_text(text, encoding="utf-8")
            fail(f"bad reply ({e}); raw reply saved to {raw}")
    finally:
        shutil.rmtree(d, ignore_errors=True)
    result = {
        "reviewer": {"backend": args.backend, "model": args.model or "(CLI default)",
                     "same_model_as_builder": bool(args.builder_model and args.builder_model == args.model)},
        "duration_s": round(time.time() - t0, 1),
        "images": [p.name for p in images],
        "scores": {k: data["scores"][k] for k in CRITERIA},
        "overall": data["overall"],
        "pass": verdict(data, args.pass_overall, args.pass_min),
        "thresholds": {"overall": args.pass_overall, "min_criterion": args.pass_min},
        "summary": data.get("summary", ""),
        "keep": data["keep"],
        "fixes": data["fixes"],
    }
    Path(args.out).write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    low = min(CRITERIA, key=lambda k: result["scores"][k])
    print(f"overall {result['overall']} | lowest {low} {result['scores'][low]} | "
          f"{'PASS' if result['pass'] else 'not yet'} | {args.backend}:{result['reviewer']['model']} | "
          f"{result['duration_s']}s -> {args.out}")


def self_test():
    good = {"scores": {k: 8 for k in CRITERIA}, "overall": 8, "summary": "s", "keep": ["a"],
            "fixes": [{"where": "w", "problem": "p", "fix": "f"}]}
    # JSON found with prose around it, and inside a fence
    assert extract_json("Here you go:\n" + json.dumps(good) + "\nThanks") == good
    assert extract_json("```json\n" + json.dumps(good) + "\n```") == good
    try:
        extract_json("no json here"); raise AssertionError("expected ValueError")
    except ValueError:
        pass
    validate(good)
    nested = {k: v for k, v in good.items() if k != "overall"}
    nested["scores"] = {**good["scores"], "overall": 8}
    for broken in ({**good, "scores": {"fit": 8}}, {**good, "overall": 11}, {**good, "fixes": []}, nested):
        try:
            validate(broken); raise AssertionError(f"accepted {broken}")
        except ValueError:
            pass
    # pass needs both the overall and every criterion over their bars
    assert verdict(good, 8, 7)
    assert not verdict({**good, "overall": 7.5}, 8, 7)
    assert not verdict({**good, "scores": {**good["scores"], "phone": 6}}, 8, 7)
    # staging copies only images, keeps neutral names, renames the rest, and lives outside the source
    src = Path(tempfile.mkdtemp(prefix="ui-review-src-"))
    try:
        for n in ("desktop-1.png", "mobile-1.png", "after-v3.png", "notes.md", "log.json"):
            (src / n).write_bytes(b"x")
        d, imgs = stage(src)
        names = sorted(p.name for p in imgs)
        assert names == ["desktop-1.png", "image-1.png", "mobile-1.png"], names
        assert sorted(p.name for p in d.iterdir()) == names
        assert not str(d).startswith(str(src))
        shutil.rmtree(d)
    finally:
        shutil.rmtree(src)
    # the prompt carries the brief, the job and the images, and no history
    p = build_prompt("Make a page for X.", "operate", [Path("/tmp/desktop-1.png")])
    assert "Make a page for X." in p and "Operate:" in p and "/tmp/desktop-1.png" in p
    assert not re.search(r"\{(brief|job_note|images)\}", p)
    assert not re.search(r"previous|round \d|last time", p, re.I)
    print("self-test: all checks passed")


def main():
    if "--self-test" in sys.argv:
        return self_test()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("detect")
    r = sub.add_parser("run")
    r.add_argument("--backend", required=True, choices=["claude", "codex", "command"])
    r.add_argument("--shots", required=True)
    r.add_argument("--brief", required=True, help="file holding the user's original brief")
    r.add_argument("--job", required=True)
    r.add_argument("--out", required=True)
    r.add_argument("--model")
    r.add_argument("--builder-model", help="the model that built the page; refused if equal to --model")
    r.add_argument("--allow-same-model", action="store_true")
    r.add_argument("--command")
    r.add_argument("--pass-overall", type=float, default=8)
    r.add_argument("--pass-min", type=float, default=7)
    r.add_argument("--timeout", type=int, default=600)
    a = ap.parse_args()
    cmd_detect() if a.cmd == "detect" else cmd_run(a)


if __name__ == "__main__":
    main()
