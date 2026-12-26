import sys,glob,os
from PIL import Image,ImageDraw
d,out=sys.argv[1:3]; fs=sorted(glob.glob(d+'/*.png')); c=3; W,H=640,360
r=-(-len(fs)//c); S=Image.new('RGB',(c*W,r*H))
for i,f in enumerate(fs):
    im=Image.open(f).convert('RGB'); g=im.convert('L').resize((160,90)); p=sorted(g.getdata())
    im=im.resize((W,H)); ImageDraw.Draw(im).text((8,8),os.path.basename(f)[:-4],fill=(255,60,60)); S.paste(im,((i%c)*W,(i//c)*H))
    print(os.path.basename(f),'mean %.1f median %d black%% %.0f'%(sum(p)/len(p),p[len(p)//2],100*sum(v<8 for v in p)/len(p)))
S.save(out)
