#!/usr/bin/env python3
"""Generate one image and save it in the project: through Codex, or through the OpenAI Image API.

Usage:
  gen_image.py detect
  gen_image.py generate --prompt-file FILE --out PATH [--via codex|openai] [--ref IMAGE ...]
                        [--model NAME] [--size WxH] [--timeout 900] [--force]
  gen_image.py --self-test

detect    Reports which image sources this machine offers. Spends nothing.
          Codex (from Claude Code): "ready" is true when the Codex plugin is enabled in Claude Code,
          the codex CLI is on PATH and it is logged in. (Inside Codex itself, use the built-in image
          tool directly; this script is not needed there.)
          OpenAI Image API: "openai_key" is true when OPENAI_API_KEY is set (the value is never shown);
          then one free model-list call fills "openai_models" with the image models the key can use.
          free_photos and svg need nothing installed; they are listed for completeness.
generate  --via codex (default): one fresh, non-interactive Codex session that may use only its
          built-in image tool. Your Codex config (MCP servers, connectors) is not loaded, so no
          third-party or paid generator can be reached. Codex saves the image under
          $CODEX_HOME/generated_images/<thread>/; this script copies it to --out.
          --via openai: one call to the OpenAI Image API, billed to the key's account. The key is read
          from OPENAI_API_KEY only; OPENAI_BASE_URL is honoured. --model defaults to the newest
          gpt-image model the key can use; --size is WIDTHxHEIGHT or auto; the file format follows
          the --out extension.
          --ref attaches style-reference images (for a consistent set).

Exit codes: 0 image written (JSON summary on stdout), 1 the source failed, 2 bad usage or --out exists,
3 Codex ran but made no image (its reason is printed), 4 timed out. Standard library only.
"""
from __future__ import annotations  # "str | None" hints on Python 3.9

import argparse, base64, json, os, re, shutil, socket, struct, subprocess, sys, tempfile, time, uuid
import urllib.error, urllib.request
from pathlib import Path

IMAGE_EXT = {".png", ".jpg", ".jpeg", ".webp"}
RULES = (
    "Generate exactly one image with your built-in image generation tool, then stop.\n"
    "Use only the built-in image tool: no MCP, app or connector tools, no scripts, no API calls, "
    "and do not create or edit any files.\n"
    "If the built-in image tool is not available in this session, generate nothing and reply with one line: "
    "UNAVAILABLE: <reason>.\n"
)


def fail(msg, code=1):
    print(f"gen_image: {msg}", file=sys.stderr)
    sys.exit(code)


def codex_home() -> Path:
    return Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")


# ---------- detection ----------
def plugin_enabled(plugin_list_json: str) -> bool:
    """True if `claude plugin list --json` shows a plugin named codex that is enabled."""
    return any(p.get("id", "").split("@")[0] == "codex" and (p.get("enabled") or p.get("projectEnabled"))
               for p in json.loads(plugin_list_json))


def logged_in(returncode: int, text: str) -> bool:
    t = text.lower()
    return returncode == 0 and "logged in" in t and "not logged in" not in t


def cmd_detect():
    out = {"codex_plugin": None, "codex_cli": shutil.which("codex"), "codex_logged_in": None}
    if shutil.which("claude"):
        r = subprocess.run(["claude", "plugin", "list", "--json"], capture_output=True, text=True, timeout=60)
        if r.returncode == 0:
            out["codex_plugin"] = plugin_enabled(r.stdout)
    if out["codex_cli"]:
        r = subprocess.run(["codex", "login", "status"], capture_output=True, text=True, timeout=60)
        out["codex_logged_in"] = logged_in(r.returncode, r.stdout + r.stderr)
    out["ready"] = bool(out["codex_plugin"] and out["codex_cli"] and out["codex_logged_in"])
    if out["codex_plugin"] is None:
        out["reason"] = ("could not read the Claude Code plugin list (is the claude CLI on PATH?). "
                         "Inside Codex, use your built-in image tool: it is available whatever 'ready' says")
    elif not out["codex_plugin"]:
        out["reason"] = "the Codex plugin is not installed or not enabled in Claude Code"
    elif not out["codex_cli"]:
        out["reason"] = "the codex CLI is not on PATH: run /codex:setup"
    elif not out["codex_logged_in"]:
        out["reason"] = "the codex CLI is not logged in: run /codex:setup"
    else:
        out["reason"] = "ready; whether this account's Codex models offer the image tool shows on the first generate"
    key = os.environ.get("OPENAI_API_KEY", "")
    out["openai_key"], out["openai_models"] = bool(key), None
    if not key:
        out["openai_reason"] = "OPENAI_API_KEY is not set in this environment"
    else:
        try:
            out["openai_models"] = image_models(openai_request("/models", key, timeout=30)["data"])
            out["openai_reason"] = ("ready; billed per image to this key's account" if out["openai_models"]
                                    else "the key works but lists no gpt-image model")
        except SourceError as e:
            out["openai_reason"] = str(e)
    out["free_photos"] = "scripts/free_photo.py: openly licensed photos from Openverse; free, needs network, credits"
    out["svg"] = "drawn by the agent as SVG: free, offline; illustration, not photo"
    print(json.dumps(out, indent=2))


# ---------- OpenAI Image API ----------
class SourceError(Exception):
    def __init__(self, msg, code=1):
        super().__init__(msg)
        self.code = code


def redact(text: str, key: str) -> str:
    """Never let the key, or anything shaped like one, reach the output."""
    if key:
        text = text.replace(key, "[key]")
    return re.sub(r"sk-[A-Za-z0-9_*\-]{6,}", "[key]", text)


def openai_request(path, key, body=None, ctype="application/json", timeout=60):
    base = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    headers = {"Authorization": f"Bearer {key}"}
    if body is not None:
        headers["Content-Type"] = ctype
    req = urllib.request.Request(base + path, data=body, headers=headers, method="POST" if body is not None else "GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        if e.code == 401:
            raise SourceError("OpenAI rejected OPENAI_API_KEY (401). Check the key; its value is not shown.")
        raw = e.read().decode("utf-8", "replace")
        try:
            msg = json.loads(raw)["error"]["message"]
        except (ValueError, KeyError, TypeError):
            msg = raw[:300]
        raise SourceError(f"OpenAI API error {e.code}: {redact(msg, key)}")
    except (socket.timeout, TimeoutError):
        raise SourceError(f"OpenAI API timed out after {timeout}s", 4)
    except urllib.error.URLError as e:
        if isinstance(e.reason, (socket.timeout, TimeoutError)):
            raise SourceError(f"OpenAI API timed out after {timeout}s", 4)
        raise SourceError(f"could not reach {base}: {redact(str(e.reason), key)}")


def image_models(models) -> list[str]:
    """gpt-image ids the key can use, best first: newest version, then the detailed variant.
    Dated snapshots (…-2026-09-08) are left out; pass one with --model if you need it pinned."""
    rank = {}
    for m in models:
        mid = m.get("id", "") if isinstance(m, dict) else str(m)
        hit = re.fullmatch(r"gpt-image-(\d+(?:\.\d+)*)(?:-([a-z]+))?", mid)
        if hit:
            rank[mid] = (tuple(int(x) for x in hit[1].split(".")), {"sunburst": 2, None: 1}.get(hit[2], 0))
    return sorted(rank, key=rank.get, reverse=True)


def multipart(fields: dict, files: list[Path]):
    """multipart/form-data body for the edits endpoint; each file goes in as image[]."""
    b = "uimotion" + uuid.uuid4().hex
    out = b""
    for k, v in fields.items():
        out += f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
    for i, f in enumerate(files):
        mime = {".png": "image/png", ".webp": "image/webp"}.get(f.suffix.lower(), "image/jpeg")
        out += (f'--{b}\r\nContent-Disposition: form-data; name="image[]"; filename="ref{i}{f.suffix.lower()}"\r\n'
                f"Content-Type: {mime}\r\n\r\n").encode() + f.read_bytes() + b"\r\n"
    return out + f"--{b}--\r\n".encode(), f"multipart/form-data; boundary={b}"


def generate_openai(a, request: str, refs: list[Path], out: Path):
    key = os.environ.get("OPENAI_API_KEY", "")
    if not key:
        fail("OPENAI_API_KEY is not set in this environment", 2)
    try:
        model = a.model
        if not model:
            ids = image_models(openai_request("/models", key, timeout=30)["data"])
            if not ids:
                fail("the key lists no gpt-image model; pass --model", 2)
            model = ids[0]
        fields = {"model": model, "prompt": ref_note(len(refs)) + request.strip(), "size": a.size or "auto",
                  "output_format": {".jpg": "jpeg"}.get(out.suffix.lower(), out.suffix.lower()[1:]), "n": 1}
        if refs:
            body, ctype = multipart(fields, refs)
            d = openai_request("/images/edits", key, body, ctype, a.timeout)
        else:
            d = openai_request("/images/generations", key, json.dumps(fields).encode(), timeout=a.timeout)
    except SourceError as e:
        fail(str(e), e.code)
    try:
        data = base64.b64decode(d["data"][0]["b64_json"])
    except (KeyError, IndexError, TypeError, ValueError):
        fail(f"OpenAI answered without an image: {redact(json.dumps(d)[:300], key)}", 1)
    return data, {"source": "openai", "model": model, "usage": d.get("usage")}


# ---------- generation ----------
def ref_note(n_refs: int) -> str:
    return (f"The {n_refs} attached image(s) are style references: match their palette, light and rendering. "
            "Do not copy their content unless the request asks for it.\n" if n_refs else "")


def build_prompt(request: str, n_refs: int) -> str:
    return f"{RULES}{ref_note(n_refs)}\nImage request:\n{request.strip()}\n"


def thread_id(events: str) -> str | None:
    for line in events.splitlines():
        try:
            e = json.loads(line)
        except json.JSONDecodeError:
            continue
        if e.get("type") == "thread.started":
            return e.get("thread_id")
    return None


def new_images(folder: Path, since: float) -> list[Path]:
    if not folder.is_dir():
        return []
    return sorted((p for p in folder.iterdir() if p.suffix.lower() in IMAGE_EXT and p.stat().st_mtime >= since),
                  key=lambda p: p.stat().st_mtime)


def image_size(p: Path) -> tuple[int, int] | None:
    """(width, height) for PNG, JPEG or WebP; None if the bytes are not one of those."""
    b = p.read_bytes()
    if b[:8] == b"\x89PNG\r\n\x1a\n" and b[12:16] == b"IHDR":
        return struct.unpack(">II", b[16:24])
    if b[:4] == b"RIFF" and b[8:12] == b"WEBP":
        if b[12:16] == b"VP8X":
            return 1 + int.from_bytes(b[24:27], "little"), 1 + int.from_bytes(b[27:30], "little")
        if b[12:16] == b"VP8 ":
            w, h = struct.unpack("<HH", b[26:30])
            return w & 0x3FFF, h & 0x3FFF
        if b[12:16] == b"VP8L":
            v = int.from_bytes(b[21:25], "little")
            return 1 + (v & 0x3FFF), 1 + ((v >> 14) & 0x3FFF)
    if b[:2] == b"\xff\xd8":
        i = 2
        while i + 9 < len(b):
            if b[i] != 0xFF:
                i += 1
                continue
            marker, seg = b[i + 1], struct.unpack(">H", b[i + 2:i + 4])[0]
            if marker in (0xC0, 0xC1, 0xC2):
                h, w = struct.unpack(">HH", b[i + 5:i + 9])
                return w, h
            i += 2 + seg
    return None


def cmd_generate(a):
    pf, out = Path(a.prompt_file), Path(a.out)
    if not pf.is_file():
        fail(f"no prompt file {pf}", 2)
    if out.suffix.lower() not in IMAGE_EXT:
        fail(f"--out must end in one of {sorted(IMAGE_EXT)}", 2)
    if out.exists() and not a.force:
        fail(f"{out} exists; pick a new name (e.g. hero-v2.png) or pass --force", 2)
    refs = [Path(r) for r in a.ref or []]
    for r in refs:
        if not r.is_file() or not image_size(r):
            fail(f"--ref {r} is not a PNG, JPEG or WebP image", 2)
    if a.via == "openai":
        start = time.time()
        data, info = generate_openai(a, pf.read_text(encoding="utf-8"), refs, out)
        tmp = out.with_name(out.name + ".part")
        out.parent.mkdir(parents=True, exist_ok=True)
        tmp.write_bytes(data)
        size = image_size(tmp)
        if not size:
            tmp.unlink()
            fail("OpenAI returned bytes that are not a PNG, JPEG or WebP image", 1)
        tmp.replace(out)
        print(json.dumps({"out": str(out), "width": size[0], "height": size[1], "bytes": out.stat().st_size,
                          **info, "duration_s": round(time.time() - start, 1)}, indent=2))
        return
    if a.size:
        fail("--size works only with --via openai; for Codex, put the aspect ratio in the prompt", 2)
    if not shutil.which("codex"):
        fail("the codex CLI is not on PATH: run /codex:setup", 1)

    work = Path(tempfile.mkdtemp(prefix="ui-imagegen-"))
    reply = work / "reply.txt"
    cmd = ["codex", "exec", "--json", "--ignore-user-config", "--disable", "apps", "-s", "read-only",
           "--skip-git-repo-check", "-C", str(work), "-o", str(reply)]
    if a.model:
        cmd += ["-m", a.model]
    for r in refs:
        cmd += ["--image", str(r)]
    cmd += ["--", build_prompt(pf.read_text(encoding="utf-8"), len(refs))]  # "--": --image would swallow the prompt
    start = time.time()
    try:
        r = subprocess.run(cmd, cwd=work, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=a.timeout)
    except subprocess.TimeoutExpired:
        fail(f"codex timed out after {a.timeout}s", 4)
    text = reply.read_text(encoding="utf-8").strip() if reply.exists() else ""
    shutil.rmtree(work, ignore_errors=True)
    tid = thread_id(r.stdout)
    if r.returncode != 0 or not tid:
        errs = [l for l in (r.stderr + r.stdout).splitlines() if "error" in l.lower()]
        fail(f"codex exited {r.returncode}: {' | '.join(errs[-3:])[:600] or 'no thread started'}", 1)
    found = new_images(codex_home() / "generated_images" / tid, start - 1)
    if not found:
        fail(f"Codex ran but made no image. Codex said: {text[:400] or '(nothing)'} "
             "Check that the Codex account's plan includes image generation.", 3)
    src = found[-1]
    size = image_size(src)
    if not size:
        fail(f"{src} is not a PNG, JPEG or WebP image", 1)
    out.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, out)
    print(json.dumps({"out": str(out), "width": size[0], "height": size[1], "bytes": out.stat().st_size,
                      "source": str(src), "images_made": len(found), "codex_thread": tid,
                      "model": a.model or "codex default", "duration_s": round(time.time() - start, 1)}, indent=2))


# ---------- self-test (no Codex call) ----------
def self_test():
    assert plugin_enabled(json.dumps([{"id": "codex@openai-codex", "enabled": True}]))
    assert plugin_enabled(json.dumps([{"id": "codex@other-market", "enabled": False, "projectEnabled": True}]))
    assert not plugin_enabled(json.dumps([{"id": "codex@openai-codex", "enabled": False}]))
    assert not plugin_enabled(json.dumps([{"id": "codex-tools@x", "enabled": True}]))
    assert logged_in(0, "Logged in using ChatGPT") and not logged_in(1, "Not logged in")
    assert not logged_in(0, "Not logged in")
    ev = '{"type":"item.completed"}\nnot json\n{"type":"thread.started","thread_id":"t-1"}\n'
    assert thread_id(ev) == "t-1" and thread_id('{"type":"turn.started"}') is None
    p = build_prompt("  a lemon  ", 0)
    assert "built-in image" in p and "UNAVAILABLE" in p and p.endswith("a lemon\n") and "style references" not in p
    assert "2 attached image(s) are style references" in build_prompt("x", 2)
    k = "sk-proj-AbC123xyz789"
    assert redact(f"bad key {k} and sk-other-1234567 end", k) == "bad key [key] and [key] end"
    assert image_models([{"id": "gpt-4o"}, {"id": "gpt-image-2"}, {"id": "gpt-image-2.6-flare"},
                         {"id": "gpt-image-2.6-sunburst"}, {"id": "gpt-image-2.5-sunburst-2026-09-08"},
                         {"id": "gpt-image-1-mini"}, {"id": "gpt-image-2.10-flare"}]) == [
        "gpt-image-2.10-flare", "gpt-image-2.6-sunburst", "gpt-image-2.6-flare", "gpt-image-2", "gpt-image-1-mini"]
    assert image_models([{"id": "dall-e-3"}]) == []
    d = Path(tempfile.mkdtemp(prefix="ui-imagegen-test-"))
    try:
        png = d / "a.png"
        png.write_bytes(b"\x89PNG\r\n\x1a\n" + b"\x00\x00\x00\x0dIHDR" + struct.pack(">II", 1536, 1024) + b"\x08\x06")
        jpg = d / "b.jpg"
        jpg.write_bytes(b"\xff\xd8\xff\xe0\x00\x04ab\xff\xc0\x00\x11\x08" + struct.pack(">HH", 600, 800) + b"\x03" * 8)
        webp = d / "c.webp"
        webp.write_bytes(b"RIFF\x00\x00\x00\x00WEBPVP8X" + b"\x00" * 8 + (1279).to_bytes(3, "little")
                         + (719).to_bytes(3, "little"))
        (d / "note.txt").write_text("x")
        bad = d / "d.png"
        bad.write_bytes(b"not an image")
        assert image_size(png) == (1536, 1024) and image_size(jpg) == (800, 600)
        assert image_size(webp) == (1280, 720) and image_size(bad) is None
        old = time.time() - 3600
        os.utime(jpg, (old, old))
        got = [x.name for x in new_images(d, time.time() - 60)]
        assert "b.jpg" not in got and "note.txt" not in got and "a.png" in got, got
        assert new_images(d / "missing", 0) == []
        body, ctype = multipart({"model": "m", "prompt": "p"}, [png, webp])
        bnd = ctype.split("boundary=")[1]
        assert body.count(f"--{bnd}".encode()) == 5 and body.endswith(f"--{bnd}--\r\n".encode())
        assert b'name="image[]"; filename="ref1.webp"' in body and b"Content-Type: image/webp" in body
        assert b'name="prompt"\r\n\r\np\r\n' in body
    finally:
        shutil.rmtree(d)
    print("self-test: all checks passed")


def main():
    if "--self-test" in sys.argv:
        return self_test()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("detect")
    g = sub.add_parser("generate")
    g.add_argument("--prompt-file", required=True, help="file holding the image request")
    g.add_argument("--out", required=True, help="where the image goes in the project, e.g. assets/hero.png")
    g.add_argument("--ref", action="append", help="style-reference image; repeat for several")
    g.add_argument("--via", choices=["codex", "openai"], default="codex", help="image source (default codex)")
    g.add_argument("--model", help="model id; default: Codex's own default, or the newest gpt-image model")
    g.add_argument("--size", help="openai only: WIDTHxHEIGHT (e.g. 1536x1024) or auto")
    g.add_argument("--timeout", type=int, default=900)
    g.add_argument("--force", action="store_true", help="overwrite --out if it exists")
    a = ap.parse_args()
    cmd_detect() if a.cmd == "detect" else cmd_generate(a)


if __name__ == "__main__":
    main()
