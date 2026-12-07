# HyperFrames videos

This repo holds [HyperFrames](https://hyperframes.heygen.com) video projects (HTML rendered to video).

- Projects: `my-video/` (each project has its own `CLAUDE.md` with commands and rules — read it before editing).
- Skills: `.claude/skills/` holds all 9 HyperFrames skills. Start at `/hyperframes` for any video work.
- New project: `npx hyperframes init <name> --skip-skills --skill=hyperframes --non-interactive`
- Run `npx hyperframes ...` commands from inside the project folder.
- Cloud sessions: set `NODE_USE_ENV_PROXY=1` so the CLI's model downloads (whisper, Parakeet) go through the HTTPS proxy.

# Tesseract by Mirage

`.claude/skills/tesseract-*` holds the six Tesseract skills: video, motion, design, 3d, audio and editor. They were installed with `npx skills add mirage-hq/Tesseract` and are pinned in `skills-lock.json`.

- CLI: `tsrct` 0.8.0 at `~/.local/share/Tesseract/bin/tsrct`. In a fresh container, run `scripts/install-tesseract-cli.sh` first. It downloads the release and verifies its SHA256 before installing.
- Rendering uses Mesa lavapipe (software Vulkan). For MP4, add `--encoder-backend external-ffmpeg-command --ffmpeg-path /usr/bin/ffmpeg` to `tsrct export`, because the Linux bundle has no H.264 encoder.
- Keep each project in its own folder with the `.tsrct` file, source assets, `Previews/` and the final render. `*.mp4` is gitignored, so add a final render with `git add -f`.
- `tesseract-setup-check/` is the install smoke test.
