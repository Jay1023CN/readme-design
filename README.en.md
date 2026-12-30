<p align="center"><picture><source media="(max-width: 600px)" srcset="assets/hero-mobile.en.jpg"><img src="assets/hero.en.jpg" width="100%" alt="From # to gorgeous: your README, rewritten and scored"></picture></p>

# readme-design

**A Claude Code skill that makes your README clear and good-looking. Every version gets scored, and only the improvements stay.**

[简体中文](README.md) · English

Install it by telling Claude Code:

```text
Install github.com/Jay1023CN/readme-design as a skill
```

Then open your project and say:

```text
Polish this repo's README. Score and iterate for 5 rounds.
```

## Six styles, six complete READMEs

<p align="center">
<a href="examples/jiaojiao/README.md"><img src="assets/page-jiaojiao.jpg" width="49%" alt="Sunlit still life"></a>
<a href="examples/pocket-mine/README.md"><img src="assets/page-pocket-mine.jpg" width="49%" alt="Voxel world"></a>
<a href="examples/grumble/README.md"><img src="assets/page-grumble.jpg" width="49%" alt="Red-pen markup"></a>
<a href="examples/tide/README.md"><img src="assets/page-tide.jpg" width="49%" alt="Line engraving"></a>
<a href="examples/comma/README.md"><img src="assets/page-comma.jpg" width="49%" alt="Data as poster"></a>
<a href="examples/beamline/README.md"><img src="assets/page-beamline.jpg" width="49%" alt="Physical model"></a>
</p>

Open any of them and read top to bottom. The projects are made up; the art, layout and voice are designed as one set. The samples and the skill's own instructions are in Chinese, but it writes in whatever language your project uses.

## Before and after

One made-up tool, two READMEs. The first lists everything and tells you nothing. The second makes it clear this tool will insult you.

<a href="examples/grumble/README.md"><img src="assets/before-after.jpg" width="100%" alt="The Grumble README before and after"></a>

## How it works

1. **Look at the project first.** Does it run, what does it look like, who is reading?
2. **Start with the hero image.** It comes from something in your project, and you approve it before anything else is built.
3. **Change one or two things per round.** Judge the rendered page at desktop and phone widths, not the source.
4. **Let someone else score it.** A reviewer who didn't write it marks it out of 100. Worse versions are rolled back.
5. **You decide.** If you think it's ugly, it gets redone, whatever the score.

## Manual install

```bash
git clone https://github.com/Jay1023CN/readme-design ~/.claude/skills/readme-design
```

Start a new session and type `/readme-design`. If it shows up, you're set.

## Good to know

- It edits your README, adds images and keeps every version in `iterations/`. Say "don't commit" if you want to review first.
- More rounds use more of your quota. For a quick fix, say "text only, no scoring".
- Three of the styles are 3D and need Blender. The other three only need a browser.
- Scores help pick a version. They don't promise stars.

---

<sub>[MIT](LICENSE) · Made something with it? Share it in [Issues](https://github.com/Jay1023CN/readme-design/issues)</sub>
