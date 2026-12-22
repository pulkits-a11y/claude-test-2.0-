# kanye-edit

The catalogue for the user's Kanye West edit: the voiceover (ElevenLabs, 81.6 s, "From rapping with his jaw
wired shut ... I guess now we know.") and every clip in their Drive folder "Kanye west"
(`1L0lfhkTTEEL1cgfTlEa38Qg_jrNpq9MC`), watched in full and listed shot by shot.

- `CATALOGUE.md`: every video, what is in it and where (timestamps in the file), quality notes (resolution,
  burned-in captions, logos, watermarks), and at the end the voiceover line by line with the best clips for it.
- `transcripts/`: whisper (base.en) SRTs of every file with sound, the voiceover's included
  (`vo_elevenlabs.srt`). Song lyrics in the music videos and fan edits come out roughly.
- `sources.tsv`: Drive file id, local path, Drive title. `bash scripts/fetch_raw.sh` downloads them all into
  `raw/` (gitignored, about 7.1 GB, 36 files; the folder's two copies of the WSJ apology clip are one file).

The voiceover, as said (whisper's "Rockefeller" is Roc-A-Fella):

> From rapping with his jaw wired shut to beating Jay-Z for a Grammy to a $1.7 billion sneaker line, Kanye West
> had it all, until 2022, when he lost all of it to the only man who could ever beat him. Back in 2002, this
> college dropout walks into Roc-A-Fella in a pink polo, in front of street guys who want his beats, not him. So
> he calls the album "The College Dropout" and becomes a star overnight. And that's how it went. Every time
> somebody said no to Kanye West, he came back bigger. Nike said no to royalties, so he walked to Adidas, and
> Yeezy went nuclear. The 350s, the 700s, people camping outside stores for days, until almost a tenth of
> everything Adidas sold was Yeezy. At that point, the only person who could ever cancel Kanye was Kanye himself.
> And he does. He goes on an anti-Semitic rant for weeks and dares Adidas to drop him. So they drop him. Then in a
> week, Balenciaga's gone, Gap's gone, and $2 billion goes with him. For three years, the industry acts like he's
> dead. No brand wants its logo anywhere near him. But while the whole world stopped believing in Kanye West,
> Kanye never stopped believing in himself. So in January 2026, he takes out a full-page apology. Then he fills
> SoFi, goes home to Chicago, sells out Soldier Field twice, and breaks Beyoncé's record. That's what Kanye does
> when he doesn't win. I guess now we know.
