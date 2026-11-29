import subprocess, json, sys
import numpy as np
from PIL import Image
T='/root/.local/share/Tesseract/bin/tsrct'
shots=[('S1a','A01',20),('S1b','A02',47),('S1d','A03',120),('S2a','A04',190),('S2b','A05',230),('S2c','A06',280),('S3a','A08',312),('S3b','A07',335),('S3c','A09',410),('S4a','A10',445),('S4b','A11',500),('S4c','A12',560),('S5a','A13',600),('S5b','A15',632),('S5c','A14',655),('S6a','A16',690),('S6c','A17',750),('S6d','A18',775),('S7a','A19',826),('S7b','A21',870),('S7c','A20',905),('S8a','A23',950),('S8b','A22',980),('S9a','A24',1010),('S9b','A27',1045),('S9c','A25',1075),('S9d','A26',1095)]
ts=','.join(str(round(f*1000/30)) for _,_,f in shots)
out='/home/user/claude-test-2.0-/palantir-reel/Palantir-Reel-Build/.tesseract-work/checks/luma_strip.png'
subprocess.run([T,'filmstrip','--project','/home/user/claude-test-2.0-/palantir-reel/Palantir-Reel-Build/Palantir-Reel.tsrct','--timestamps-ms',ts,'--items-per-row','9','--tile-width','270','--tile-height','480','--output',out],check=True,capture_output=True)
im=np.array(Image.open(out).convert('RGB')).astype(np.float32)
res={}
for i,(k,a,f) in enumerate(shots):
    r,c=divmod(i,9)
    tile=im[r*480+20:(r+1)*480-20, c*270+5:(c+1)*270-5]
    l=0.2126*tile[...,0]+0.7152*tile[...,1]+0.0722*tile[...,2]
    res[k]=(round(float(np.percentile(l,50)),1), round(float(np.percentile(l,95)),1), round(float(np.percentile(l,99)),1))
    print(k,a,f,res[k])
json.dump(res,open('/home/user/claude-test-2.0-/palantir-reel/Palantir-Reel-Build/.tesseract-work/checks/luma.json','w'))
