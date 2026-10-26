# NOTICE: video-to-superprompt

Vendored from [MengTo/Skills](https://github.com/MengTo/Skills) by Meng To.

- **Upstream commit:** `a45892d2fdadab75b31fb16abecc02f101b31c43` (2026-10-26)
- **Path upstream:** `agent-skills/codex/video-to-superprompt/`
- **License:** MIT, see `LICENSE.txt`. Copyright (c) 2026 Meng To.

## Local modifications

Left out the `demo/` and `agents/` folders (about 15 MB of demo media and another tool's agent config). Frame output moved from `/tmp/video-frames` to `"$RUN_DIR"/video-frames` (the run's scratchpad or `.noxa/<slug>/artifacts/`), per Noxa's video-capture convention.

To refresh: re-copy from upstream, re-apply the modifications above, and update the commit SHA.
