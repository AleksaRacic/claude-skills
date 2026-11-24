# claude-skills

My personal Claude Code skills and agents.

| Name | Kind | What it does |
|---|---|---|
| [making-learning-videos](skills/making-learning-videos/SKILL.md) | skill | Explains a topic as a narrated Manim video. Covers scaffolding a project (`ttviz` + `render.py`), writing episodes, and rendering and narrating them. |
| [pfe-drive-assistant](agents/pfe-drive-assistant.md) | agent | Google Drive, Docs and Gmail work for PFE through the `gws` CLI. |

## Install

`install.sh` symlinks everything into `~/.claude`, so edits made in this repo take effect right away:

```bash
./install.sh
```

It skips any entry that already exists in `~/.claude`. Remove the old copy first if you want the symlink.
