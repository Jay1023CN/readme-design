<p align="center"><picture><source media="(max-width: 600px)" srcset="assets/hero-mobile.en.jpg"><img src="assets/hero.en.jpg" width="100%" alt="Two READMEs for the same plant-watering app. Before: a page of headings and bullet lists. After: sunlit potted plants and one line, which plant to water today"></picture></p>

# readme-design

**A Claude Code skill that turns your README into one people actually read.**

[简体中文](README.md) · English

First, tell Claude Code:

```text
Install this skill:
github.com/Jay1023CN/readme-design
```

Then open your project and say:

```text
Make this repo's README beautiful
```

Read both versions in full: [before](examples/jiaojiao/before.en.md) and [after](examples/jiaojiao/README.en.md).

## Pick a look you like

<a href="examples/huancheng/README.md"><img src="examples/huancheng/hero.en.svg" width="100%" alt="A transit map whose stations are build steps, with trains running along the lines"></a>

Lots of steps? Draw them as a transit map. The trains move.

<a href="examples/yehang/README.md"><img src="examples/yehang/hero.en.jpg" width="100%" alt="A frosted glass panel at night with three glowing dials"></a>

All about numbers? Make them dials glowing in the dark.

<a href="examples/stitch/README.md"><img src="examples/stitch/hero.jpg" width="100%" alt="The name Stitch knitted in cream wool on navy, with patterned borders"></a>

Something small and friendly? Knit the name into a sweater.

**[See all eighteen](examples/README.en.md)**, each with a complete README. Found one? Say “make my hero like the transit map”, and it swaps in your name, colours and content.

Most samples, and the skill's own instructions, are in Chinese. It writes in whatever language your project uses.

## It takes more than one draft

It studies your project, makes the hero image, and waits for your OK before writing the rest.

To push further, say “score and iterate for 5 rounds”. Each round changes one or two things, then a reviewer who didn't write it gives a score. Better versions stay, worse ones are rolled back. If you say it's ugly, it gets redone, whatever the score.

The [scoring sheet and reviewer prompt](references/iterate.md) are open for you to reuse (Chinese).

## Good to know

- **It won't commit on its own.** It edits the README and adds images. Committing waits for your word.
- **Ten styles only need Chrome or Edge.** The other eight need [Blender](https://www.blender.org/download/), which is free.
- **Scoring rounds use more of your quota.** For a quick fix, say “text only, no scoring”.
- **The samples were made on macOS.** Windows and Linux are untested, and fonts will differ.

---

<sub>[Manual install and scripts](references/manual.en.md) · [MIT](LICENSE) · Share your finished README in [Issues](https://github.com/Jay1023CN/readme-design/issues)</sub>
