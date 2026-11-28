# Economy sim (tools/sim ladder3, 6 seeds, typical player) for a machine ladder given as blade widths in px.
#   python3 ladder_run.py <label> '<json>'  json: ladder={id:[px_new, px_max]}, clock={area:f}, combo={id:f}, speed={id:f}
import sys, json, statistics as st
sys.path.insert(0, '/home/claude/snowplow-rush/tools/sim')
import ladder3 as L, econ10 as e
label = sys.argv[1]; O = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
LAD = O.get('ladder', {}); CL = O.get('clock', {}); CB = O.get('combo', {}); SP = O.get('speed', {})
TODAY = {'super': [80, 104], 'loader': [104, 110], 'snowcat': [88, 110], 'rotary': [96, 120], 'icebreaker': [124, 156]}
TODAY.update(LAD)
def cells(px): return px / 2
for k, f in CB.items(): L.COMBO[k] = L.COMBO.get(k, 1.7) * f
for t in L.GAME_TOOLS:
    if t['id'] in ('super', 'snowcat', 'rotary'):
        t['width'] = cells(TODAY[t['id']][0]); t['speed'] = t['speed'] * SP.get(t['id'], 1)
    if t['id'] == 'snowcat': t['cost'] = 6.5e6
    if t['id'] == 'rotary': t['cost'] = 18e6
loader = dict(name='FRONT LOADER', cost=2.5e6, width=cells(TODAY['loader'][0]), speed=80 * SP.get('loader', 1), value=7.5)
ice = dict(name='ICEBREAKER', cost=180e6, width=cells(TODAY['icebreaker'][0]), speed=132 * SP.get('icebreaker', 1), value=18)
wc = {k: v[1] / v[0] for k, v in TODAY.items()}
caps = {'super': (1.15, wc['super'], 6.5e6), 'loader': (1.08, wc['loader'], 6.5e6), 'snowcat': (max(1.06, 0.97 * 104 / 92), wc['snowcat'], 18e6),
        'rotary': (1.15, wc['rotary'], 72e6), 'icebreaker': (1.15, wc['icebreaker'], 180e6 * 4)}
for j in e.JOBS:
    if j['area'] in CL: j['time'] = j['time'] * CL[j['area']]
R, ids = L.go(loader, ice, caps=caps, seeds=O.get('seeds', 6))
m = lambda f: st.mean(f(r) for r in R)
print(json.dumps(dict(label=label, runs=round(m(lambda r: r['runs'])), north=round(m(lambda r: r['north'])), rep=round(m(lambda r: r['rep'])), maxgap=round(m(lambda r: r['maxgap'])),
      areas={a: round(m(lambda r: r['areas'][a])) for a in e.AREA_SEQ}, bought={k: round(st.mean(r['ev'][k] for r in R if k in r['ev'])) for k in ids if any(k in r['ev'] for r in R)})))
