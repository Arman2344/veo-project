"""Voice-over line table + time warp: the animation (scene time) is stretched to follow the narration (video time)."""
import numpy as np
# per file voice/s<i>.wav: (start, end) of every spoken line, measured from the waveform
LINES=[[(.04,2.98),(4.28,6.34)],[(0,3.84),(5.24,8.06)],[(.02,3.2),(4.06,6.44),(7.72,9.72),(10.2,13.58)],
[(0,3.82),(5.3,7.74),(9.3,12.28),(13.88,17.5)],[(.04,3.24),(4.32,7.82),(9.48,13.7),(15.1,18.88)],
[(.02,2.62),(3.56,6.4),(7.28,10.5)],[(0,3.46),(4.86,9.3),(10.4,13.7)],[(.04,4.16),(5.2,9.),(9.72,13.6)],[(0,4.1),(4.74,7.54)],[(0,2.58)]]
GAP,SCENE_GAP=.6,1.05
from scenes import SUBS
CUES=[]; A=[(0,0)]; v=.55; k=0          # CUES: (file, start in file, end in file, video time)
for i,ls in enumerate(LINES):
    if i==9: A.append((v-SCENE_GAP+.45,94.)); v+=4.4; A.append((v-.1,99.))
    for a,b in ls:
        if i<9: A.append((v-.12,SUBS[k][0])); k+=1
        CUES.append((i,a,b,v)); v+=b-a+GAP
    v+=SCENE_GAP-GAP
VDUR=round(v+2.4); A.append((VDUR,103.))
_v,_s=map(np.array,zip(*A)); assert (np.diff(_v)>0).all() and (np.diff(_s)>0).all(),A
U=lambda tv: float(np.interp(tv,_v,_s))   # video → scene time
V=lambda ts: float(np.interp(ts,_s,_v))   # scene → video time
