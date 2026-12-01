"""Copy the prepared library into remotion-video/public/palmer and write src/PalmerTitles/assets.json.
usage: python3 -I sync_assets.py <libdir> <remotion-video dir>
"""
import sys, os, glob, json, shutil, re
lib, rv = sys.argv[1:3]
pub = os.path.join(rv, "public", "palmer")
for sub in ("faces", "hw", "tex", "fonts"):
    os.makedirs(os.path.join(pub, sub), exist_ok=True)

def sync(src, dst):
    if not os.path.exists(dst) or os.path.getmtime(src) > os.path.getmtime(dst) or os.path.getsize(src) != os.path.getsize(dst):
        shutil.copy2(src, dst)

faces = {}
for f in sorted(glob.glob(f"{lib}/faces/*.webp")):
    b = os.path.basename(f)
    m = re.match(r"(.+?)_(eyes|mouth)_(ph|sk|ink|ht|col)\.webp$", b)
    if m:
        fid, reg, t = m.groups()
        faces.setdefault(fid, {"t": [], "eyes": [], "mouth": []})[reg].append(t)
    else:
        m = re.match(r"(.+?)_(ph|sk|ink|ht|col)\.webp$", b)
        if not m:
            continue
        fid, t = m.groups()
        faces.setdefault(fid, {"t": [], "eyes": [], "mouth": []})["t"].append(t)
    sync(f, os.path.join(pub, "faces", b))
# drop faces that only have region files (need a base image)
faces = {k: v for k, v in faces.items() if v["t"]}
hw = {}
for f in sorted(glob.glob(f"{lib}/hw/*.jpg")):
    b = os.path.basename(f)
    m = re.match(r"(.+?)_(ph|sk|ink|col)\.jpg$", b)
    if m:
        hw.setdefault(m.group(1), []).append(m.group(2))
        sync(f, os.path.join(pub, "hw", b))
for f in glob.glob(f"{lib}/tex/*"):
    sync(f, os.path.join(pub, "tex", os.path.basename(f)))
for f in glob.glob(f"{lib}/fonts/*.ttf"):
    sync(f, os.path.join(pub, "fonts", os.path.basename(f)))
out = {"faces": faces, "hw": hw}
os.makedirs(os.path.join(rv, "src", "PalmerTitles"), exist_ok=True)
json.dump(out, open(os.path.join(rv, "src", "PalmerTitles", "assets.json"), "w"), indent=0)
print("faces", len(faces), "with eyes", sum(1 for v in faces.values() if v["eyes"]), "with mouth", sum(1 for v in faces.values() if v["mouth"]), "hw", len(hw))
