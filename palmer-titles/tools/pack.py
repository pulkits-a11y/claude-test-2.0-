"""Pack the project as one self-contained folder or zip: the scenes, root, scripts and only the images and fonts
the two scenes load (copied, not linked), so it opens anywhere with `npx hyperframes preview`.
usage (from palmer-titles/): python3 tools/pack.py <out.zip | out_dir>
"""
import sys, os, json, shutil, zipfile

here = os.path.dirname(os.path.abspath(__file__))
proj = os.path.dirname(here)
out = sys.argv[1]
A = os.path.join(proj, "assets", "palmer")

used = {f"tex/{n}" for n in ["paper.jpg", "crumple.jpg"] + [f"grain{v}.png" for v in range(4)] + [f"scratch{v}.png" for v in range(3)]}
used |= {f"fonts/{n}" for n in os.listdir(os.path.join(A, "fonts"))}
for comp in ("palmer", "stark"):
    d = json.load(open(os.path.join(here, "data", f"{comp}.json")))
    for k in d["srcs"]:
        s = k.split("|")
        if s[0] == "face":
            used.add(f"faces/{s[1]}{'_' + s[3] if s[3] else ''}_{s[2]}.webp")
        elif s[0] in ("hero", "hw"):
            used.add(f"hw/{s[1]}_{s[2]}.jpg")
        elif s[0] == "tex":
            used.add(f"tex/{s[1] if s[1] in ('dots', 'ribbed') else 'crumple'}.jpg")
    for st in d["states"]:
        if st.get("b"):
            used.add(f"faces/{st['b'][0]}_{st['b'][1]}.webp")
    for sk in d["sketches"]:
        used.add(f"hw/{sk['id']}_sk.jpg")
missing = sorted(u for u in used if not os.path.exists(os.path.join(A, u)))
if missing:
    sys.exit(f"missing assets: {missing}")

files = ["index.html", "README.md", "CLAUDE.md", "AGENTS.md", "hyperframes.json", "meta.json", "package.json",
         "compositions/palmer.html", "compositions/stark.html", "scripts/render.sh",
         "tools/build_project.py", "tools/scene_template.html", "tools/pack.py", "tools/data/palmer.json", "tools/data/stark.json"]
entries = [(os.path.join(proj, f), f) for f in files] + [(os.path.join(A, u), f"assets/palmer/{u}") for u in sorted(used)]
root = "palmer-titles"
if out.endswith(".zip"):
    with zipfile.ZipFile(out, "w", zipfile.ZIP_STORED) as z:  # images are already compressed
        for src, rel in entries:
            z.write(src, f"{root}/{rel}")
else:
    for src, rel in entries:
        dst = os.path.join(out, root, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)
size = sum(os.path.getsize(s) for s, _ in entries)
print(f"packed {len(entries)} files ({len(used)} assets), {size / 1e6:.0f} MB -> {out}")
