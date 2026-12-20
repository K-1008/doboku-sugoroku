import json, sys
from mini_png import Canvas
S=json.load(open('right_scene_now.json'))
extra=json.load(open(sys.argv[2])) if len(sys.argv)>2 else None
C=Canvas(-48000,-30000,-9000,24000,900)
col={'SM_road_009':(120,120,130),'SM_Set_B_Tiles_01':(90,90,100),'SM_Set_B_Tiles_09':(200,200,190)}
for d in sorted(S,key=lambda d:(d['mesh']!='SM_road_009')):
    m=d['mesh']
    if m in col:
        k=760 if m=='SM_road_009' else 750
        C.rect(d['x'],d['y'],d['yaw'],k*d['sx'],k*d['sy'],col[m])
for d in S:
    if d['cls']=='DoborokuHouseLot': C.rect(d['bx'],d['by'],0,d['ex'],d['ey'],(170,210,140))
for d in S:
    m=d['mesh']
    if m.startswith('SM_DT3D_House') or m.startswith(('SM_DT3D_Office','SM_Eco','SM_DT3D_Sewage','SM_DT3D_Harbor','SM_DT3D_Light','SM_DT3D_Break')):
        C.rect(d['bx'],d['by'],0,d['ex'],d['ey'],(200,60,60) if 'House' in m else (80,80,200))
    if d['cls']=='BP_BoardCell_C': C.circle(d['x'],d['y'],1300,(250,190,40))
    if m.startswith('SM_Tree') or m.startswith('SM_Bush'): C.circle(d['x'],d['y'],300,(40,120,40))
if extra:
    for r in extra.get('rects',[]): C.rect(r['x'],r['y'],r['yaw'],r['hx'],r['hy'],tuple(r['c']))
C.save(sys.argv[1]); print('ok',C.W,C.H)
