# Manual install and scripts

[Back to home](../README.en.md)

## Install by hand

```bash
mkdir -p ~/.claude/skills
cd ~/.claude/skills
git clone https://github.com/Jay1023CN/readme-design
```

Start a new session and type `/readme-design`. If it shows up, you're set. To update, run `git pull` in that folder.

## Make a hero image yourself

Every hero image comes from a small config. This one is for a tea timer called steep:

<img src="../assets/reuse.jpg" width="100%" alt="A steaming teacup engraved in rows of cream lines on dark brown, with the name steep">

```json
{
  "style": "lines",
  "name": "steep",
  "image": "cup.svg",
  "ink": "#2b2622",
  "paper": "#f0e6d2",
  "bar": false,
  "size": [1600, 640]
}
```

```bash
S=~/.claude/skills/readme-design/scripts
python3 $S/hero.py --new lines > hero.json
python3 $S/hero.py hero.json hero.jpg
```

The first command prints a config that works as is. Change the name and colours, then run the second. Every option is in the [style catalogue](styles.md) (Chinese).

For animated `.svg` files, run `pip install fonttools` first. The 3D styles need Blender 4.2 or later.

## Check and preview

```bash
python3 $S/check.py README.md
python3 $S/render.py README.md shots --offline
```

`check.py` checks local links, missing images, alt text and image sizes. Add `--online` only if the linked URLs may be requested externally. `render.py` takes desktop, phone, light and dark screenshots. Its default mode sends the README text to GitHub's Markdown API using an authenticated `gh`; use that mode only for public content or when external transmission is authorized.

### Offline preview

Install the optional dependencies once (other image generation and checking commands do not need them):

```bash
python3 -m pip install markdown-it-py nh3
python3 $S/render.py README.md shots --offline
```

Offline mode supports common Markdown, tables, strikethrough, `picture` and local images inside the Git checkout (or the README directory tree when no Git checkout exists). It does not call the GitHub API, request remote images or fonts, or run scripts embedded in the README; remote badges may appear blank. Its layout approximates GitHub rather than matching the live page pixel for pixel. HTML hero files still use the original browser rendering path.

If browser discovery fails, point to an existing Chrome, Edge or Chromium executable:

```bash
README_DESIGN_BROWSER="/path/to/chrome" python3 $S/render.py README.md shots --offline
```

On Windows PowerShell, set `$env:README_DESIGN_BROWSER = "C:\Program Files\Google\Chrome\Application\chrome.exe"` (adjust the path).
