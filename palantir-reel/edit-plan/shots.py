# Shot list for the Palantir reel edit plan: (scene, line, start_frame, end_frame, source, look)
SCENES={1:('L01',0,149),2:('L02',149,285),3:('L03',285,425),4:('L04',425,577),5:('L05',577,664),6:('L06',664,784),7:('L07',784,923),8:('L08',923,989),9:('L09',989,1115)}
SHOTS=[
(1,0,26,'A01','Plain + tracked red type'),(1,26,52,'A02','Red tracking box'),(1,52,86,'B01','Real article page + red circle'),(1,86,149,'A03','Stacked-words card on the still'),
(2,149,207,'A04','ID-card callout (Half Cover)'),(2,207,243,'A05','Cutout parallax'),(2,243,285,'A06','B&W regaining colour'),
(3,285,317,'A08','Screen-wall build'),(3,317,372,'A07','Plain'),(3,372,425,'A09','Red tracking box'),
(4,425,458,'A10','Plain (restraint)'),(4,458,530,'A11 + B08','Screen insert (restraint)'),(4,530,577,'A12','Plain (restraint)'),
(5,577,619,'A13','Screen insert'),(5,619,639,'A15','Plain'),(5,639,664,'A14','Plain'),
(6,664,703,'A16','Cutout parallax (restraint)'),(6,703,737,'B11','Real article page (restraint)'),(6,737,757,'A17','Plain (restraint)'),(6,757,784,'A18 + B12','Screen insert (restraint)'),
(7,784,828,'A19','B&W regaining colour + red halo'),(7,828,862,'B13','One second of real footage'),(7,862,893,'A21','Cutout parallax'),(7,893,923,'A20','Plain + red heavy type'),
(8,923,967,'A23','Plain'),(8,967,989,'A22','Heavy caps card (Text Centerpiece)'),
(9,989,1022,'A24','Cutout parallax'),(9,1022,1055,'A27','Plain'),(9,1055,1086,'A25','Plain'),(9,1086,1110,'A26','Stacked-words card on the still'),(9,1110,1115,'black','Hard stop'),
]
if __name__=='__main__':
    prev=0; ok=True
    for sc,(ln,a,b) in SCENES.items():
        sh=[s for s in SHOTS if s[0]==sc]
        if sh[0][1]!=a or sh[-1][2]!=b: print('scene edge mismatch',sc); ok=False
        for s in sh:
            if s[1]!=prev: print('gap/overlap at',s); ok=False
            prev=s[2]
    L=[s[2]-s[1] for s in SHOTS if s[3]!='black']
    first=[s for s in SHOTS if s[1]<300 and s[3]!='black']
    print('contiguous 0..1115:',ok and prev==1115,'| shots:',len(L),'| avg %.1f f'%(sum(L)/len(L)),'| min',min(L),'| max',max(L),'| first 10 s avg %.1f f over %d shots'%(sum(s[2]-s[1] for s in first)/len(first),len(first)))
    print('after 10 s avg %.1f f'%(sum(s[2]-s[1] for s in SHOTS if s[1]>=300 and s[3]!='black')/len([s for s in SHOTS if s[1]>=300 and s[3]!='black'])))
