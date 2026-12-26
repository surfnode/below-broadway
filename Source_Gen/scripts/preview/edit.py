"""Cut the preview picture. usage: edit.py <teaser root> <takes dir> <sound.wav> <out.mp4>   (needs Pillow; 1920x1080 at 48 fps: teaser frames doubled exactly, gameplay native)"""
import sys,os,glob,subprocess
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
from edl import timeline,FPS
TR,TK,WAV,OUT=sys.argv[1:]; W,H,TH=1920,1080,804; D=os.path.dirname(os.path.abspath(WAV))+'/seg'; os.makedirs(D,exist_ok=True); FF='/usr/share/fonts/truetype/ibm-plex/IBMPlexSerif-%s.ttf'
def title(n,rows,shade=True):
    L=Image.new('L',(W,H)); B=Image.new('L',(W,H)); d=ImageDraw.Draw(L)
    for txt,size,sp,y,style,a in rows:
        f=ImageFont.truetype(FF%style,size); w=sum(f.getlength(c)+sp for c in txt)-sp; assert w<W*.92,(txt,w); x=x0=(W-w)/2
        for c in txt: d.text((x,y),c,font=f,fill=a); x+=f.getlength(c)+sp
        if size<90: ImageDraw.Draw(B).rounded_rectangle((x0-50,y-4,x0+w+50,y+size*1.35),30,fill=175)
    im=Image.new('RGBA',(W,H),(0,0,0,0))
    if shade: im.paste((0,0,0,255),mask=ImageChops.lighter(B.filter(ImageFilter.GaussianBlur(26)),L.filter(ImageFilter.GaussianBlur(9)).point(lambda v:min(255,int(v*1.6)))))
    fg=Image.new('RGBA',(W,H),(244,238,228,0)); fg.putalpha(L); Image.alpha_composite(im,fg).save(f'{D}/{n}.png')
o=(H-TH)//2
title('t1',[('DOWNTOWN LOS ANGELES  ·  4:40 AM',30,7,690+o,'Regular',235)]); title('t2',[('It cannot fix any of it.',44,2,670+o,'Italic',235)]); title('t3',[('It can only remember.',44,2,670+o,'Italic',235)]); title('t4',[('BELOW BROADWAY',104,26,300+o,'Regular',235)])
for n,a,b in (('c1','THE CAGE','2:10 AM'),('c2','FOUR INCHES OFF THE TILE','SIX MONTHS LATER'),('c3','COLD HANDS','4:40 AM')): title(n,[(a,64,18,470,'Regular',235),(b,28,8,580,'Regular',205)],False)
title('c4',[('PROLOGUE: THE CAGE',58,16,465,'Regular',235),('Gameplay preview  ·  work in progress',32,2,575,'Italic',205)],False)
fr=[p for s in range(1,8) for p in sorted(glob.glob(f'{TR}/Renders/Final/S{s}/*.png'))]; assert len(fr)==1440,len(fr)
ENC=['-r',str(FPS),'-c:v','libx264','-preset','veryfast','-crf','6','-threads','4','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-an']
def seg(ir):
    i,(t,s,a,d)=ir; n=round((t+d)*FPS)-round(t*FPS); p=f'{D}/{i:02d}.mkv'; c=['ffmpeg','-v','error','-y']
    if s=='T':
        m=round(d*24); fs=fr[round(a*24):round(a*24)+m]; assert abs(len(fs)*2-n)<=1,(ir,len(fs),n); open(f'{D}/{i:02d}.txt','w').write(''.join(f"file '{x}'\nduration {1/24:.8f}\n" for x in fs))
        c+=['-f','concat','-safe','0','-r','24','-i',f'{D}/{i:02d}.txt','-vf',f'setpts=N/24/TB,fps={FPS}:round=down,tpad=stop_mode=clone:stop=2,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,pad={W}:{H}:0:{o}']
    elif s=='CARD': c+=['-f','lavfi','-i',f'color=black:s={W}x{H}:r={FPS}','-loop','1','-framerate',str(FPS),'-i',f'{D}/{a}.png','-filter_complex',f"[1]format=rgba,fade=in:st=0.1:d=0.45:alpha=1,fade=out:st={d-(.9 if a=='c4' else .4)}:d={.8 if a=='c4' else .35}:alpha=1[x];[0][x]overlay=format=auto,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p"]
    else: c+=['-ss',f'{a:.4f}','-i',f'{TK}/{s}.mkv','-vf',f'setpts=N/{FPS}/TB,format=yuv420p']
    subprocess.run(c+['-frames:v',str(n)]+ENC+[p],check=True)
    k=int(subprocess.run(['ffprobe','-v','error','-count_packets','-show_entries','stream=nb_read_packets','-of','csv=p=0',p],capture_output=True,text=True).stdout.strip().strip(',')); assert k==n,(ir,k,n)
    return p
TL=timeline()
with ThreadPoolExecutor(5) as ex: ps=list(ex.map(seg,enumerate(TL)))
open(D+'/all.txt','w').write(''.join(f"file '{p}'\n" for p in ps))
ts=[r for r in TL if r[1]=='T']; z=ts[5][0]-42.8; TT=[('t1',2.0,6.6,1),('t2',43.4+z,46.4+z,.7),('t3',47.2+z,50.6+z,.7),('t4',54.3+z,59.7+z,1.3)]
cmd=['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',D+'/all.txt']
for n,*_ in TT: cmd+=['-loop','1','-framerate',str(FPS),'-t','150','-i',f'{D}/{n}.png']
g='[0:v]null[v0];'
for i,(n,a,b,d) in enumerate(TT): g+=f"[{i+1}:v]format=rgba,fade=in:st={a}:d={d}:alpha=1,fade=out:st={b-d}:d={d}:alpha=1[t{i}];[v{i}][t{i}]overlay=enable='between(t,{a},{b})'[v{i+1}];"
g+=f"[v4]fade=in:st=0:d=1.4,fade=out:st={ts[6][0]+8.2}:d=0.8:enable='between(t,{ts[6][0]},{ts[6][0]+9})',format=yuv420p[v]"
subprocess.run(cmd+['-i',WAV,'-filter_complex',g,'-map','[v]','-map','5:a','-r',str(FPS),'-t','150','-c:v','libx264','-preset',os.environ.get('PRESET','slow'),'-crf',os.environ.get('CRF','17'),'-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart',OUT],check=True); print(OUT)
