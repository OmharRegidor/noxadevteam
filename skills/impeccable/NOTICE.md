# NOTICE: impeccable

Vendored from [pbakaus/impeccable](https://github.com/pbakaus/impeccable) by Paul Bakaus.

- **Upstream commit:** `df3a4abe7d0840d5f60324812c432e00b66a4e75` (2026-10-30), skill version 4.8.0, engine 0.1.18
- **Path upstream:** `.claude/skills/impeccable/`
- **License:** Apache License 2.0, see `LICENSE.txt`. Copyright Paul Bakaus.
- **Upstream third-party notice:** `reference/ios.md` and `reference/android.md` are distilled from
  [ehmo/platform-design-skills](https://github.com/ehmo/platform-design-skills) (MIT, by ehmo).

## The engine binary

`scripts/impeccable` is a shell launcher. It does not ship a binary here: on first run it downloads
the engine for the machine from `https://github.com/pbakaus/impeccable/releases` (tag
`engine-v<VERSION>`) into `~/.impeccable/`, and checks it against the SHA-256 digests in
`scripts/engine-checksums.txt` before running it. Set `IMPECCABLE_BIN` to use a preinstalled engine.
No Node is needed.

## Local modifications

None. Files are byte-identical to upstream; only `LICENSE.txt` and this `NOTICE.md` were added.

To refresh: re-copy `.claude/skills/impeccable/` from upstream, keep these two files, and update the
commit SHA and versions above.
