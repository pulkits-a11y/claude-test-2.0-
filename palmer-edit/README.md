# Palmer Luckey edit: raw footage catalogue

The working reference for the Palmer Luckey edit ("This is the most dangerous man in Silicon Valley…", VO 79.8 s).

- `CATALOGUE.md`: every raw file from the Drive folder, shot by shot with file timestamps, quotes, burned-in logos and captions to watch for, the four photo folders, and at the end a **VO line → best clips** map.
- `transcripts/`: whisper (base.en) SRTs of every clip; `palmer_luckey_vo.words.srt` has word-level VO timings.
- `sources.tsv`: Drive file id → local path for all 35 media files and 139 photos.
- `bash scripts/fetch_raw.sh` downloads them into `raw/` and `photos/` (gitignored, about 3 GB).

Known issue: `anduril_reshaping_geopolitics.mp4` is corrupt in Drive (no moov atom); it needs a re-upload.
