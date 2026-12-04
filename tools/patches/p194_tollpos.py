# Road fees (Holiday Retreat, Stadium): the barrier and its price tag were placed with the map's old y values, so since
# the map was stretched (Suburbs and Farm extensions) they were drawn far up the map, and the locked job showed a padlock
# with nothing saying how to open it (tester, Dec 4: "the holiday retreat doesn't have the banner again").
# Fix: the same stretch as every other map position (SY).
import sys
f=sys.argv[1];s=open(f,encoding='utf-8').read()
def rep(a,b,cnt=1):
    global s
    n=s.count(a);assert n==cnt,(a[:90],n);s=s.replace(a,b)
rep("const TOLLPOS={retreat:{x:146,y:1752,bx:154},stadium:{x:100,y:1122,bx:110}};",
    "const TOLLPOS={retreat:{x:146,y:SY(1752),bx:154},stadium:{x:100,y:SY(1122),bx:110}};")
open(f,'w',encoding='utf-8').write(s)
print('p194 road-fee barrier + price tag on the stretched map')
