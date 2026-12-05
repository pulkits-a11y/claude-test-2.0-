# HyperFrames videos

This repo holds [HyperFrames](https://hyperframes.heygen.com) video projects (HTML rendered to video).

- Projects: `my-video/`, `ashton-dots/`, `palmer-titles/` (each project has its own `CLAUDE.md` with commands and rules — read it before editing).
- `ashton-dots/`: the "insider trading" polaroid camera move (1080x1920, 8 s). `PROMPT.md` holds the full build spec; `bash scripts/render_blur.sh` renders it with motion blur (4 offset 240 fps passes averaged by ffmpeg). The same scene is the `AshtonDots` composition in `remotion-video/`.
- `palmer-titles/`: the Palmer Luckey title sequence (Parasyte: The Grey style), both versions back to back (68.3 s): Palmer only, then Palmer turning into Tony Stark and Iron Man. Its scenes are generated from `remotion-video/src/PalmerTitles` (compositions `PalmerTitles` and `PalmerStark`); edit there, then re-export and rebuild as its `README.md` says.
- `BuffettOracle` (in `remotion-video/`): the Warren Buffett "greatest investor of all time / Oracle of Omaha / worth $150 billion" motion graphic (1920x1080, 8.5 s), rebuilt from an Instagram reel's glow-text, tile-collage and paint-spill section. From `remotion-video/`: `node scripts/buffett/bundle.mjs <dir>`, then `python3 -I scripts/buffett/render_buffett.py <dir> <work> out.mp4` renders it with motion blur (sub-frames averaged; `post_collage.py` adds the collage's curved screen). `scripts/buffett/mix_audio.py` builds its sound mix (`public/buffett/audio/mix.wav`).
- `remotion-video/`: a [Remotion](https://www.remotion.dev) project (React rendered to video), scaffolded with `npx create-video@latest --hello-world --skills`. Its 13 Remotion agent skills are in `remotion-video/.agents/skills` (linked from `.claude/skills`); start at `/remotion-best-practices`. Run `npm install` there first in a fresh session.
- Skills: `.claude/skills/` holds all 9 HyperFrames skills. Start at `/hyperframes` for any video work.
- New project: `npx hyperframes init <name> --skip-skills --skill=hyperframes --non-interactive`
- Run `npx hyperframes ...` commands from inside the project folder.
- Cloud sessions: set `NODE_USE_ENV_PROXY=1` so the CLI's model downloads (whisper, Parakeet) go through the HTTPS proxy.
