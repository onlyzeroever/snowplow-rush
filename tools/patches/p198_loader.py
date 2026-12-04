# FRONT LOADER step (balance pass, Dec 5). With the linear ladder (p195) a brand-new Loader cleared ~10% slower than a
# maxed Super Plow (88 px x 80 vs 92 px x 85), so buying it felt like losing your upgrades (tester, Dec 4: "when you swap
# vehicles it resets your upgrades"). Base speed 80 -> 87 and its SPEED upgrades +8% -> +4% in total: a new Loader now
# clears about as fast as a maxed Super (-2%), and a maxed Loader about as fast as a new Snowcat (-2%). Every other
# machine already steps up or level (power = blade width x speed). Harbour arrival (job checker): 1.10 -> 1.01 of the
# clock, maxed 0.89 -> 0.85.
import sys
f=sys.argv[1];s=open(f,encoding='utf-8').read()
def rep(a,b_,cnt=1):
    global s;assert s.count(a)==cnt,(a[:90],s.count(a));s=s.replace(a,b_)
rep("{id:'loader', name:'FRONT LOADER',cost:2.5e6, width:52, speed:80, value:7.5}","{id:'loader', name:'FRONT LOADER',cost:2.5e6, width:52, speed:87, value:7.5}")
rep("loader:[1.08,1.06]","loader:[1.04,1.06]")
open(f,'w',encoding='utf-8').write(s)
print('p198 Front Loader: base speed 87, SPEED upgrades +4% (bought Loader ~ maxed Super)')
