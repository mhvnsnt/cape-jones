#!/usr/bin/env python3
"""Turn the show's grade library (production/pipeline/grades.py, ffmpeg filter chains)
into mspawn-world/assets/grades.json, so the world grades with the same grades the
episodes are finished with. Reads the chains as text; nothing is re-invented.

  python3 mspawn-world/tools/grades_to_json.py production/pipeline/grades.py mspawn-world/assets/grades.json

Each grade keeps the ffmpeg order: colorchannelmixer -> eq (saturation, contrast,
brightness) -> curves (all, r, g, b). unsharp is a finishing sharpen and is left to delivery.
"""
import ast, json, re, sys

src, out = sys.argv[1], sys.argv[2]
tree = ast.parse(open(src).read())
consts, registry, info = {}, {}, {}
for node in tree.body:
    if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
        name = node.targets[0].id
        if isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
            consts[name] = node.value.value
        elif isinstance(node.value, ast.JoinedStr):
            pass
        elif name == 'GRADES' and isinstance(node.value, ast.Dict):
            for k, v in zip(node.value.keys, node.value.values):
                registry[k.value] = consts.get(v.id, '') if isinstance(v, ast.Name) else (v.value if isinstance(v, ast.Constant) else '')
        elif name == 'GRADE_INFO' and isinstance(node.value, ast.Dict):
            for k, v in zip(node.value.keys, node.value.values):
                info[k.value] = [e.value for e in v.elts]

def parse(chain):
    g = {'mix': [1, 0, 0, 0, 1, 0, 0, 0, 1], 'saturation': 1.0, 'contrast': 1.0, 'brightness': 0.0, 'curves': {}}
    for f in [f for f in re.split(r",(?=[a-z]+=)", chain) if f]:
        name, _, args = f.partition('=')
        if name == 'colorchannelmixer':
            kv = dict(a.split('=') for a in args.split(':'))
            g['mix'] = [float(kv.get(k, 1.0 if k[0] == k[1] else 0.0)) for k in ('rr', 'rg', 'rb', 'gr', 'gg', 'gb', 'br', 'bg', 'bb')]
        elif name == 'eq':
            for a in args.split(':'):
                k, v = a.split('='); g[k] = float(v)
        elif name == 'curves':
            for k, pts in re.findall(r"(all|r|g|b)='([^']*)'", args):
                g['curves'][k] = [[float(x) for x in p.split('/')] for p in pts.split()]
    return g

grades = {k: parse(v) for k, v in registry.items()}
for k, v in grades.items():
    if k in info: v['label'], v['note'], v['use'] = info[k]
json.dump({'source': 'production/pipeline/grades.py', 'grades': grades}, open(out, 'w'), indent=1)
print(len(grades), 'grades ->', out)
