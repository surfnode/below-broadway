"""Cut list for the 2:30 preview. (source, in seconds, length). T = teaser time (its shots S1..S7 back to back), others = recorded takes, CARD = title on black."""
EDL=[('T',0,7.5),('T',10.5,5.5),('CARD','c1',1.8),
 ('cine_worker',.5,2.5),('cage',1.2,6),('cine_worker',4.3,2.2),('cage',9.5,4.5),('cine_worker',8.2,3),('cage',16.6,5.3),('cage',32.,2.2),('cage',35.6,7.8),
 ('T',17.5,4.5),('CARD','c2',1.8),
 ('cine_night',.3,4),('street',.6,2.8),('street',4.,9.2),('blown',.9,3.3),('climb',3.,6.4),('street',13.9,9),('street',22.9,2.7),
 ('T',26.5,5.5),('CARD','c3',1.8),
 ('medics',.3,2.9),('cine_night',11.3,5),('medics',6.6,4.3),('medics',10.9,4.6),('cine_night',20.4,2.5),('spotted',9.3,3),('medics',16.4,2),
 ('T',35.5,5),('T',42.8,8.2),('T',51,9),('CARD','c4',4.2)]
# Sound that differs from the picture, so a line is not heard twice when two angles show the same moment: {cut number: [(source, in, offset into the cut, length)]}
SOUND={7:[('cage',14.,0,1.4),('cine_worker',9.6,1.4,1.6)], 14:[('cine_night',4.3,0,.55),('street',2.05,1.45,1.35)], 24:[('cine_night',16.3,0,1.9),('medics',8.5,1.9,2.4)], 26:[('medics',15.5,0,2.5)],
 27:[('medics',18.,0,1.15),('spotted',10.45,1.15,1.85)], 28:[('spotted',12.3,0,.6),('medics',17.,.6,1.4)]}
FPS=48
def timeline():
    t=0; out=[]
    for s,a,d in EDL: out.append((round(t,3),s,a,d)); t+=d
    assert abs(t-150)<1e-6,t
    for i,c in SOUND.items(): assert abs(max(o+n for _,_,o,n in c)-EDL[i][2])<.01,('SOUND length does not match cut',i,EDL[i])
    return out
if __name__=='__main__':
    for r in timeline(): print(*r)
