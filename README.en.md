<p align="center"><picture><source media="(max-width: 600px)" srcset="assets/hero-mobile.en.jpg"><img src="assets/hero.en.jpg" width="100%" alt="Make your README beautiful: a desk covered with printed READMEs, each in a different style"></picture></p>

# readme-design

**A Claude Code skill that makes your README clear and good-looking. Pick a style to build on. Every version gets scored, and only the improvements stay.**

[简体中文](README.md) · English

Tell Claude Code:

```text
Install this skill:
github.com/Jay1023CN/readme-design
```

Then open your project and say:

```text
Polish this repo's README.
Score and iterate for 5 rounds.
```

<p align="center"><picture><source media="(max-width: 600px)" srcset="assets/before-after-mobile.en.jpg"><img src="assets/before-after.en.jpg" width="100%" alt="The same project twice. Left: the old README, all text and parameter tables. Right: the new one, with a hero image and one clear sentence"></picture></p>

The same project, [before](examples/jiaojiao/before.md) and [after](examples/jiaojiao/README.md).

## Eighteen styles, eighteen complete READMEs

**All you need is a browser.** The first six are animated SVGs; saving SVG also needs `pip install fonttools`.

<p align="center">
<a href="examples/wangui/README.md"><img src="examples/wangui/hero.svg" width="49%" alt="Layered hills"></a> <a href="examples/manzhuan/README.md"><img src="examples/manzhuan/hero.svg" width="49%" alt="Vinyl record"></a>
<a href="examples/tide/README.md"><img src="examples/tide/hero.svg" width="49%" alt="Line engraving"></a> <a href="examples/huancheng/README.md"><img src="examples/huancheng/hero.svg" width="49%" alt="Transit map"></a>
<a href="examples/sunmao/README.md"><img src="examples/sunmao/hero.svg" width="49%" alt="Blueprint"></a> <a href="examples/lianxing/README.md"><img src="examples/lianxing/hero.svg" width="49%" alt="Star chart"></a>
<a href="examples/yizhan/README.md"><img src="examples/yizhan/hero.jpg" width="49%" alt="Postage stamps"></a> <a href="examples/yehang/README.md"><img src="examples/yehang/hero.jpg" width="49%" alt="Night glass"></a>
<a href="examples/dieyin/README.md"><img src="examples/dieyin/hero.jpg" width="49%" alt="Risograph print"></a> <a href="examples/comma/README.md"><img src="examples/comma/hero.jpg" width="49%" alt="Data as poster"></a>
</p>

**These also need [Blender](https://www.blender.org/download/), which is free.**

<p align="center">
<a href="examples/jiaojiao/README.md"><img src="examples/jiaojiao/hero.jpg" width="49%" alt="Sunlit still life"></a> <a href="examples/huozi/README.md"><img src="examples/huozi/hero.jpg" width="49%" alt="Brass movable type"></a>
<a href="examples/depths/README.md"><img src="examples/depths/hero.jpg" width="49%" alt="Paper-cut terrain"></a> <a href="examples/pocket-mine/README.md"><img src="examples/pocket-mine/hero.jpg" width="49%" alt="Handheld console"></a>
<a href="examples/stitch/README.md"><img src="examples/stitch/hero.jpg" width="49%" alt="Knitted yarn"></a> <a href="examples/sql-nights/README.md"><img src="examples/sql-nights/hero.jpg" width="49%" alt="Bookshelf"></a>
<a href="examples/beamline/README.md"><img src="examples/beamline/hero.jpg" width="49%" alt="Physical model"></a> <a href="examples/grumble/README.md"><img src="examples/grumble/hero.jpg" width="49%" alt="Red-pen markup"></a>
</p>

Each one opens a full README, with art, layout and voice designed as one set. The projects are made up. The samples and the skill's own instructions are in Chinese, but it writes in whatever language your project uses.

## See one you like? Make it yours

Every hero image comes from a small config. Here is a tea timer, using the engraving style and a silhouette of a cup:

<p align="center"><img src="assets/reuse.jpg" width="100%" alt="A steaming teacup engraved in rows of cream lines on dark brown, with the name steep"></p>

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

You don't have to write it. Tell Claude Code "make my project a hero like the stamps one" and it fills in the config, renders it and shows you. Every option is in the [style catalogue](references/styles.md) (Chinese).

Flow diagrams can match too. [驿站](examples/yizhan/README.md) shows its four steps as four stamps. When a flow has branches, this skill lays it out with [Archify](https://github.com/tt-a1i/archify), then recoloured to [match the hero](examples/_src/flow/flow-light.svg).

## Install it yourself

Prefer the terminal? Run:

```bash
mkdir -p ~/.claude/skills
cd ~/.claude/skills
git clone https://github.com/Jay1023CN/readme-design
```

Start a new session and type `/readme-design`. If it shows up, you're set. To update, run `git pull` in that folder.

## How it works

1. **Look at the project first.** Does it run, what does it look like, who is reading?
2. **Start with the hero image.** It comes from something in your project, and you approve it before anything else is built.
3. **Change one or two things per round.** Judge the rendered page at desktop and phone widths, not the source.
4. **Let someone else score it.** A reviewer who didn't write it marks it out of 100. Worse versions are rolled back.
5. **You decide.** If you think it's ugly, it gets redone, whatever the score.

The 100 points: clarity 20, first screen 20, order 15, install 15, looks 10, plain language 10, honesty 10.

The reviewer prompt and the full loop are in [scoring and iteration](references/iterate.md) (Chinese).

## Good to know

- It edits your README, adds images and keeps every version in `iterations/`. It won't commit unless you ask.
- More rounds use more of your quota. For a quick fix, say "text only, no scoring".
- The 3D styles need Blender 4.2 or later. The rest only need Chrome or Edge, plus `fonttools` if you want animated SVGs.
- The samples were made on macOS. On Windows or Linux a similar system font is used, so check the result.
- Scores help pick a version. They don't promise stars.

Three scripts also work on their own. `hero.py` turns a config into a hero image, section bar or button. `check.py` finds broken links, missing images, missing alt text and oversized files. `render.py` takes desktop, phone, light and dark screenshots in one go; it needs a logged-in `gh` plus Chrome or Edge.

```bash
S=~/.claude/skills/readme-design/scripts
python3 $S/hero.py hero.json hero.jpg
python3 $S/check.py README.md --online
python3 $S/render.py README.md shots
```

---

<sub>[MIT](LICENSE) · Made something with it? Share it in [Issues](https://github.com/Jay1023CN/readme-design/issues)</sub>
