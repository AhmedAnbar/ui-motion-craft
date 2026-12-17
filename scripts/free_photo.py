#!/usr/bin/env python3
"""Find openly licensed photos on Openverse and save one in the project with its credit.

Usage:
  free_photo.py search QUERY [--limit 10] [--wide | --tall | --square] [--photos-only] [--any-size]
  free_photo.py get ID --out PATH [--force]
  free_photo.py --self-test

search  Lists photos whose licence allows commercial use and changes (CC0, public domain mark,
        CC BY, CC BY-SA), because a page crops, resizes and converts them. Prints JSON: id, title,
        size, licence, creator, source page, a thumbnail URL, and whether a visible credit is needed.
        By default it asks for large images of any kind. --photos-only narrows to the "photograph"
        category, but on Openverse that mostly returns stock sites serving small (about 960 px) copies;
        the default mostly returns Wikimedia Commons originals at full size.
get     Downloads the photo with that id into the project (never hotlink it), checks it is a real
        image, sets the --out extension to the real file type, and appends its credit to
        CREDITS.md in the same folder. Prints JSON with the credit line to show on the page.

Openverse indexes photos from Flickr, Wikimedia Commons and other sites. It does not verify their
licences: the licence is as the source recorded it, so check the source page before publishing.
No API key needed; anonymous use allows about 100 requests a minute and 1000 a day.
Exit codes: 0 ok, 1 network or Openverse error, 2 bad usage, --out exists, or licence not allowed.
Standard library only.
"""
from __future__ import annotations

import argparse, json, sys, tempfile, urllib.error, urllib.parse, urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gen_image import image_size  # noqa: E402  (same folder)

API = "https://api.openverse.org/v1/images/"
UA = "ui-motion-craft/1.0 (design skill; free-photo search)"
ALLOWED = {"cc0", "pdm", "by", "by-sa"}  # commercial use and changes both allowed
CREDITS_HEAD = ("# Image credits\n\nPhotos found via Openverse (openverse.org), which does not endorse this site. "
                "Licences are as recorded by each source; check the source page before publishing.\n\n")


def fail(msg, code=1):
    print(f"free_photo: {msg}", file=sys.stderr)
    sys.exit(code)


MAX_BYTES = 40 * 1024 * 1024  # largest download accepted


def fetch(url: str, timeout=60) -> bytes:
    if urllib.parse.urlsplit(url).scheme not in ("http", "https"):  # API data is third-party: no file:// or ftp://
        fail(f"refusing a non-web URL: {url[:120]}", 1)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            data = r.read(MAX_BYTES + 1)
            if len(data) > MAX_BYTES:
                fail(f"{urllib.parse.urlsplit(url).netloc} sent more than {MAX_BYTES // 2**20} MB", 1)
            return data
    except urllib.error.HTTPError as e:
        if e.code == 429:
            fail("Openverse rate limit reached (anonymous: about 100 a minute, 1000 a day); wait and retry", 1)
        try:
            why = ": " + str(json.loads(e.read())["detail"])[:300]
        except (ValueError, KeyError, TypeError):
            why = ""
        fail(f"HTTP {e.code} from {urllib.parse.urlsplit(url).netloc}{why}", 1)
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        fail(f"could not reach {urllib.parse.urlsplit(url).netloc}: {getattr(e, 'reason', e)}", 1)


def licence_name(r: dict) -> str:
    lic = (r.get("license") or "").lower()
    if lic == "pdm":
        return "Public Domain Mark"
    if lic == "cc0":
        return "CC0"
    return f"CC {lic.upper()} {r.get('license_version') or ''}".strip()


def summary(r: dict) -> dict:
    lic = (r.get("license") or "").lower()
    return {"id": r.get("id"), "title": r.get("title"), "width": r.get("width"), "height": r.get("height"),
            "licence": licence_name(r), "creator": r.get("creator"), "source": r.get("source"),
            "page": r.get("foreign_landing_url"), "thumbnail": r.get("thumbnail"),
            "needs_credit": lic not in ("cc0", "pdm"), "share_alike": lic == "by-sa"}


def _text(v, n=120) -> str:
    """Third-party metadata: collapse control characters and newlines, cap the length."""
    return " ".join("".join(c if c.isprintable() else " " for c in str(v or "")).split())[:n]


def _link(v) -> str:
    v = _text(v, 300)
    return v if urllib.parse.urlsplit(v).scheme in ("http", "https") else ""


def credit_line(r: dict) -> str:
    """Title, author, source and licence: what CC BY asks for, and still courteous for CC0."""
    title = _text(r.get("title")) or "Untitled"
    who = f" by {_text(r['creator'], 80)}" if _text(r.get("creator")) else ""
    lic = licence_name(r) + (f" ({_link(r['license_url'])})" if _link(r.get("license_url")) else "")
    return f'"{title}"{who}, {lic}, source: {_link(r.get("foreign_landing_url")) or _link(r.get("url")) or "unknown"}'


def sniff(b: bytes) -> str | None:
    if b[:8] == b"\x89PNG\r\n\x1a\n":
        return ".png"
    if b[:2] == b"\xff\xd8":
        return ".jpg"
    if b[:4] == b"RIFF" and b[8:12] == b"WEBP":
        return ".webp"
    return None


def add_credit(folder: Path, filename: str, line: str):
    f = folder / "CREDITS.md"
    text = f.read_text(encoding="utf-8") if f.exists() else CREDITS_HEAD
    kept = "".join(l for l in text.splitlines(keepends=True) if not l.startswith(f"- {filename}: "))
    f.write_text(kept + f"- {filename}: {line}\n", encoding="utf-8")  # a replaced file gets its new credit


def cmd_search(a):
    if not 1 <= a.limit <= 20:
        fail("--limit must be 1 to 20 (Openverse's anonymous page size)", 2)
    q = {"q": a.query, "license_type": "commercial,modification", "page_size": a.limit, "mature": "false"}
    if not a.any_size:
        q["size"] = "large"
    if a.photos_only:
        q["category"] = "photograph"
    if a.shape:
        q["aspect_ratio"] = a.shape
    d = json.loads(fetch(API + "?" + urllib.parse.urlencode(q)))
    rows = [summary(r) for r in d.get("results", []) if (r.get("license") or "").lower() in ALLOWED]
    print(json.dumps({"query": a.query, "found": d.get("result_count"), "results": rows}, indent=2))


def cmd_get(a):
    out = Path(a.out)
    r = json.loads(fetch(API + urllib.parse.quote(a.id) + "/"))
    lic = (r.get("license") or "").lower()
    if lic not in ALLOWED:
        fail(f"licence {licence_name(r)} does not allow commercial use and changes; pick another photo", 2)
    data = fetch(r["url"])
    ext = sniff(data)
    if not ext:
        fail(f"{r['url']} did not return a PNG, JPEG or WebP image", 1)
    out = out.with_suffix(ext)
    if out.exists() and not a.force:
        fail(f"{out} exists; pick a new name (e.g. hero-v2) or pass --force", 2)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(data)
    size = image_size(out)
    line = credit_line(r)
    add_credit(out.parent, out.name, line)
    info = summary(r)
    info["source_size"] = f"{info.pop('width')}x{info.pop('height')}"  # the original; the download can be smaller
    print(json.dumps({"out": str(out), "width": size[0] if size else None, "height": size[1] if size else None,
                      "bytes": len(data), **info, "credit": line,
                      "credits_file": str(out.parent / "CREDITS.md")}, indent=2))


def self_test():
    by = {"id": "x", "title": "Sand Dunes", "creator": "D. S.", "license": "by", "license_version": "2.0",
          "license_url": "https://creativecommons.org/licenses/by/2.0/", "foreign_landing_url": "https://f.example/1"}
    assert licence_name(by) == "CC BY 2.0" and licence_name({"license": "cc0", "license_version": "1.0"}) == "CC0"
    assert licence_name({"license": "pdm"}) == "Public Domain Mark"
    assert credit_line(by) == ('"Sand Dunes" by D. S., CC BY 2.0 (https://creativecommons.org/licenses/by/2.0/), '
                               "source: https://f.example/1")
    assert credit_line({"license": "cc0", "url": "https://u.example/a.jpg"}).startswith('"Untitled", CC0, source: https://u.example')
    s = summary(dict(by, license="by-sa"))
    assert s["needs_credit"] and s["share_alike"] and not summary(dict(by, license="cc0"))["needs_credit"]
    assert "by-nc" not in ALLOWED and "by-nd" not in ALLOWED
    assert sniff(b"\x89PNG\r\n\x1a\nxx") == ".png" and sniff(b"\xff\xd8\xff") == ".jpg"
    assert sniff(b"RIFF\0\0\0\0WEBPVP8 ") == ".webp" and sniff(b"<html>") is None
    d = Path(tempfile.mkdtemp(prefix="free-photo-test-"))
    add_credit(d, "a.jpg", "line A")
    add_credit(d, "a.jpg", "line A")
    add_credit(d, "b.jpg", "line B")
    t = (d / "CREDITS.md").read_text()
    assert t.startswith("# Image credits") and t.count("- a.jpg: line A") == 1 and t.endswith("- b.jpg: line B\n")
    add_credit(d, "a.jpg", "line C")
    t = (d / "CREDITS.md").read_text()
    assert "line A" not in t and t.count("- a.jpg: line C") == 1 and "- b.jpg: line B" in t
    for f in d.iterdir():
        f.unlink()
    d.rmdir()
    print("self-test: all checks passed")


def main():
    if "--self-test" in sys.argv:
        return self_test()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search")
    s.add_argument("query")
    s.add_argument("--limit", type=int, default=10, help="results to list (max 20 without a key)")
    shape = s.add_mutually_exclusive_group()
    for flag, val in (("--wide", "wide"), ("--tall", "tall"), ("--square", "square")):
        shape.add_argument(flag, dest="shape", action="store_const", const=val)
    s.add_argument("--photos-only", action="store_true", help="only the 'photograph' category (often small copies)")
    s.add_argument("--any-size", action="store_true", help="include small and medium images")
    g = sub.add_parser("get")
    g.add_argument("id", help="an id from search")
    g.add_argument("--out", required=True, help="e.g. assets/hero-dunes.jpg; the extension follows the real file")
    g.add_argument("--force", action="store_true", help="overwrite --out if it exists")
    a = ap.parse_args()
    cmd_search(a) if a.cmd == "search" else cmd_get(a)


if __name__ == "__main__":
    main()
