# MONSTER TRUCK fits its own box (Dec 6; Alex: "whatever the pros would do"). Its tyres were drawn out to +-20 px while
# its collision box was +-11 (p195 CSPEC; +-12 before), so its wheels sank up to 9 px into parked cars, planters, bins and
# the map edge (playthrough review, Dec 5). Every other ground machine is within 1-6 px. The pros' rule: what you see is
# what you hit, with a pixel or two of give. A box out to the tyres (+-20) would be 40 px wide and can't pass the maps'
# 35 px gaps (job checker, Monster Truck as a ride: 21 jobs CAN'T REACH at +-19, one already at +-15), so:
#  - the tyres tuck 4 px under the body (outer edge +-16; the body is drawn over their inner edge, as a monster truck
#    looks from above) and the exhaust stacks move onto the body's edge; 40 -> 32 px wide (Alex, Nov 19, found the
#    Monster Truck "a little TOO big" on the smaller maps);
#  - the box grows to +-14 x +-16 (2 px of give at the sides, 1 px front and back, like the Tractor and Truck).
# Reach on every job: unchanged except tennis 100 -> 97.3%, sledhill 99.8 -> 99.0, gondola 99.6 -> 99.2, maple 99.9 -> 99.5.
import sys
f=sys.argv[1];s=open(f,encoding='utf-8').read()
def rep(a,b_,cnt=1):
    global s;assert s.count(a)==cnt,(a[:90],s.count(a));s=s.replace(a,b_)
rep("tyre(ox-20,oy-17);tyre(ox+9,oy-17);tyre(ox-20,oy+2);tyre(ox+9,oy+2);",
    "tyre(ox-16,oy-17);tyre(ox+5,oy-17);tyre(ox-16,oy+2);tyre(ox+5,oy+2);")
rep("for(const ex of [x-2,x+16])", "for(const ex of [x,x+14])", 2)
rep("monster:{hw:11,hh:14}", "monster:{hw:14,hh:16}")
open(f,'w',encoding='utf-8').write(s)
print('p199 Monster Truck: tyres tucked to +-16, box +-14 x +-16')
