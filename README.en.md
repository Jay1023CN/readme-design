# readme-design

**Redesign your GitHub README with Claude Code.** Use imagery from your project, make the first screen and setup easier to follow, and score each draft before keeping it.

[Install](#install-and-use) · [Examples](#design-examples) · [Workflow](#workflow) · [简体中文](README.md)

<a href="#design-examples"><img src="assets/readme-cover.jpg" width="100%" alt="Before and after for Jiaojiao, a fictional plant-watering app. A feature list becomes a sunlit plant illustration and a one-line promise."></a>

[Read the before](examples/jiaojiao/before.md) → [Read the after](examples/jiaojiao/README.md)

## Install and use

Install the skill in your personal Claude Code skills directory:

```bash
git clone https://github.com/Jay1023CN/readme-design ~/.claude/skills/readme-design
```

You can also tell Claude Code “Install the skill from github.com/Jay1023CN/readme-design.” Start a new session in your project, type `/readme-design`, and give it a task:

```text
Polish this repository’s README. Score and iterate for five rounds.
```

To update the skill, run `git pull` in its installation directory.

## Design examples

Open an image to read the full README. Each fictional project has its own cover, illustrations, and voice. The examples and skill instructions are in Chinese. The skill writes in your project’s language.

<p align="center">
<a href="examples/jiaojiao/README.md"><img src="examples/jiaojiao/hero.jpg" width="48%" alt="Jiaojiao · Sunlit still life"></a>
<a href="examples/pocket-mine/README.md"><img src="examples/pocket-mine/hero.jpg" width="48%" alt="Pocket Mine · Handheld world"></a>
</p>

<p align="center">
<a href="examples/grumble/README.md"><img src="examples/grumble/hero.jpg" width="48%" alt="Grumble · Red-pen markup"></a>
<a href="examples/tide/README.md"><img src="examples/tide/hero.jpg" width="48%" alt="Tide · Line engraving"></a>
</p>

<p align="center">
<a href="examples/comma/README.md"><img src="examples/comma/hero.jpg" width="48%" alt="Comma · Data poster"></a>
<a href="examples/beamline/README.md"><img src="examples/beamline/hero.jpg" width="48%" alt="Beamline · Physical model"></a>
</p>

See the [style catalogue](references/styles.md) for palettes, typography, and production notes in Chinese. The still life, handheld world, and physical model require Blender. The other three can be made in a browser.

## Workflow

1. **Read the project and plan the first screen.** Find what visitors need to know and where they need to click. Choose a cover from the project’s own material and approve it before laying out the page.
2. **Make small changes and check the render.** Change one or two things each round. Review light and dark layouts at desktop and phone widths.
3. **Review independently and choose a version.** A reviewer who did not write the draft scores it out of 100. Regressions are reverted, and you choose the final version. The reviewer prompt and score weights are in [Scoring and iteration](references/iterate.md), in Chinese.

Extra rounds use more of your quota, and drafts are saved to `iterations/`. For a quick edit, ask for “text only, no scoring.” The skill commits changes only when asked. Scores help you compare drafts.

## Standalone checks

`check.py` checks links, images, alt text, and image sizes. `render.py` captures light and dark screenshots at desktop and phone widths. It requires an authenticated `gh` and Chrome, Chromium, or Edge.

```bash
python3 ~/.claude/skills/readme-design/scripts/check.py README.en.md --online
python3 ~/.claude/skills/readme-design/scripts/render.py README.en.md shots
```

---

[MIT](LICENSE) · [Share your redesign in Issues](https://github.com/Jay1023CN/readme-design/issues) · [简体中文](README.md)
