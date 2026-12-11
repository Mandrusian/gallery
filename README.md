# gallery

Wallpapers and other images, live at gallery.mandrusia.com.

Plain HTML, CSS and JS, no framework. A grid grouped by category, a viewer with arrow keys and swipe, and a download link for every file. The prism and rainbow wallpapers on black paper are drawn as SVG, each with a PNG preview.

## Adding images

Drop a file into `images/<category>/` and run:

```bash
python3 build.py
```

That rewrites `manifest.json` and makes the thumbnails in `thumbs/` and the viewer sizes in `view/`. It needs macOS `sips` for resizing. Commit everything and push, GitHub Pages serves the repo root.

Files that only differ by a trailing `-1920x1080` style size become one entry with several downloads, and an SVG next to a PNG of the same name becomes one entry with both. A new folder under `images/` is a new category. An optional `category.json` in the folder can set `title`, `description`, `order`, `titles` (file name to display title) and `pin` (names shown first).

## Licences

Prism and Glaze images are my own work. Glaze wallpapers are MIT OR Apache-2.0. The Places images come from wallpaperflare.com and are not mine, they are here as a personal collection.
