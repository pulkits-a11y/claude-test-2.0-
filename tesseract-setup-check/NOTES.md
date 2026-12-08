# Tesseract setup check

Smoke test from setting up Tesseract by Mirage (CLI `tsrct` 0.8.0, Linux x86_64,
Mesa lavapipe software Vulkan) in a Claude Code cloud container.

- `SetupCheck.tsrct` is the editable project. Two rectangle layers: the card fades in, the accent rotates 0°→180°.
- `Previews/` holds the native preview frame at 1.5 s and an 8-tile filmstrip.
- `SetupCheck.mp4` is the H.264 export: 1920×1080, 30 fps, 3.0 s, 90 frames.

The Linux bundle has no H.264 encoder. Export MP4 through the system FFmpeg:

    tsrct export --project SetupCheck.tsrct --output SetupCheck.mp4 \
      --encoder-backend external-ffmpeg-command --ffmpeg-path /usr/bin/ffmpeg

In a fresh container, reinstall the CLI with `scripts/install-tesseract-cli.sh`.
