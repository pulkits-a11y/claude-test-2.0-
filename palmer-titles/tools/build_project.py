"""Write the HyperFrames scenes (palmer, stark) and the root that plays them back to back.
usage (from palmer-titles/): python3 tools/build_project.py <data_dir>
<data_dir>/<version>.json comes from remotion-video/scripts/palmer/export_timeline.mjs
"""
import sys, os, json

here = os.path.dirname(os.path.abspath(__file__))
proj = os.path.dirname(here)
data_dir = sys.argv[1]
tpl = open(os.path.join(here, "scene_template.html")).read()
os.makedirs(os.path.join(proj, "compositions"), exist_ok=True)
scenes = []
for comp in ("palmer", "stark"):
    fn = os.path.join(data_dir, f"{comp}.json")
    if not os.path.exists(fn):
        print("missing data for", comp)
        continue
    data = json.load(open(fn))
    dur = data["dur"] / 30
    html = tpl.replace("__COMP__", comp).replace("__DUR__", f"{dur:.6f}").replace("__DATA__", json.dumps(data, separators=(",", ":")))
    open(os.path.join(proj, "compositions", f"{comp}.html"), "w").write(html)
    scenes.append((comp, dur))
    print("scene", comp, f"{dur:.3f}s", f"{len(html) / 1e6:.2f} MB")

t = 0.0
hosts = []
for i, (comp, dur) in enumerate(scenes):
    hosts.append(f'      <div id="{comp}" data-composition-id="{comp}" data-composition-src="compositions/{comp}.html" data-start="{t:.6f}" data-duration="{dur:.6f}" data-track-index="{i}" data-track-kind="graphics"></div>')
    t += dur
root = f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: #a9abab; }}
      #main {{ position: relative; width: 1920px; height: 1080px; background: #a9abab; }}
    </style>
  </head>
  <body>
    <!-- Palmer Luckey title sequence, both versions back to back:
         palmer (0-34.17 s): Palmer only, teal. stark (34.17-68.33 s): Palmer -> Tony Stark -> Iron Man, Stark pieces in colour. -->
    <div id="main" data-composition-id="main" data-start="0" data-duration="{t:.6f}" data-width="1920" data-height="1080">
{chr(10).join(hosts)}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
open(os.path.join(proj, "index.html"), "w").write(root)
print("root", f"{t:.3f}s")
