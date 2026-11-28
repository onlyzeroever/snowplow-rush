# Blade-shrink variants on the shipped ladder (ladder3_keepsuper_wide: Loader 2.5M 52w/80sp, Snowcat 6.5M, Rotary 18M,
# Icebreaker 180M 62w/132sp, Super caps 1.15/1.30). Usage: python3 shrink.py <label> '<json opts>'
#   opts: scale={id: factor} on blade width (cells, before upgrades); clock={area: factor} on job time;
#         value={id: factor} on coins per cell; seeds=N
import sys, os, json, copy, statistics as st
sys.path.insert(0, '/home/claude/snowplow-rush/tools/sim')
import ladder3 as L
import econ10 as e
label = sys.argv[1]; O = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
SC = O.get('scale', {}); CL = O.get('clock', {}); VA = O.get('value', {}); CB = O.get('combo', {})
for k, f in CB.items():
    L.COMBO[k] = L.COMBO.get(k, 1.7) * f
for t in L.GAME_TOOLS:
    if t['id'] in SC: t['width'] = round(t['width'] * SC[t['id']], 2)
    if t['id'] in VA: t['value'] = t['value'] * VA[t['id']]
loader = dict(name='FRONT LOADER', cost=2.5e6, width=round(52 * SC.get('loader', 1), 2), speed=80, value=7.5 * VA.get('loader', 1))
ice = dict(name='ICEBREAKER', cost=180e6, width=round(62 * SC.get('icebreaker', 1), 2), speed=132, value=18 * VA.get('icebreaker', 1))
for t in L.GAME_TOOLS:
    if t['id'] == 'snowcat': t['cost'] = 6.5e6
    if t['id'] == 'rotary': t['cost'] = 18e6
caps = {'snowcat': (max(1.06, 0.97 * 104 / 92), 1.25, 18e6), 'rotary': (1.15, 1.25, 72e6), 'loader': (1.08, 1.06, 6.5e6), 'super': (1.15, 1.30, 6.5e6)}
jobs = {}
for j in e.JOBS:
    if j['area'] in CL: jobs[j['id']] = dict(time=j['time'] * CL[j['area']])
if jobs:
    # econ applies cfg['jobs'] overrides; make sure the job table carries them
    for j in e.JOBS:
        if j['id'] in jobs: j['time'] = jobs[j['id']]['time']
R, ids = L.go(loader, ice, caps=caps, seeds=O.get('seeds', 6))
m = lambda f: st.mean(f(r) for r in R)
out = dict(label=label, runs=m(lambda r: r['runs']), hours=m(lambda r: r['runs']) * 1.5 / 60, north=m(lambda r: r['north']), rep=m(lambda r: r['rep']),
           maxgap=m(lambda r: r['maxgap']), areas={a: round(m(lambda r: r['areas'][a])) for a in e.AREA_SEQ},
           bought={k: round(st.mean(r['ev'][k] for r in R if k in r['ev'])) for k in ids if any(k in r['ev'] for r in R)})
print(json.dumps(out))
