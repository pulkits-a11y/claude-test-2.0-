"""Assemble the editable Tesseract project from the generator's output.

  1. create reel/WisprDoorlist.tsrct (1920x1080)
  2. package the two fonts and every asset in build/assets.json
  3. apply build/actions.json (one atomic batch)
  4. set blendMode "screen" on the glow layers listed in build/blend.json (checkout -> patch -> commit)
  5. project check

Run build4.py first. Usage: python3 make.py [--keep]   (--keep reuses an existing project file's assets: no)
"""
import json, os, subprocess, sys

ROOT = '/home/user/claude-test-2.0-/wispr-doorlist/reel'
WORK = ROOT + '/.tesseract-work'
BUILD = WORK + '/build'
PROJ = ROOT + '/WisprDoorlist.tsrct'
TSRCT = '/root/.local/share/Tesseract/bin/tsrct'
ENV = dict(os.environ, VK_ICD_FILENAMES='/usr/share/vulkan/icd.d/lvp_icd.json')
FONTS = [ROOT + '/source/fonts/Newsreader-VariableFont_opsz,wght.ttf',
         ROOT + '/source/fonts/Inter-VariableFont_opsz,wght.ttf',
         ROOT + '/source/fonts/Anton-Regular.ttf']


def run(args, log=None):
    r = subprocess.run([TSRCT] + args, env=ENV, capture_output=True, text=True)
    out = r.stdout + r.stderr
    if log:
        open(log, 'w').write(out)
    if r.returncode != 0:
        print(out[-3000:])
        raise SystemExit(f'failed: tsrct {" ".join(args[:2])}')
    return out


def main():
    tmp = PROJ + '.tmp'
    if os.path.exists(tmp):
        os.remove(tmp)
    run(['project', 'create', '--project', tmp, '--width', '1920', '--height', '1080'])
    for f in FONTS:
        run(['project', 'import-font', '--project', tmp, '--file', f])
    for aid, kind, path in json.load(open(BUILD + '/assets.json')):
        if kind == 'video':
            run(['project', 'import-video', '--project', tmp, '--file', path, '--asset-id', aid])
        else:
            run(['project', 'import-asset', '--project', tmp, '--file', path, '--asset-id', aid, '--kind', kind])
    out = run(['project', 'apply', '--project', tmp, '--actions', BUILD + '/actions.json'], BUILD + '/apply.log')
    res = json.loads(out[out.index('{'):])
    print('apply: applied', res.get('appliedActions'), 'warnings', res.get('warnings'))
    blend = json.load(open(BUILD + '/blend.json'))
    doc_path = BUILD + '/doc.json'
    run(['project', 'checkout', '--project', tmp, '--output', doc_path])
    doc = json.load(open(doc_path))
    hit = 0

    def walk(layers):
        nonlocal hit
        for L in layers:
            mode = blend.get(str(L.get('id')))
            if mode:
                L['blendMode'] = mode
                hit += 1
            if L.get('layers'):
                walk(L['layers'])

    walk(doc['composition']['layers'])
    assert hit == len(blend), (hit, len(blend))
    json.dump(doc, open(doc_path, 'w'))
    run(['project', 'commit', '--project', tmp, '--file', doc_path])
    chk = run(['project', 'check', '--project', tmp], BUILD + '/check.log')
    res = json.loads(chk[chk.index('{'):])
    print('check: valid', res.get('valid'), 'diagnostics', len(res.get('diagnostics', [])),
          'warnings', len(res.get('warnings', [])))
    for w in (res.get('diagnostics', []) + res.get('warnings', []))[:10]:
        print('  ', json.dumps(w)[:300])
    os.replace(tmp, PROJ)
    print('project', PROJ, round(os.path.getsize(PROJ) / 1e6, 1), 'MB; screen layers', hit)


if __name__ == '__main__':
    main()
