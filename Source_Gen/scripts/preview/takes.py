def cage():
    d=g.d; latch=d.cage_corner_latch; A=latch.get_progress_alpha
    look(26,-8); yield from wait(3); zoom(-1.5); yield from wait(.5); start(); yield from wait(.8)
    yield from go([(20,15.2)],.6,near=3); look(0,-6); yield from wait(.7)
    seen=[0]
    def danger():
        if 'HEARD' in d.banner: seen[0]=1
        elif 'LEAVING' in d.banner: seen[0]=2
        return seen[0]==1
    def burst(stop_at,rest=1.2):
        key(Jaw=1); yield from until(lambda:d.noise_level>=stop_at or A()>=1 or danger(),6); key(Jaw=0); mark('burst %.2f'%A()); yield from wait(rest)
    yield from burst(.6); yield from burst(.75)
    for _ in range(8):
        if danger(): break
        yield from burst(.75)
    mark('worker'); look(28,2,2.5); yield from until(lambda:not danger(),15); mark('gone'); look(0,-6,5); yield from wait(.8)
    for _ in range(12):
        if A()>=1: break
        yield from burst(.8,1.6)
    mark('broken'); yield from wait(.8); key(Flatten=1); yield from go([(95,15)],1,limit=5,stop=False); key(Flatten=0); yield from go([(150,15),(312,8)],1,limit=16); mark('door')
    yield from wait(.5); key(Flatten=1); yield from go([(400,0)],1,limit=7,when=lambda:pos()[0]>2000); mark('out'); yield from wait(1)
def zoom(n):
    g.rat.macro_camera.add_zoom_steps(n)
def smoke():
    look(26,-8); yield from wait(2); start(); yield from go([(20,15.2)],.6,near=3); look(0,-6); key(Jaw=1); yield from wait(1.5); key(Jaw=0); mark('x'); yield from wait(.5)
def drink_first():
    """Off camera: have the water and cracker already, so the goal on screen is the bread."""
    tp((3286,92,20),120,-10); yield from wait(.4); yield from tap('Context'); yield from wait(1.2); yield from tap('Context'); yield from wait(.6)
def street():
    d=g.d; scene(2); yield from wait(3.6); look(-150,-12); zoom(-2.5); start(); yield from wait(.6)
    yield from go([(3286,95)],.7,near=5); yield from tap('Context'); mark('ate'); yield from wait(1.1); yield from tap('Context'); mark('drank'); yield from wait(1.4)
    yield from go([(3278,60),(3262,24),(3190,20)],1); key(ScentFocus=1); yield from go([(3110,18)],.8); key(ScentFocus=0); mark('crumb'); key(Sprint=1); yield from go([(2998,22)],1); key(Sprint=0); yield from go([(2968,24)],.7,stop=False,when=lambda:'BUS' in d.banner)
    mark('bus'); yield from go([(2962,24)],.6,near=4); look(12,2,3.2); yield from wait(.2); key(Flatten=1); yield from wait(3.7); key(Flatten=0); yield from wait(.4)
    yield from go([(2955,25)],.5,near=4); yield from tap('Jaw'); mark('bread'); yield from wait(.5)
    yield from go([(3060,20),(3262,24),(3278,60),(3288,96)],1,limit=30); mark('fed'); yield from wait(2.6)
    yield from go([(3300,108)],.5,near=5); yield from tap('Context'); mark('curl'); look(-130,-6,2); yield from wait(4.5)
def blown():
    d=g.d; scene(2); yield from wait(3.6); yield from drink_first(); tp((3040,20,8),180,-8); zoom(-2.5); yield from wait(1.5); start(); yield from go([(2958,24)],1,near=5); yield from tap('Jaw'); mark('bread'); yield from wait(.3)
    yield from go([(3140,22)],1,limit=5); yield from wait(1)
def climb():
    d=g.d; scene(2); yield from wait(3.6); yield from drink_first(); tp((2990,24,8),180,-6); key(Flatten=1); yield from wait(6); key(Flatten=0); tp((2932,18,8),90,4); zoom(-3); yield from wait(.7); start(); yield from wait(.2); g.move=(0,1); yield from until(lambda:pos()[2]>104 and pos()[1]>55,9); g.move=(0,0); mark('top'); look(20,-14,2.5); yield from wait(2.5); mark('perch')
    yield from go([(2990,62)],1,limit=1.2); mark('off'); yield from wait(1)
def medics():
    d=g.d; scene(3); yield from wait(3.6); look(-120,-6); zoom(-2.5); start(); yield from wait(.8); yield from tap('Context'); mark('nudge'); yield from wait(1.2); yield from go([(9282,78)],.6,near=5); look(-28,4,2); yield from wait(3.2); mark('ring out')
    yield from go([(9270,50),(9250,24),(9130,20),(9062,24)],1); mark('near ring'); yield from go([(9036,25)],.6,near=5); yield from tap('Jaw'); mark('ring'); look(6,5,3); key(Flatten=1); yield from wait(5.5)
    yield from go([(9007,28)],.9,near=5); mark('at drain'); yield from go([(9007,70)],1,limit=5); mark('in'); g.move=(0,0); key(Flatten=0); yield from wait(6)
def spotted():
    scene(3); yield from wait(3.6); yield from tap('Context'); yield from wait(4.6); tp((9110,22,8),180,-6); yield from wait(.5); zoom(-2); start(); yield from go([(9038,24)],.9,near=5); yield from tap('Jaw'); mark('ring'); look(0,4,3); yield from until(lambda:g.d.times_caught>0,16); mark('caught'); yield from wait(3)

def cine_worker():
    d=g.d; scene(1); nohud(); tp((14,14,95),0,-6); yield from wait(3); start(); yield from cam((120,20,120),(212,115,115),26,(112,14,122),(212,110,118),4)
    key(Jaw=1); mark('gnaw'); yield from cam((66,46,97),(22,14,94),50,(60,50,97),(22,14,95),4); yield from until(lambda:'HEARD' in d.banner,6); mark('heard'); key(Jaw=0)
    yield from cam((-52,34,112),(90,14,120),26,(-46,30,110),(70,12,118),6); mark('end')
def cine_night():
    d=g.d; scene(2); nohud(); yield from wait(3.2); start(); yield from cam((3236,24,46),(3322,112,26),42,(3250,40,40),(3322,112,28),5); mark('pops end')
    scene(3); yield from wait(3.2); yield from tap('Context'); mark('nudge'); yield from wait(2.4); mark('wide')
    yield from cam((9420,-150,80),(9560,30,85),24,(9402,-132,74),(9525,34,88),5.6); mark('torch'); yield from cam((9150,-30,30),(9300,40,80),22,(9142,-24,26),(9230,30,75),4); mark('kneel'); yield from cam((8960,-60,60),(9090,14,95),30,(8970,-48,50),(9090,14,98),4); mark('end')
