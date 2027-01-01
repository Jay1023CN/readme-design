# readme-design

**Redesign your GitHub README with Claude Code.** Use imagery from your project, make the first screen and setup easier to follow, and score drafts to see which version works best.

[Install](#install-and-use) · [Examples](#design-examples) · [Workflow](#workflow) · [简体中文](README.md)

<picture>
<source media="(max-width: 600px)" srcset="assets/hero-mobile.en.jpg">
<img src="assets/readme-cover.en.jpg" width="100%" alt="Before and after for Drip, a fictional watering app. A feature list becomes an illustration and one line about which plant to water today.">
</picture>

[Read the before](examples/jiaojiao/before.en.md) → [Read the after](examples/jiaojiao/README.en.md)

## Install and use

Tell Claude Code:

```text
Install this skill:
github.com/Jay1023CN/readme-design
```

Then open your project and say “Make this repo’s README beautiful.” You can also invoke the skill with `/readme-design`.

[Manual installation, updates, and standalone checks](references/manual.en.md)

## Design examples

Open an image to read the full README. These are fictional projects.

<a href="examples/huancheng/README.md"><img src="examples/huancheng/hero.en.svg" width="100%" alt="A transit map whose stations are build steps, with trains running along the lines"></a>

<p align="center">
<a href="examples/yehang/README.md"><img src="examples/yehang/hero.en.jpg" width="48%" alt="A frosted glass panel at night with three glowing dials"></a>
<a href="examples/stitch/README.md"><img src="examples/stitch/hero.jpg" width="48%" alt="The name Stitch knitted in cream wool on navy, with patterned borders"></a>
</p>

**[See all eighteen styles](examples/README.en.md)**. Say “make my hero like the transit map” to use your own name, colors, and content. The [style catalogue](references/styles.md) covers palettes, type, and production. Most examples and the skill instructions are in Chinese. The skill writes in your project’s language.

## Workflow

1. **Read the project and plan the first screen.** Find what visitors need to know and choose a cover from the project’s own material. Approve the cover before laying out the page.
2. **Make small changes and check the render.** For a deeper edit, ask to “score and iterate for five rounds.” Each round changes one or two things and checks light and dark layouts at desktop and phone widths.
3. **Review independently and choose a version.** A reviewer who did not write the draft scores it out of 100. Regressions are reverted, and you choose the final version. The [scoring sheet and reviewer prompt](references/iterate.md) are available in Chinese.

## Good to know

- The skill edits the README and adds images. It commits changes only when asked.
- Ten styles only need Chrome or Edge. The other eight need [Blender](https://www.blender.org/download/), which is free.
- Preview a private or unpublished README [offline](references/manual.en.md#offline-preview), without sending its text to GitHub.
- Scoring rounds use more of your quota. For a quick edit, ask for “text only, no scoring.”
- The samples were made on macOS. Windows and Linux are untested, and fonts may differ.

---

[MIT](LICENSE) · [Share your redesign in Issues](https://github.com/Jay1023CN/readme-design/issues) · [简体中文](README.md)
