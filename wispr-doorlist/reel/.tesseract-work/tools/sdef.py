import json,sys
d=json.load(open(sys.argv[1]))
defs=d['$defs']
def short(p):
    if '$ref' in p: return p['$ref'].split('/')[-1]
    if 'anyOf' in p: return '|'.join(short(x) for x in p['anyOf'])
    if 'enum' in p: return 'enum'+str(p['enum'])
    if 'const' in p: return 'const:'+str(p['const'])
    t=p.get('type','?')
    if t=='array' and 'items' in p: return 'array<'+short(p['items'])+'>'
    return str(t)
for name in sys.argv[2:]:
    m=defs[name]
    print('==',name, '-', (m.get('description') or '')[:300].replace('\n',' '))
    req=set(m.get('required',[]))
    for k,p in (m.get('properties') or {}).items():
        desc=(p.get('description') or '').replace('\n',' ')
        lim=''.join(f' {x}={p[x]}' for x in ('minimum','maximum','default') if x in p)
        print(f"  {'*' if k in req else ' '}{k}: {short(p)}{lim}  {desc[:200]}")
