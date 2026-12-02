import sys, json, whisper
src, out, model_name = sys.argv[1], sys.argv[2], sys.argv[3]
m = whisper.load_model(model_name)
prompt = ("Wispr Flow just acquired a college app that students use to get into parties. It's called Doorlist. "
          "Wispr is making the smarter move and doubling down on distribution.")
r = m.transcribe(src, language="en", word_timestamps=True, initial_prompt=prompt, temperature=0.0, condition_on_previous_text=False)
words = [{"w": w["word"].strip(), "s": round(w["start"], 3), "e": round(w["end"], 3), "p": round(w.get("probability", 0), 3)}
         for seg in r["segments"] for w in seg["words"]]
json.dump({"text": r["text"], "words": words}, open(out, "w"), indent=1)
print(r["text"]); print(len(words), "words")
