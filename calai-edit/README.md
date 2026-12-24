# calai-edit

The catalogue for the user's Cal AI edit: the voiceover (ElevenLabs, 84 s, "This is the smartest kid in Silicon Valley ... That's not
marketing anymore, that's a trend.") and every clip in their Drive folder (`1OR3gNdQMjLSZ3rsAe3h3mt6yIwh2TCfv`), watched in full. The film
is **horizontal, 1920x1080**, and about **Alfie Dickens**, who ran Cal AI's influencer marketing: his podcast interview is the main file.

- `CATALOGUE.md`: read it before cutting any part of the edit. First every second of Alfie there is, then each file with its shots, times,
  quotes, captions and logos, then what the folder lacks, the script's facts to watch, and the voiceover line by line with the best clips.
- `storyboard/`: the same map as pictures, six pages, four frames for each line, first choice in yellow. `picks.txt` lists them;
  `python3 scripts/storyboard.py` redraws the pages.
- `transcripts/`: whisper (base.en) SRTs of every file. `vo_elevenlabs.srt` is the voiceover by phrase, `vo_words.srt` by word (up to 0.7 s off). Songs come out
  roughly. Whisper hears Cal AI as "Kalei", Yadegari as "Yaudigari", influencers as "influences" and Hyrox as "high rocks".
- `sources.tsv`: Drive file id, local path, Drive title. `bash scripts/fetch_raw.sh` downloads them all into `raw/` (gitignored, 7.2 GB,
  23 files, under a minute).

Thirteen of the 23 files are upright phone video. They go in frames of their own (a phone, a card, several side by side), never cropped to 16:9.
