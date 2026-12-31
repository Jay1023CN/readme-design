<p align="center"><picture><source media="(max-width: 600px)" srcset="assets/hero-mobile.en.jpg"><img src="assets/hero.en.jpg" width="100%" alt="Make your README beautiful: a desk covered with printed READMEs, each in a different style"></picture></p>

# readme-design

**A Claude Code skill that makes your README clear and good-looking. Pick a style to build on. Every version gets scored, and only the improvements stay.**

[简体中文](README.md) · English

## Fourteen styles, fourteen complete READMEs

<p align="center">
<a href="examples/jiaojiao/README.md"><img src="assets/page-jiaojiao.jpg" width="49%" alt="Sunlit still life"></a>
<a href="examples/huozi/README.md"><img src="assets/page-huozi.jpg" width="49%" alt="Brass movable type"></a>
<a href="examples/yehang/README.md"><img src="assets/page-yehang.jpg" width="49%" alt="Night glass"></a>
<a href="examples/depths/README.md"><img src="assets/page-depths.jpg" width="49%" alt="Paper-cut terrain"></a>
<a href="examples/pocket-mine/README.md"><img src="assets/page-pocket-mine.jpg" width="49%" alt="Handheld console"></a>
<a href="examples/stitch/README.md"><img src="assets/page-stitch.jpg" width="49%" alt="Knitted yarn"></a>
<a href="examples/sql-nights/README.md"><img src="assets/page-sql-nights.jpg" width="49%" alt="Bookshelf"></a>
<a href="examples/tide/README.md"><img src="assets/page-tide.jpg" width="49%" alt="Line engraving"></a>
<a href="examples/yizhan/README.md"><img src="assets/page-yizhan.jpg" width="49%" alt="Postage stamps"></a>
<a href="examples/beamline/README.md"><img src="assets/page-beamline.jpg" width="49%" alt="Physical model"></a>
<a href="examples/grumble/README.md"><img src="assets/page-grumble.jpg" width="49%" alt="Red-pen markup"></a>
<a href="examples/dieyin/README.md"><img src="assets/page-dieyin.jpg" width="49%" alt="Risograph print"></a>
<a href="examples/comma/README.md"><img src="assets/page-comma.jpg" width="49%" alt="Data as poster"></a>
<a href="examples/huancheng/README.md"><img src="assets/page-huancheng.jpg" width="49%" alt="Transit map"></a>
</p>

Open any of them and read top to bottom. The projects are made up; the art, layout and voice are designed as one set. The samples and the skill's own instructions are in Chinese, but it writes in whatever language your project uses.

To see the difference, compare one project [before](examples/jiaojiao/before.md) and [after](examples/jiaojiao/README.md).

## See one you like? Make it yours

None of these are one-off pictures. Each hero image comes from a small config. Change the name, colours and content:

```json
{
  "style": "lines",
  "name": "Rainfall",
  "ink": "#2a1f33",
  "paper": "#f3e3dc"
}
```

You don't have to write it. Tell Claude Code "make my project a hero like the stamps one" and it fills in the config, renders it and shows you. Every option is in the [style catalogue](references/styles.md) (Chinese).

## Install and use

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

Or install it yourself:

```bash
git clone https://github.com/Jay1023CN/readme-design ~/.claude/skills/readme-design
```

Start a new session and type `/readme-design`. If it shows up, you're set. To update, run `git pull` in that folder.

## How it works

1. **Look at the project first.** Does it run, what does it look like, who is reading?
2. **Start with the hero image.** It comes from something in your project, and you approve it before anything else is built.
3. **Change one or two things per round.** Judge the rendered page at desktop and phone widths, not the source.
4. **Let someone else score it.** A reviewer who didn't write it marks it out of 100. Worse versions are rolled back.
5. **You decide.** If you think it's ugly, it gets redone, whatever the score.

| Clarity | First screen | Structure | Install | Craft | Language | Facts |
|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| 20 | 20 | 15 | 15 | 10 | 10 | 10 |

The reviewer prompt and the full loop are in [scoring and iteration](references/iterate.md) (Chinese).

## Good to know

- It edits your README, adds images and keeps every version in `iterations/`. It won't commit unless you ask.
- More rounds use more of your quota. For a quick fix, say "text only, no scoring".
- Eight of the fourteen styles are 3D and need Blender 4.2 or later. The other six only need Chrome or Edge.
- The samples were made on macOS. On Windows or Linux a similar system font is used, so check the result.
- Scores help pick a version. They don't promise stars.

Three scripts also work on their own. `hero.py` turns a config into a hero image, section bar or button. `check.py` finds broken links, missing images, missing alt text and oversized files. `render.py` takes desktop, phone, light and dark screenshots in one go; it needs a logged-in `gh` plus Chrome or Edge.

```bash
python3 ~/.claude/skills/readme-design/scripts/hero.py hero.json hero.jpg
python3 ~/.claude/skills/readme-design/scripts/check.py README.md --online
python3 ~/.claude/skills/readme-design/scripts/render.py README.md shots
```

---

<sub>[MIT](LICENSE) · Made something with it? Share it in [Issues](https://github.com/Jay1023CN/readme-design/issues)</sub>
