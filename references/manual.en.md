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
python3 $S/check.py README.md --online
python3 $S/render.py README.md shots
```

`check.py` finds broken links, missing images, missing alt text and oversized files. `render.py` takes desktop, phone, light and dark screenshots. It needs a logged-in `gh` and sends your README to GitHub to be rendered.
