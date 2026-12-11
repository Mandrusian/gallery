#!/usr/bin/env python3
"""Regenerate manifest.json, thumbs/ and view/ from images/<category>/.

A category.json may hold title, description, order, titles {name: title} and pin [names shown first] and groups [{id, title, versions: [[name, label]]}] to merge files into one entry with a version switcher.

Add a wallpaper: drop the file into images/<category>/ (make a new folder for a
new category, optionally with a category.json), then run `python3 build.py`.

Files that share a name once a trailing -WIDTHxHEIGHT is removed become one
entry with several downloads (sizes, or an SVG plus its PNG preview).
Needs macOS `sips` for resizing raster images.
"""
import json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
IMAGES, THUMBS, VIEW = ROOT / "images", ROOT / "thumbs", ROOT / "view"
RASTER = {".png", ".jpg", ".jpeg", ".webp", ".heic"}
VECTOR = {".svg"}
THUMB_PX, VIEW_PX = 720, 2000


def sips_size(p):
    out = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", str(p)],
                         capture_output=True, text=True, check=True).stdout
    w = int(re.search(r"pixelWidth: (\d+)", out).group(1))
    h = int(re.search(r"pixelHeight: (\d+)", out).group(1))
    return w, h


def svg_size(p):
    head = p.read_text(errors="ignore")[:2000]
    m = re.search(r'viewBox="[\d.\-]+[ ,]+[\d.\-]+[ ,]+([\d.]+)[ ,]+([\d.]+)"', head)
    if m:
        return round(float(m.group(1))), round(float(m.group(2)))
    w = re.search(r'\swidth="([\d.]+)', head)
    h = re.search(r'\sheight="([\d.]+)', head)
    return (round(float(w.group(1))), round(float(h.group(1)))) if w and h else (1600, 1000)


def resize(src, dst, px, quality):
    if dst.exists() and dst.stat().st_mtime >= src.stat().st_mtime:
        return
    dst.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["sips", "-Z", str(px), "-s", "format", "jpeg", "-s", "formatOptions",
                    str(quality), str(src), "--out", str(dst)],
                   capture_output=True, check=True)


def pretty(stem):
    s = stem.replace("_", " ").replace("-", " ")
    return s[:1].upper() + s[1:]


def human(n):
    if n < 1024:
        return f"{n} B"
    if n < 1048576:
        return f"{n / 1024:.0f} KB"
    return f"{n / 1048576:.1f} MB"


def main():
    cats = []
    for cdir in sorted(p for p in IMAGES.iterdir() if p.is_dir()):
        meta = {}
        if (cdir / "category.json").exists():
            meta = json.loads((cdir / "category.json").read_text())
        groups = {}
        for f in sorted(cdir.iterdir()):
            ext = f.suffix.lower()
            if ext not in RASTER | VECTOR or f.name.startswith("."):
                continue
            key = re.sub(r"-\d+x\d+$", "", f.stem)
            groups.setdefault(key, []).append(f)
        items = []
        pin = meta.get("pin", [])
        order = sorted(groups.items(), key=lambda kv: (pin.index(kv[0]) if kv[0] in pin else len(pin), kv[0]))
        for key, files in order:
            entries = []
            for f in files:
                w, h = svg_size(f) if f.suffix.lower() in VECTOR else sips_size(f)
                entries.append({"path": f"images/{cdir.name}/{f.name}", "ext": f.suffix.lower()[1:],
                                "w": w, "h": h, "bytes": f.stat().st_size, "size": human(f.stat().st_size),
                                "_file": f})
            rasters = [e for e in entries if e["ext"] != "svg"]
            best = max(rasters, key=lambda e: e["w"] * e["h"]) if rasters else entries[0]
            if rasters:
                tag = f"{cdir.name}/{Path(best['path']).stem}.jpg"
                resize(best["_file"], THUMBS / tag, THUMB_PX, 78)
                resize(best["_file"], VIEW / tag, VIEW_PX, 86)
                thumb, view = f"thumbs/{tag}", f"view/{tag}"
            else:
                thumb = view = best["path"]
            entries.sort(key=lambda e: (e["ext"] != "svg", -(e["w"] * e["h"])))
            for e in entries:
                e.pop("_file")
            items.append({"id": f"{cdir.name}-{key}", "title": meta.get("titles", {}).get(key, pretty(key)), "category": cdir.name,
                          "w": best["w"], "h": best["h"], "thumb": thumb, "view": view, "files": entries})
        for g in meta.get("groups", []):
            ids = {f"{cdir.name}-{k}": lbl for k, lbl in g["versions"]}
            members = [i for i in items if i["id"] in ids]
            members.sort(key=lambda i: [f"{cdir.name}-{k}" for k, _ in g["versions"]].index(i["id"]))
            if not members:
                continue
            base = dict(members[0])
            base["id"], base["title"] = f"{cdir.name}-{g['id']}", g["title"]
            base["variants"] = [{"label": ids[m["id"]], "view": m["view"], "w": m["w"], "h": m["h"],
                                 "files": m["files"]} for m in members]
            items = [i for i in items if i["id"] not in ids]
            items.insert(0, base)
        cats.append({"id": cdir.name, "title": meta.get("title", pretty(cdir.name)),
                     "description": meta.get("description", ""), "order": meta.get("order", 99),
                     "items": items})
    cats.sort(key=lambda c: (c["order"], c["title"]))
    out = {"categories": [{k: v for k, v in c.items() if k != "items"} | {"count": len(c["items"])} for c in cats],
           "items": [i for c in cats for i in c["items"]]}
    (ROOT / "manifest.json").write_text(json.dumps(out, indent=1) + "\n")
    print(f"{len(out['items'])} items in {len(cats)} categories")


if __name__ == "__main__":
    sys.exit(main())
