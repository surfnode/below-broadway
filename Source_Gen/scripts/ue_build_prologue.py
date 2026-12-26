import unreal, glob, os, math

S = 5.0  # Stage scale matching Teaser v5 (1 real cm = 5 UU)
V = lambda x, y, z: unreal.Vector(x * S, y * S, z * S)
def R(pitch=0.0, yaw=0.0, roll=0.0):
    return unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw)

PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
SRC = os.path.join(PROJ, 'Source_Gen')
AT = unreal.AssetToolsHelpers.get_asset_tools()
EAL = unreal.EditorAssetLibrary
ME = unreal.MaterialEditingLibrary
LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
SMES = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
P = unreal.MaterialProperty
LC = unreal.LinearColor

def imp(files, dst_fn):
    ts = []
    for f in files:
        t = unreal.AssetImportTask()
        t.filename = f
        t.destination_path = dst_fn(f)
        t.automated = True
        t.replace_existing = True
        t.save = False
        ts.append(t)
    if ts:
        AT.import_asset_tasks(ts)

def import_textures():
    imp(sorted(glob.glob(SRC + '/textures/*.png')), lambda f: '/Game/Tex')
    for a in EAL.list_assets('/Game/Tex'):
        t = unreal.load_asset(a)
        if not t: continue
        n = t.get_name()
        if n.endswith('_N'):
            t.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_NORMALMAP)
            t.set_editor_property('srgb', False)
        elif n.endswith('_R') or n == 'ripple_noise':
            t.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_MASKS)
            t.set_editor_property('srgb', False)
        t.set_editor_property('lod_group', unreal.TextureGroup.TEXTUREGROUP_CINEMATIC)
    print('DONE_TEX', len(EAL.list_assets('/Game/Tex')))

class Mat:
    def __init__(s, n, **k):
        p = '/Game/Mat/' + n
        if EAL.does_asset_exist(p): EAL.delete_asset(p)
        s.m = AT.create_asset(n, '/Game/Mat', unreal.Material, unreal.MaterialFactoryNew())
        s.y = 0
        for a, b in k.items(): s.m.set_editor_property(a, b)

    def e(s, c, **k):
        s.y += 120
        x = ME.create_material_expression(s.m, getattr(unreal, 'MaterialExpression' + c), -600, s.y)
        for a, b in k.items(): x.set_editor_property(a, b)
        return x

    def tex(s, n, uv=None):
        t = unreal.load_asset('/Game/Tex/' + n)
        x = s.e('TextureSample', texture=t)
        st = (unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL if n.endswith('_N')
              else unreal.MaterialSamplerType.SAMPLERTYPE_MASKS if (n.endswith('_R') or n == 'ripple_noise')
              else unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
        x.set_editor_property('sampler_type', st)
        if uv is not None: ME.connect_material_expressions(uv, '', x, 'UVs')
        return x

    def uv(s, i=0, sc=1.0): return s.e('TextureCoordinate', coordinate_index=i, u_tiling=sc, v_tiling=sc)

    def hl(s, code, out, **ins):
        T = unreal.CustomMaterialOutputType
        x = s.e('Custom', code=code, output_type={1: T.CMOT_FLOAT1, 2: T.CMOT_FLOAT2, 3: T.CMOT_FLOAT3, 4: T.CMOT_FLOAT4}[out])
        L = []
        for n in ins:
            i = unreal.CustomInput(); i.set_editor_property('input_name', n); L.append(i)
        x.set_editor_property('inputs', L)
        for n, v in ins.items():
            v, o = v if isinstance(v, tuple) else (v, '')
            assert ME.connect_material_expressions(v, o, x, n), (n, o)
        return x

    def out(s, x, p, o=''): assert ME.connect_material_property(x, o, p), p

    def done(s):
        if s.m.get_editor_property('blend_mode') == unreal.BlendMode.BLEND_OPAQUE:
            s.m.set_editor_property('used_with_nanite', True)
        ME.recompile_material(s.m)
        return s.m

def skinned(m): m.m.set_editor_property('used_with_skeletal_mesh', True)

RIP = '''float2 q=WP.xy/5.0; float2 n=0; for(int L=0;L<3;L++){ float c=(L==0)?5.0:((L==1)?8.0:3.4); float2 g=q/c+L*17.3; float2 b=floor(g);
for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++){ float2 k=b+float2(i,j); float3 h=frac(sin(float3(dot(k,float2(127.1,311.7)),dot(k,float2(269.5,183.3)),dot(k,float2(419.2,371.9))))*43758.5453);
float t=frac(T*(1.1+h.z*.6)+h.z*7.0+h.x); float2 d=(g-k-h.xy*.8-.1); float r=length(d)*c; float R=t*c*.95; float w=exp(-pow((r-R)/.38,2))*(1-t)*(1-t); n+=normalize(d+1e-4)*w*sin((r-R)*7.0); } }
return normalize(float3(n*A,1));'''

def build_materials():
    WP = lambda m: m.e('WorldPosition'); T = lambda m: m.e('Time')
    # 1. Full Teaser-v5 multi-layer wet urban shaders
    for n, t, sc, wet, tint in (
        ('Asphalt', 'asphalt', 1, 1.0, (1, 1, 1)), ('Concrete', 'concrete', 1, .62, (.85, .87, .9)),
        ('Brick', 'brick', 1, .45, (.8, .8, .85)), ('Metal', 'metal', .6, .4, (1, 1, 1)),
        ('DumpGreen', 'paint', 1.1, .45, (1.1, 1.15, 1.1)), ('Wood', 'wood', 1, .35, (.95, .9, .85)),
        ('News', 'news', 1, .5, (.8, .8, .8)), ('StreetWet', 'asphalt', 1, 1.3, (1, 1, 1)),
        ('CurbRed', 'concrete', 1, .62, (.85, .87, .9)), ('DoorPaint', 'paint', 1., .3, (0.45, .52, .56)),
        ('Cardboard', 'card', 1, .45, (.68, .66, .62)), ('Cup', 'cup', 1, .12, (.80, .80, .80)),
        ('PosterA', 'posterA', 1, .45, (.6, .6, .6)), ('PosterB', 'posterB', 1, .45, (.6, .6, .6)),
        ('Marker', 'marker', 1, .3, (.75, .75, .75)), ('LabelTex', 'label', 1, .3, (.7, .7, .7)),
        ('CageTub', 'paint', 1.4, .22, (.34, .38, .37)),
        ('ShavingsBed', 'wood', 2.4, .05, (1.28, 1.04, .74)),
        ('WoodCurl', 'wood', 1.2, .04, (1.42, 1.18, .84)),
    ):
        m = Mat('M_' + n); u = m.uv(0, sc)
        q = {'news': 'concrete', 'card': 'twill', 'cup': 'twill', 'posterA': 'concrete', 'posterB': 'concrete', 'marker': 'paint', 'label': 'paint'}.get(t, t)
        fl_ = t in ('card', 'cup', 'posterA', 'posterB', 'marker', 'label')
        d, nn, r = m.tex(t + '_D', u), m.tex(q + '_N', u), m.tex(q + '_R', u)
        dn = m.tex(('asphalt' if t in ('asphalt', 'concrete', 'brick') else q) + '_N', m.uv(0, sc * 5.3))
        wp = m.e('WorldPosition'); u2 = m.uv(0, sc * .23); r2 = m.tex(q + '_R', u2); vn = m.e('VertexNormalWS')
        w = m.hl('float up=saturate(N.z*1.4); float k=saturate(B*1.7-.35)*lerp(.35,1,up); return saturate(W*(k+.35)*(1.15-.55*H));', 1, N=vn, B=(r2, 'B'), H=(r, 'G'), W=m.e('Constant', r=wet))
        c = m.hl('float g=%s; %s return D*float3(%f,%f,%f)*lerp(1,.42,W)*g;' % (
            ('lerp(.42,1,smoothstep(0,420,Z.z-60*M.x))' if n == 'Brick' else 'lerp(.72,1.12,M.z)'),
            ('float rp=(1-smoothstep(.27,.30,UU.y))*smoothstep(.44,.56,M.y*.45+HH.y*.45+.30*M.z); D=lerp(D,float3(.17,.022,.017)*(.55+.8*HH.y),rp*.92);' if n == 'CurbRed' else ''),
            *tint), 3, D=(d, 'RGB'), W=w, Z=wp, M=(r2, 'RGB'), UU=u, HH=(r, 'RGB'))
        m.out(c, P.MP_BASE_COLOR)
        m.out(m.hl('return lerp(R,.13,W);', 1, R=(r, 'R'), W=w), P.MP_ROUGHNESS)
        m.out(m.hl('return normalize(float3((N.xy*1.15+K.xy*.45)*lerp(1.,.5,W)*%s,N.z));' % ('.22' if fl_ else '1.'), 3, N=(nn, 'RGB'), K=(dn, 'RGB'), W=w), P.MP_NORMAL)
        if t == 'metal': m.out(m.e('Constant', r=.62), P.MP_METALLIC)
        m.done()

    # Frosted cracked translucent polycarbonate latch
    m = Mat('M_Polycarb', blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT, two_sided=True)
    z = m.tex('ripple_noise', m.uv(0, 2.5))
    m.out(m.hl('return lerp(float3(0.45,0.50,0.48), float3(0.75,0.82,0.78), Z.x);', 3, Z=(z, 'RGB')), P.MP_BASE_COLOR)
    m.out(m.hl('return 0.20 + 0.25 * Z.y;', 1, Z=(z, 'RGB')), P.MP_ROUGHNESS)
    m.out(m.hl('return 0.42 + 0.20 * Z.x;', 1, Z=(z, 'RGB')), P.MP_OPACITY)
    m.done()

    # Clear cage walls: nearly invisible face-on, brighter at grazing angles, faint scuffs
    m = Mat('M_CageClear', blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT, two_sided=True, translucency_lighting_mode=unreal.TranslucencyLightingMode.TLM_VOLUMETRIC_DIRECTIONAL)
    z = m.tex('ripple_noise', m.uv(0, 1.4)); z2 = m.tex('ripple_noise', m.uv(0, 9)); fr = m.e('Fresnel', exponent=3.0, base_reflect_fraction=.04)
    m.out(m.e('Constant3Vector', constant=LC(.55, .66, .64)), P.MP_BASE_COLOR)
    m.out(m.hl('return .06+.22*smoothstep(.55,.9,Z.x);', 1, Z=(z, 'RGB')), P.MP_ROUGHNESS); m.out(m.e('Constant', r=.6), P.MP_SPECULAR)
    m.out(m.hl('return saturate(.035+.38*F+.10*smoothstep(.62,.92,Z.x)*smoothstep(.45,.8,Y.y));', 1, F=fr, Z=(z, 'RGB'), Y=(z2, 'RGB')), P.MP_OPACITY); m.done()

    # Human skin: flush and stubble masks from UV0, pores from UV1
    m = Mat('M_Skin', shading_model=unreal.MaterialShadingModel.MSM_SUBSURFACE); skinned(m)
    u = m.uv(0); z = m.tex('ripple_noise', m.uv(1, 1.3)); z2 = m.tex('ripple_noise', m.uv(1, 6)); pn = m.tex('leather_N', m.uv(1, 3.2))
    m.out(m.hl('float3 c=lerp(float3(.30,.165,.110),float3(.40,.235,.165),Z.y); c=lerp(c,float3(.36,.105,.075),saturate(U.x)*.62); c*=.82+.36*Y.y; return lerp(c,c*float3(.52,.55,.60),U.y*.55);', 3, U=u, Z=(z, 'RGB'), Y=(z2, 'RGB')), P.MP_BASE_COLOR)
    m.out(m.hl('return .46+.22*Y.x-.08*U.x;', 1, U=u, Y=(z2, 'RGB')), P.MP_ROUGHNESS); m.out(m.e('Constant', r=.38), P.MP_SPECULAR)
    m.out(m.hl('return normalize(float3(N.xy*.55,1));', 3, N=(pn, 'RGB')), P.MP_NORMAL)
    m.out(m.e('Constant3Vector', constant=LC(.16, .045, .025)), P.MP_SUBSURFACE_COLOR); m.out(m.e('Constant', r=.93), P.MP_OPACITY); m.done()
    for n, a, b in (('Hair', (.10, .095, .088), (.42, .40, .37)), ('HairDark', (.010, .007, .005), (.055, .034, .022))):
        m = Mat('M_' + n, two_sided=True); skinned(m)
        m.out(m.hl('return lerp(float3(%f,%f,%f),float3(%f,%f,%f),saturate(U.y*.75+U.x*.3))*(.45+.55*smoothstep(0,.5,U.x));' % (*a, *b), 3, U=m.uv(0)), P.MP_BASE_COLOR)
        m.out(m.e('Constant', r=.58), P.MP_ROUGHNESS); m.out(m.e('Constant', r=.3), P.MP_SPECULAR); m.done()

    # Rippling puddle water
    m = Mat('M_Water')
    m.out(m.e('Constant3Vector', constant=LC(.006, .007, .008)), P.MP_BASE_COLOR)
    m.out(m.e('Constant', r=.035), P.MP_ROUGHNESS); m.out(m.e('Constant', r=.7), P.MP_SPECULAR)
    m.out(m.hl(RIP, 3, WP=WP(m), T=T(m), A=m.e('Constant', r=.33)), P.MP_NORMAL); m.done()

    # 2. FULL Teaser-v5 Hero Rat Subsurface, Fur, Iris/Catchlight Eye, Veined Ear & Leather-Pore Nose Shaders!
    m = Mat('M_RatBody', shading_model=unreal.MaterialShadingModel.MSM_SUBSURFACE); skinned(m)
    ux = m.uv(1); u = m.uv(0); nz = m.tex('ripple_noise', m.uv(1, 2.2)); cn = m.tex('concrete_N', m.uv(1, 3))
    cc = m.hl('float b=saturate(U.x); float3 fur=lerp(float3(.022,.016,.011),float3(.06,.052,.045),U.y)*(.6+.8*Z.y); float x=X.x*10; float tl=step(x,-9.0); float ear=step(.97,U.y)*(1-tl); float3 sk=lerp(float3(.20,.118,.100),float3(.115,.066,.056),Z.x)*(.65+.55*Z.y); float vein=exp(-pow((Z.z-.5)/.035,2)); sk=lerp(sk,float3(.165,.098,.084)*(.75+.4*Z.y)*lerp(1,.85,vein),ear); float ring=.5+.5*sin(x*46); float3 tc=lerp(float3(.165,.118,.102),float3(.085,.062,.055),saturate(1-U.y*1.5))*(.62+.5*ring)*(.7+.5*Z.y); sk=lerp(sk,tc,tl); return lerp(fur,sk,b);',
              3, U=u, Z=(nz, 'RGB'), X=ux)
    m.out(cc, P.MP_BASE_COLOR); m.out(m.hl('return lerp(.88,.40+.2*Z.y,U.x);', 1, U=u, Z=(nz, 'RGB')), P.MP_ROUGHNESS)
    m.out(m.hl('return float3(.11,.040,.030)*U.x;', 3, U=u), P.MP_SUBSURFACE_COLOR)
    m.out(m.hl('return lerp(1,step(.97,U.y)>0?.62:.92,U.x);', 1, U=u), P.MP_OPACITY)
    m.out(m.hl('return normalize(float3(N.xy*.5,1));', 3, N=(cn, 'RGB')), P.MP_NORMAL); m.done()

    m = Mat('M_RatFur', two_sided=True); skinned(m); u = m.uv(0); u1 = m.uv(1)
    cc = m.hl('float t=U.x,r=U.y; float3 a=float3(.020,.014,.010); float3 b=lerp(float3(.105,.066,.038),float3(.19,.135,.085),r*r); b=lerp(b,float3(.028,.022,.018),step(.8,r)*.8+Q.y*.5); b=lerp(b,float3(.17,.15,.125),Q.x*.85); return lerp(a,b,smoothstep(0,.95,t));',
              3, U=u, Q=u1)
    m.out(cc, P.MP_BASE_COLOR); m.out(m.hl('return lerp(.72,.46,U.x)+.14*U.y;', 1, U=u), P.MP_ROUGHNESS)
    m.out(m.e('Constant', r=.38), P.MP_SPECULAR); m.done()

    def flat(n, c, r, me=0, sp=.5, sk=False, two=True, tx=None):
        m = Mat('M_' + n, two_sided=two)
        if sk: skinned(m)
        if tx:
            z = m.tex(tx[0], m.uv(0, tx[1]))
            m.out(m.hl('return float3(%f,%f,%f)*(.45+1.1*Z.y);' % c, 3, Z=(z, 'RGB')), P.MP_BASE_COLOR)
            m.out(m.hl('return saturate(%f+.3*(Z.x-.5));' % r, 1, Z=(z, 'RGB')), P.MP_ROUGHNESS)
        else:
            m.out(m.e('Constant3Vector', constant=LC(*c)), P.MP_BASE_COLOR)
            m.out(m.e('Constant', r=r), P.MP_ROUGHNESS)
        m.out(m.e('Constant', r=me), P.MP_METALLIC); m.out(m.e('Constant', r=sp), P.MP_SPECULAR); m.done()

    flat('RatWhisker', (.24, .22, .20), .4, sk=True)
    flat('RatClaw', (.36, .27, .19), .35, sk=True)
    flat('RatLidEdge', (.012, .008, .007), .22, sk=True)
    flat('RatLid', (.050, .030, .026), .30, sk=True, tx=('ripple_noise', 3))
    flat('RatTooth', (.62, .40, .14), .3, sk=True)
    flat('Pellet', (.09, .065, .032), .72, tx=('ripple_noise', 2))

    m = Mat('M_RatEye', two_sided=False); skinned(m); u = m.uv(0)
    z = m.tex('ripple_noise', m.hl('float2 q=U-.5; return float2(atan2(q.y,q.x)*1.9,length(q)*1.2);', 2, U=u))
    m.out(m.hl('float an=length(U-.5)*6.2832; float ir=smoothstep(.36,.42,an)*smoothstep(.98,.72,an); float fib=.45+1.1*Z.y; return lerp(float3(.0016,.0012,.0011),float3(.017,.0078,.0040)*fib,ir)*lerp(1,.35,smoothstep(.60,.95,an))+float3(.006,.004,.0035)*smoothstep(1.0,1.3,an);',
               3, U=u, Z=(z, 'RGB')), P.MP_BASE_COLOR)
    m.out(m.e('Constant', r=.035), P.MP_ROUGHNESS); m.out(m.e('Constant', r=1.), P.MP_SPECULAR)
    m.out(m.hl('float3 r=normalize(R),v=normalize(V); float3 s=normalize(cross(float3(0,0,1),v)); float a=dot(r,normalize(v*.55+float3(0,0,1)+s*.45)); float b=dot(r,normalize(v*.6-float3(0,0,.75)-s*.5)); return float3(1,.96,.90)*smoothstep(.955,.975,a)*.55+float3(.75,.85,1)*smoothstep(.975,.99,b)*.10;',
               3, R=m.e('ReflectionVectorWS'), V=m.e('CameraVectorWS')), P.MP_EMISSIVE_COLOR); m.done()

    m = Mat('M_RatNose', shading_model=unreal.MaterialShadingModel.MSM_SUBSURFACE); skinned(m)
    z = m.tex('leather_R', m.uv(0, .9)); zn = m.tex('leather_N', m.uv(0, .9))
    m.out(m.hl('return lerp(float3(.105,.058,.050),float3(.040,.030,.024),smoothstep(.55,1.0,E.x))*(.55+.7*Z.y);', 3, Z=(z, 'RGB'), E=m.uv(1)), P.MP_BASE_COLOR)
    m.out(m.e('Constant', r=.27), P.MP_ROUGHNESS); m.out(zn, P.MP_NORMAL, 'RGB')
    m.out(m.e('Constant3Vector', constant=LC(.05, .022, .018)), P.MP_SUBSURFACE_COLOR); m.out(m.e('Constant', r=.9), P.MP_OPACITY); m.done()

    m = Mat('M_RatEar', two_sided=True, shading_model=unreal.MaterialShadingModel.MSM_SUBSURFACE); skinned(m)
    u = m.uv(0); z = m.tex('ripple_noise', m.uv(1, 1.6)); z2 = m.tex('ripple_noise', m.uv(1, .55))
    vn = m.hl('float v=exp(-pow((A.z-.5)/.028,2))*.55+exp(-pow((B.x-.5)/.03,2))*.35; return saturate(v)*(1-saturate(U.x*2));', 1, U=u, A=(z2, 'RGB'), B=(z, 'RGB'))
    m.out(m.hl('float3 i=lerp(float3(.120,.080,.070),float3(.080,.052,.045),A.y); i=lerp(i,float3(.10,.040,.036),K*.6); i=lerp(i,float3(.016,.007,.006),smoothstep(.12,.85,U.x)); float3 o=float3(.062,.045,.037)*(.7+.6*A.x); return lerp(i,o,U.y);',
               3, U=u, A=(z, 'RGB'), K=vn), P.MP_BASE_COLOR)
    m.out(m.hl('return .52+.15*A.x;', 1, A=(z, 'RGB')), P.MP_ROUGHNESS); m.out(m.e('Constant', r=.3), P.MP_SPECULAR)
    m.out(m.hl('return float3(.125,.048,.036)*(1-.45*K)*(1-.8*U.x);', 3, U=u, K=vn), P.MP_SUBSURFACE_COLOR)
    m.out(m.hl('return .62+.3*U.x;', 1, U=u), P.MP_OPACITY); m.done()

    # 3. Boots, Clothing, Relic & Full Teaser Prop Material Suite
    for n_, tn, tint in (('BootLeather', 'leather', (1, 1, 1)), ('Twill', 'twill', (.95, .95, 1)), ('Coat', 'twill', (.42, .47, .60)), ('Denim', 'twill', (.18, .24, .38)),
                           ('PopsCoat', 'twill', (.50, .42, .27)), ('Blanket', 'twill', (.46, .20, .16)), ('Beanie', 'twill', (.20, .30, .24)),
                           ('EMTNavy', 'twill', (.20, .27, .52)), ('EMTTrouser', 'twill', (.12, .14, .21)), ('DuffelCanvas', 'twill', (.42, .40, .25)), ('WorkShirt', 'twill', (.52, .30, .24)), ('Apron', 'twill', (.20, .34, .27)), ('MedPack', 'twill', (.85, .10, .07))):
        m = Mat('M_' + n_, two_sided=True); skinned(m); u = m.uv(0)
        d = m.tex(tn + '_D', u); r_ = m.tex(tn + '_R', u); wp = m.e('WorldPosition')
        dm = m.hl('return saturate(1-(Z.z/5.0-6-14*M.z)/22)*.85;', 1, Z=wp, M=(r_, 'RGB'))
        m.out(m.hl('return D*float3(%f,%f,%f)*lerp(1,.45,W);' % tint, 3, D=(d, 'RGB'), W=dm), P.MP_BASE_COLOR)
        m.out(m.hl('return lerp(R.x,%s,W);' % ('.24' if tn == 'leather' else '.5'), 1, R=(r_, 'RGB'), W=dm), P.MP_ROUGHNESS)
        m.out(m.tex(tn + '_N', u), P.MP_NORMAL, 'RGB'); m.out(m.e('Constant', r=.4 if tn == 'leather' else .2), P.MP_SPECULAR); m.done()

    flat('Glove', (.035, .10, .30), .34, sk=True, tx=('ripple_noise', 2)); flat('Black2', (.014, .014, .016), .55, sk=True, tx=('ripple_noise', 3)); flat('Steel', (.52, .53, .55), .22, 1, sk=True); flat('Paper2', (.55, .54, .50), .5, sk=True)
    flat('CageRim', (.24, .28, .28), .34, tx=('ripple_noise', 2)); flat('HiVis', (.62, .68, .16), .38, sk=True, tx=('ripple_noise', 3)); flat('Torch', (.012, .012, .014), .3, sk=True); flat('EyeWhite', (.42, .39, .36), .12, sk=True)
    flat('Brass', (.86, .56, .20), .24, 1, sk=True, tx=('ripple_noise', .7))
    flat('Lace', (.26, .010, .010), .62, sk=True, tx=('ripple_noise', 3))
    flat('LaceDark', (.05, .035, .02), .6, sk=True)
    flat('Black', (.012, .012, .013), .35); flat('CrateBlue', (.02, .085, .26), .38, tx=('ripple_noise', 2))
    flat('TrashBag', (.008, .008, .009), .2); flat('Pebble', (.09, .085, .08), .4)
    flat('Filter', (.42, .22, .08), .6); flat('Paper', (.42, .40, .36), .5, tx=('ripple_noise', 1))
    flat('CapRed', (.35, .02, .02), .25, .6); flat('CanRed', (.42, .02, .03), .22, .8)
    flat('Leaf', (.10, .065, .025), .35, tx=('ripple_noise', 1))
    flat('CupPaper', (.46, .43, .38), .5, tx=('ripple_noise', 2)); flat('LidPlastic', (.40, .39, .37), .28)
    flat('Coffee', (.020, .009, .004), .05, sp=.7, two=False); flat('GlassGreen', (.006, .030, .012), .06, sp=.9)
    flat('BusOrange', (.50, .13, .015), .3, tx=('ripple_noise', .5)); flat('AmbWhite', (.52, .53, .54), .3)
    flat('Beard', (.26, .25, .23), .85, tx=('ripple_noise', 6))
    flat('GlassDark', (.008, .009, .012), .07, sp=.8); flat('StrawRed', (.20, .20, .19), .35); flat('LeafStem', (.050, .030, .016), .5)

    m = Mat('M_CupIn', two_sided=True); u = m.uv(0); z = m.tex('ripple_noise', m.uv(0, 2))
    m.out(m.hl('float r=smoothstep(.62,.0,U.y+.12*Z.x); float ring=exp(-pow((U.y+.05*Z.x-.42)/.03,2)); return float3(.42,.38,.32)*lerp(float3(1,1,1),float3(.34,.17,.08),saturate(r*.8+ring*.7));', 3, U=u, Z=(z, 'RGB')), P.MP_BASE_COLOR)
    m.out(m.e('Constant', r=.35), P.MP_ROUGHNESS); m.done()

    m = Mat('M_LeafTex', two_sided=True); u = m.uv(0)
    z = m.tex('ripple_noise', m.hl('return Z.xy/5.0*.05;', 2, Z=WP(m))); z2 = m.tex('ripple_noise', m.hl('return Z.xy/5.0*.006;', 2, Z=WP(m)))
    m.out(m.hl('float3 c=lerp(float3(.13,.058,.018),float3(.20,.125,.030),smoothstep(.3,.7,B.x)); c=lerp(c,float3(.055,.030,.014),smoothstep(.35,.75,Z.y)); c=lerp(c,c*1.7+.012,smoothstep(.25,.8,U.x)*.6); return c*(1-.35*smoothstep(.85,1.,U.y))*.72;', 3, U=u, Z=(z, 'RGB'), B=(z2, 'RGB')), P.MP_BASE_COLOR)
    m.out(m.e('Constant', r=.24), P.MP_ROUGHNESS); m.done()

    m = Mat('M_Grass', two_sided=True); u = m.uv(0)
    m.out(m.hl('float3 g=lerp(float3(.018,.040,.010),float3(.060,.095,.022),U.x); return lerp(g,float3(.15,.115,.045),smoothstep(.72,.95,U.y)*U.x);', 3, U=u), P.MP_BASE_COLOR)
    m.out(m.e('Constant', r=.38), P.MP_ROUGHNESS); m.done()

    m = Mat('M_Bulb', shading_model=unreal.MaterialShadingModel.MSM_UNLIT)
    m.out(m.e('Constant3Vector', constant=LC(7.5, 6.8, 5.8)), P.MP_EMISSIVE_COLOR); m.done()

    for n, c in (('BusGlow', (1.9, 1.7, 1.25)), ('LampRed', (9, .25, .12)), ('LampBlue', (.2, .7, 10))):
        m = Mat('M_' + n, shading_model=unreal.MaterialShadingModel.MSM_UNLIT); skinned(m)
        m.out(m.e('Constant3Vector', constant=LC(*c)), P.MP_EMISSIVE_COLOR); m.done()

    for n, t, g in (('SignBlade', 'sign_blade', 9), ('SignLiquor', 'sign_liquor', 9), ('Windows', 'windows', 1.6)):
        m = Mat('M_' + n, shading_model=unreal.MaterialShadingModel.MSM_UNLIT, two_sided=True); x = m.tex(t, m.uv(0))
        fl = '' if n != 'SignBlade' else '*(frac(sin(floor(T*13.0))*91.7)>.06?1:.55)'
        m.out(m.hl('return C*%f%s;' % (g, fl), 3, C=(x, 'RGB'), T=T(m)), P.MP_EMISSIVE_COLOR); m.done()

    tr = dict(shading_model=unreal.MaterialShadingModel.MSM_UNLIT, two_sided=True, blend_mode=unreal.BlendMode.BLEND_ADDITIVE)
    m = Mat('M_Rain', **tr); u1 = m.uv(1)
    m.out(m.hl('float h=260*5.0; float v=(620+240*Q.y)*5.0; float z=h*(1-frac(Q.x+T*v/h)); return float3(-z*.07,z*.02,z);', 3, Q=u1, T=T(m)), P.MP_WORLD_POSITION_OFFSET)
    m.out(m.hl('float a=sin(U.x*3.1416)*sin(U.y*3.1416); return float3(.62,.72,.9)*a*.55*saturate((D-60)/200);', 3, U=m.uv(0), D=m.e('PixelDepth')), P.MP_EMISSIVE_COLOR)
    m.out(m.e('Constant', r=1), P.MP_OPACITY); m.done()

    m = Mat('M_Splash', **tr)
    m.out(m.hl('float t=frac(T*(1.0+Q.y)+Q.x); t=t*4.5; if(t>1) return 0; float2 p=float2(U.x*2-1,1-U.y); float a=0; for(int i=0;i<7;i++){ float s=(i-3)/3.0; float vv=.75+.3*frac(sin(i*12.9+Q.y*78)*437); float2 c=float2(s*(.25+.7*t),vv*(2.6*t-2.7*t*t)*1.25+.02); a+=smoothstep(.085,.0,length((p-c)*float2(1,.7))); } a+=exp(-pow((abs(p.x)-.25-.6*t)/.09,2))*exp(-p.y*9)*.5; return float3(.7,.8,1)*a*(1-t)*.6;',
               3, U=m.uv(0), Q=m.uv(1), T=T(m)), P.MP_EMISSIVE_COLOR)
    m.out(m.e('Constant', r=1), P.MP_OPACITY); m.done()

    m = Mat('M_Scent', **tr); u = m.uv(0)
    n1 = m.tex('ripple_noise', m.hl('return float2(U.x*5-T*.10,U.y*.35+T*.03);', 2, U=u, T=T(m)))
    n2 = m.tex('ripple_noise', m.hl('return float2(U.x*11-T*.22,U.y*.8-T*.05);', 2, U=u, T=T(m)))
    col = m.e('VectorParameter', parameter_name='ScentColor', default_value=LC(1.0, .38, .055, 1.0))
    inten = m.e('ScalarParameter', parameter_name='Intensity', default_value=0.45)
    m.out(m.hl('float y=abs(U.y*2-1); float e=pow(saturate(1-y),1.6); float w=pow(saturate(A.x*1.5-.25),2)*pow(saturate(B.y*1.7-.2),1.5); float ends=smoothstep(0,.25,U.x)*(1-smoothstep(.6,1,U.x)); return C*e*(w*2.4+.10)*ends*I*1.5;',
               3, U=u, A=(n1, 'RGB'), B=(n2, 'RGB'), C=(col, 'RGB'), I=inten), P.MP_EMISSIVE_COLOR)
    m.out(m.hl('return float3(0,sin(U.x*31+T*1.7),sin(U.x*23-T*1.3))*5*1.1;', 3, U=u, T=T(m)), P.MP_WORLD_POSITION_OFFSET)
    m.out(m.e('Constant', r=1), P.MP_OPACITY); m.done()
    print('DONE_MATS')

def import_meshes():
    only = os.environ.get('ONLY')
    only_set = set(only.split(',')) if only else None
    fs = [f for f in sorted(glob.glob(SRC + '/meshes/*.glb')) if not only_set or os.path.basename(f)[:-4] in only_set]
    imp(fs, lambda f: '/Game/Mesh/' + os.path.basename(f)[:-4])

    complex_col = {'BreederBin', 'UtilityCart', 'BackroomShell', 'BinWireLid', 'Ground', 'Curb', 'Walls', 'BroadwayAwning', 'PopsDuffel', 'Pallet', 'Crates', 'Dumpster', 'Pipes', 'Bags', 'NewspaperRack',
                   'PopsBody', 'Ambulance', 'AlleyClosure', 'BackroomStock', 'BackroomTubs'}
    no_col = {'Rain', 'Splash', 'ScentRibbon', 'Water', 'Litter', 'Props', 'Skyline', 'SignBlade', 'SignLiquor', 'MetroBus'}
    no_nanite = {'Rain', 'Splash', 'ScentRibbon', 'Water', 'SignBlade', 'SignLiquor', 'Skyline', 'CornerLatch', 'BreederBin', 'BackroomTubs'}

    for a in EAL.list_assets('/Game/Mesh', recursive=True):
        o = unreal.load_asset(a)
        if not o: continue
        c = o.get_class().get_name()
        if c == 'StaticMesh':
            nm = o.get_name()
            bs = o.get_editor_property('body_setup')
            if bs:
                if nm in complex_col:
                    bs.set_editor_property('collision_trace_flag', unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
                elif nm in no_col:
                    bs.set_editor_property('collision_trace_flag', unreal.CollisionTraceFlag.CTF_USE_SIMPLE_AS_COMPLEX)
            if nm in no_col:
                SMES.remove_collisions(o)  # drop the auto-generated hulls that wrapped whole scattered prop sets
            if nm in no_nanite:
                ns = o.get_editor_property('nanite_settings'); ns.set_editor_property('enabled', False)
                SMES.set_nanite_settings(o, ns, True)
            for i, s in enumerate(o.static_materials):
                sn = str(s.material_slot_name); m = unreal.load_asset('/Game/Mat/M_' + sn)
                if m: o.set_material(i, m)
                else: print('MISSING_MAT', a, sn)
        elif c == 'SkeletalMesh':
            L = o.materials; new = []
            for s in L:
                sn = str(s.material_slot_name); m = unreal.load_asset('/Game/Mat/M_' + sn)
                if m: s.material_interface = m
                else: print('MISSING_SKEL_MAT', a, sn)
                new.append(s)
            o.set_editor_property('materials', new)
    print('DONE_MESHES')

def import_audio():
    fs = sorted(glob.glob(SRC + '/audio/*.wav'))
    imp(fs, lambda f: '/Game/Audio')
    loops = {'SFX_FluorescentBuzz', 'SFX_PopsBreathing', 'SFX_RainNightAmbience', 'SFX_TitleHum'}
    for a in EAL.list_assets('/Game/Audio', recursive=True):
        o = unreal.load_asset(a)
        if o and o.get_class().get_name() == 'SoundWave':
            o.set_editor_property('looping', o.get_name() in loops)
    print('DONE_AUDIO', len(fs))

def load_sm(name):
    for p in (f'/Game/Mesh/{name}/{name}/StaticMeshes/{name}', f'/Game/Mesh/{name}/{name}', f'/Game/Mesh/{name}/StaticMeshes/{name}'):
        if EAL.does_asset_exist(p): return unreal.load_asset(p)
    for a in EAL.list_assets(f'/Game/Mesh/{name}', recursive=True):
        o = unreal.load_asset(a)
        if o and o.get_class().get_name() == 'StaticMesh': return o
    raise RuntimeError(f'StaticMesh not found: {name}')

# Surfaces a rat can get its claws into. Not the cage: clear plastic is too smooth, the latch is the way out.
CLIMBABLE = {'BackroomShell', 'BackroomStock', 'UtilityCart', 'Walls', 'Pipes', 'Crates', 'Pallet', 'Bags', 'Dumpster', 'Curb', 'BroadwayAwning', 'AlleyClosure', 'PopsDuffel', 'PopsBody', 'NewspaperRack'}

def put_sm(name, cm_loc=(0, 0, 0), rot=(0, 0, 0), label=None, shadow=True, movable=False, no_col=False):
    a = EAS.spawn_actor_from_class(unreal.StaticMeshActor, V(*cm_loc), R(*rot))
    c = a.static_mesh_component
    c.set_mobility(unreal.ComponentMobility.MOVABLE if movable else unreal.ComponentMobility.STATIC)
    c.set_static_mesh(load_sm(name))
    c.set_cast_shadow(shadow)
    if no_col:
        # StaticMeshActors use the mesh asset's default collision unless told otherwise
        c.set_editor_property('use_default_collision', False)
        c.set_collision_profile_name('NoCollision')
    if name in CLIMBABLE: a.set_editor_property('tags', ['Climbable'])
    a.set_actor_label(label or name)
    return a

def look_cm(p, q):
    return unreal.MathLibrary.find_look_at_rotation(V(*p), V(*q))

def put_light(kind, p_cm, q_cm, cd, col, rad_cm=900.0, **kw):
    cls = {'s': unreal.SpotLight, 'p': unreal.PointLight, 'r': unreal.RectLight}[kind]
    rot = look_cm(p_cm, q_cm) if q_cm is not None else R(0, 0, 0)
    a = EAS.spawn_actor_from_class(cls, V(*p_cm), rot)
    c = a.light_component
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    c.set_editor_property('intensity_units', unreal.LightUnits.CANDELAS)
    c.set_intensity(cd)
    c.set_light_color(LC(*col))
    c.set_editor_property('attenuation_radius', rad_cm * S)
    for k, v in kw.items():
        if k in ('source_radius', 'source_width', 'source_height'):
            v = v * S
        c.set_editor_property(k, v)
    return a

def put_scent(cm_loc, yaw, scent_enum, label, scale=(1, 1, 1)):
    cls = unreal.load_class(None, '/Script/BelowBroadway.BBScentRibbonActor')
    a = EAS.spawn_actor_from_class(cls, V(*cm_loc), R(0, yaw, 0))
    a.get_editor_property('ribbon_mesh').set_static_mesh(load_sm('ScentRibbon'))
    a.set_editor_property('scent_type', scent_enum)
    a.set_actor_scale3d(unreal.Vector(*scale))
    a.set_actor_label(label)
    return a

def put_interact(cm_loc, mesh_name, itype, label, action_text, rad_cm=26.0, single_use=False):
    cls = unreal.load_class(None, '/Script/BelowBroadway.BBInteractableActor')
    a = EAS.spawn_actor_from_class(cls, V(*cm_loc), R(0, 0, 0))
    if mesh_name:
        a.get_editor_property('visual_mesh').set_static_mesh(load_sm(mesh_name))
    a.set_editor_property('interact_type', itype)
    a.set_editor_property('action_label', action_text)
    a.set_editor_property('interact_radius', rad_cm * S)
    a.set_editor_property('single_use', single_use)
    a.set_actor_label(label)
    return a

def put_crumb(cm_loc, label):
    a = put_interact(cm_loc, 'BreadCrust', unreal.BBInteractType.CRUMB, label, 'Crumb', 10.0, True)
    a.set_actor_scale3d(unreal.Vector(.45, .45, .45)); a.set_editor_property('snap_to_surface', True)
    return a

def put_human(name, cm_loc, label, flashlight=False, idle_first=False, step='SFX_EMTBootThud'):
    a = EAS.spawn_actor_from_class(unreal.load_class(None, '/Script/BelowBroadway.BBHumanBootActor'), V(*cm_loc), R(0, 0, 0))
    a.set_editor_property('human_name', name); a.set_editor_property('enable_flashlight', flashlight)
    a.set_editor_property('idle_before_performance', idle_first); a.set_editor_property('step_sound_path', f'/Game/Audio/{step}.{step}')
    a.set_actor_label(label)
    return a

def put_zone(cm_loc, cm_ext, zone_id, label):
    cls = unreal.load_class(None, '/Script/BelowBroadway.BBZoneTriggerActor')
    a = EAS.spawn_actor_from_class(cls, V(*cm_loc), R(0, 0, 0))
    a.get_editor_property('trigger_box').set_box_extent(V(*cm_ext))
    a.set_editor_property('zone_id', zone_id)
    a.set_actor_label(label)
    return a

def spawn_broadway_stage(ox_cm, tag, with_rain=False, gain=1.0, lamp_gain=1.0):
    """Spawns the full photorealistic BelowBroadwayTeaser street, curb, drain, alley props & lighting!"""
    for n in ('Ground', 'Curb', 'Walls', 'Pipes', 'Dumpster', 'Crates', 'Pallet', 'Bags', 'Street', 'BroadwayAwning', 'AlleyClosure'):
        put_sm(n, (ox_cm, 0, 0), label=f'{tag}_{n}')
    for n in ('Water', 'Litter', 'Props', 'SignBlade', 'SignLiquor', 'Skyline'):
        put_sm(n, (ox_cm, 0, 0), label=f'{tag}_{n}', shadow=(n in ('Props', 'Litter')), no_col=True)
    if with_rain:
        for rx in (-200, 200, 600):
            r = put_sm('Rain', (ox_cm + rx, -60, 0), label=f'{tag}_Rain_{rx}', shadow=False, no_col=True)
            r.static_mesh_component.set_editor_property('bounds_scale', 12.0)
        sp = put_sm('Splash', (ox_cm, 0, 0), label=f'{tag}_Splash', shadow=False, no_col=True)
        sp.static_mesh_component.set_editor_property('bounds_scale', 4.0)

    # Exact Teaser v5 atmospheric sodium, neon & sky lighting!
    put_light('s', (ox_cm + 840, 60, 330), (ox_cm + 120, 0, 0), 5200 * gain, (1.0, .56, .24), 1600, outer_cone_angle=40, inner_cone_angle=12, source_radius=60, volumetric_scattering_intensity=1.6, specular_scale=.4)
    put_light('s', (ox_cm + 1000, -190, 420), (ox_cm + 380, 0, 0), 4200 * gain, (.50, .70, 1.0), 1700, outer_cone_angle=42, source_radius=60, volumetric_scattering_intensity=1.0, specular_scale=.4)
    put_light('s', (ox_cm + 95, 128, 215), (ox_cm + 70, 25, 0), 1050 * gain * lamp_gain, (1.0, .50, .17), 600, outer_cone_angle=62, inner_cone_angle=20, source_radius=12, volumetric_scattering_intensity=1.0)
    put_light('s', (ox_cm + 330, 128, 235), (ox_cm + 300, 20, 0), 800 * gain * lamp_gain, (1.0, .50, .17), 600, outer_cone_angle=60, inner_cone_angle=20, source_radius=12)
    put_light('r', (ox_cm + 690, 65, 220), (ox_cm + 200, 0, 0), 2600 * gain, (1.0, .16, .05), 1300, source_width=250, source_height=1200, volumetric_scattering_intensity=.8, specular_scale=.4)
    put_light('r', (ox_cm + 850, -195, 160), (ox_cm + 300, -60, 0), 900 * gain, (.1, .85, 1.0), 900, source_width=300, source_height=90, specular_scale=.4)
    put_light('r', (ox_cm + 150, -40, 700), (ox_cm + 150, -41, 0), 900 * gain, (.38, .55, 1.0), 1600, source_width=4000, source_height=1400, specular_scale=.35, cast_shadows=False)
    # Far end of the alley: the rat can climb the newspaper rack and the end wall, so they must read. Cool window spill from across the street.
    put_light('s', (ox_cm - 40, -150, 230), (ox_cm - 72, 45, 45), 900 * gain, (.55, .74, 1.0), 700, outer_cone_angle=34, inner_cone_angle=10, source_radius=30, specular_scale=.5)
    put_light('s', (ox_cm - 230, -110, 260), (ox_cm - 410, 25, 40), 1100 * gain, (.62, .76, 1.0), 800, outer_cone_angle=44, inner_cone_angle=12, source_radius=30, specular_scale=.5)

SKY_INTENSITY = 0.5

def new_world():
    """Empty level with the night fog, ambient light and exposure every scene uses. Start any new story level with this."""
    # Always build into a fresh blank world: LES.new_level() on an existing map keeps the old actors and duplicates everything
    world = unreal.EditorLoadingAndSavingUtils.new_blank_map(False)
    assert len([a for a in EAS.get_all_level_actors() if a.get_class().get_name() in ('StaticMeshActor', 'BBPrologueDirector')]) == 0

    # Teaser v5 Volumetric Exponential Height Fog
    fog = EAS.spawn_actor_from_class(unreal.ExponentialHeightFog, unreal.Vector(0, 0, 0))
    fc = fog.component
    fc.set_editor_property('fog_density', 0.016)
    fc.set_editor_property('fog_height_falloff', 0.02)
    fc.set_editor_property('enable_volumetric_fog', True)
    fc.set_editor_property('volumetric_fog_scattering_distribution', 0.55)
    fc.set_editor_property('volumetric_fog_extinction_scale', 1.15)
    fc.set_editor_property('volumetric_fog_distance', 9000.0)
    fc.set_editor_property('fog_inscattering_luminance', LC(.004, .006, .011))
    fc.set_editor_property('volumetric_fog_albedo', unreal.Color(r=215, g=222, b=235, a=255))

    # Night ambient: without a sky light every surface outside a direct light cone renders pure black
    sky = EAS.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 0))
    sc = sky.light_component
    sc.set_mobility(unreal.ComponentMobility.MOVABLE)
    sc.set_editor_property('source_type', unreal.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP)
    sc.set_editor_property('cubemap', unreal.load_asset('/Engine/EngineResources/GrayLightTextureCube'))
    sc.set_editor_property('lower_hemisphere_is_black', False)
    sc.set_intensity(SKY_INTENSITY)
    sc.set_light_color(LC(.50, .66, 1.0))
    sky.set_actor_label('NightSkyFill')

    ppv = EAS.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, 0))
    ppv.set_editor_property('unbound', True)
    pps = ppv.get_editor_property('settings')
    pps.set_editor_property('override_auto_exposure_method', True)
    pps.set_editor_property('auto_exposure_method', unreal.AutoExposureMethod.AEM_MANUAL)
    pps.set_editor_property('override_auto_exposure_apply_physical_camera_exposure', True)
    pps.set_editor_property('auto_exposure_apply_physical_camera_exposure', False)
    pps.set_editor_property('override_auto_exposure_bias', True)
    pps.set_editor_property('auto_exposure_bias', 0.20)
    ppv.set_editor_property('settings', pps)
    return world

def build_prologue_level():
    map_path = '/Game/Maps/L_Prologue_TheCage'
    world = new_world()

    # ==========================================================================
    # SCENE 0.1: FLUORESCENT WIRE — WHOLESALE BACKROOM (ox = 0 cm)
    # ==========================================================================
    put_sm('BackroomShell', (0, 0, 0), label='S01_BackroomShell')
    put_sm('UtilityCart', (0, 0, 0), label='S01_UtilityCart')
    put_sm('BackroomStock', (0, 0, 0), label='S01_BackroomStock')
    put_sm('BackroomTubs', (0, 0, 0), label='S01_BackroomTubs')
    for n in ('BreederBin', 'BinWireLid'):   # the camera may sit outside the clear cage and look in
        put_sm(n, (0, 0, 87.2), label='S01_' + n).static_mesh_component.set_collision_response_to_channel(unreal.CollisionChannel.ECC_CAMERA, unreal.CollisionResponseType.ECR_IGNORE)

    gnaw_cls = unreal.load_class(None, '/Script/BelowBroadway.BBGnawableActor')
    latch = EAS.spawn_actor_from_class(gnaw_cls, V(33.3, 15.2, 89.8), R(0, 0, 0))
    latch.get_editor_property('intact_mesh').set_static_mesh(load_sm('CornerLatch'))
    latch.set_editor_property('material_label', 'Cracked Plastic Latch')
    latch.set_editor_property('max_durability', 420.0)
    latch.set_editor_property('gnaw_range', 24.0 * S)
    latch.set_actor_label('S01_CornerLatch')

    # 4 Sleeping Huddled Sibling Rats tucked cleanly in the back-left pine-shaving nest mound!
    caged_cls = unreal.load_class(None, '/Script/BelowBroadway.BBCagedRatActor')
    for idx, (rx, ry, rz, yaw) in enumerate(((-22, -14, 89.6, 20), (-15, -16, 89.3, -25), (-24, -7, 89.2, -65), (-16, -9, 89.0, 110))):
        cr = EAS.spawn_actor_from_class(caged_cls, V(rx, ry, rz), R(0, yaw, 0))
        cr.set_editor_property('phase_offset', idx * 0.55)
        cr.set_actor_label(f'S01_SiblingRat_{idx}')

    put_scent((32, 15.2, 88.2), 180, unreal.ScentType.COOL_AIR, 'S01_Scent_CornerCrack', (0.24, 0.55, 0.55))
    put_scent((175, 4, 1.2), 0, unreal.ScentType.COOL_AIR, 'S01_Scent_AlleyDoor', (1.25, 1.0, 0.8))

    worker = put_human('HumanWorker', (0, 0, 0), 'S01_StockWorker', idle_first=True, step='SFX_WorkerFootstep')
    put_zone((374, 0, 8), (20, 46, 12), 'AlleyDoorEscape', 'S01_Trigger_AlleyEscape')

    # Rich overhead fluorescent lighting casting crisp wire-bar shadows onto golden pine curls & hero fur!
    fl_light = put_light('s', (18, -6, 238), (4, 2, 88), 920.0, (0.76, 1.0, 0.84), 650.0, outer_cone_angle=68, inner_cone_angle=24, source_radius=16, volumetric_scattering_intensity=1.2)
    fl_light.set_actor_label('S01_FluorescentTubeLight')
    put_light('r', (6, 0, 155), (6, 0, 86), 95.0, (0.74, 0.96, 0.84), 340.0, source_width=95, source_height=65, cast_shadows=False)
    put_light('r', (195, 0, 245), (195, 0, 0), 240.0, (0.66, 0.94, 0.78), 620.0, source_width=150, source_height=45)
    # Cool blue night moonlight & street glow seeping under the 4.6 cm steel alley door gap!
    put_light('s', (415, 0, 24), (310, 0, 2), 340.0, (0.42, 0.68, 1.0), 450.0, outer_cone_angle=46, source_radius=8, volumetric_scattering_intensity=2.0)

    # ==========================================================================
    # SCENE 0.2: FOUR INCHES OFF THE TILE — BROADWAY OVERHANG (ox = 3000 cm)
    # Placed on clear concrete sidewalk alcove x ~ 305 (completely clear of Crates@150 & Bags@220!)
    # ==========================================================================
    OX2 = 3000.0
    spawn_broadway_stage(OX2, 'S02', with_rain=False, gain=1.0, lamp_gain=1.2)
    put_sm('PopsDuffel', (OX2 + 322, 118, 15.1), (0, 0, 0), label='S02_PopsDuffel')
    put_sm('PopsBody', (OX2, 0, 0), label='S02_Pops')
    put_sm('NewspaperRack', (OX2 - 68, 62, 15.1), (0, 0, 0), label='S02_NewspaperRack')

    put_interact((OX2 + 282, 100, 15.2), 'BottleCap', unreal.BBInteractType.DRINK_WATER, 'S02_BottleCap', 'Drink', 24.0, True)
    put_interact((OX2 + 292, 93, 15.2), 'SaltineCracker', unreal.BBInteractType.EAT_CRACKER, 'S02_Saltine', 'Eat the cracker', 22.0, True)
    put_interact((OX2 + 302, 115, 18.0), None, unreal.BBInteractType.CURL_WARM_SLEEVE, 'S02_WarmSleeve', "Curl up with Pops", 28.0, False)

    relic_cls = unreal.load_class(None, '/Script/BelowBroadway.BBRelicActor')
    crust = EAS.spawn_actor_from_class(relic_cls, V(OX2 - 48, 28, 0.4), R(0, 22, 0))
    crust.get_editor_property('relic_mesh').set_static_mesh(load_sm('BreadCrust'))
    crust.set_editor_property('is_pops_relic', False)
    crust.set_editor_property('item_display_name', 'Dropped Bread Crust')
    crust.set_actor_label('S02_BreadCrust')

    put_scent((OX2 + 275, 88, 15.5), -162, unreal.ScentType.AMBER, 'S02_Scent_FoodTrailA', (1.15, 1.0, 0.85))
    put_scent((OX2 + 95, 36, 1.0), -174, unreal.ScentType.AMBER, 'S02_Scent_FoodTrailB', (1.10, 1.0, 0.85))

    put_zone((OX2 - 42, 28, 8), (38, 28, 16), 'CurbForageZone', 'S02_Trigger_BusZone')
    bus_hl = put_light('s', (OX2 + 1240, -230, 95), (OX2, 20, 10), 9000.0, (1.0, .93, .82), 2600.0, outer_cone_angle=22, source_radius=8, volumetric_scattering_intensity=0.35)
    bus_hl.set_actor_label('S02_MetroBusHeadlight')
    bus = put_sm('MetroBus', (OX2 + 1400, -2000, 0), (0, 90, 0), label='S02_MetroBus', movable=True, no_col=True)
    put_light('p', (OX2 + 296, 105, 38), None, 20.0, (1.0, 0.58, 0.22), 220.0, source_radius=12, cast_shadows=False)

    # ==========================================================================
    # SCENE 0.3: COLD HANDS — PRE-DAWN RAIN, EMT STROBES & CURB DRAIN (ox = 9000 cm)
    # ==========================================================================
    OX3 = 9000.0
    spawn_broadway_stage(OX3, 'S03', with_rain=True, gain=0.65, lamp_gain=0.0)
    put_sm('PopsDuffel', (OX3 + 322, 118, 15.1), (0, 0, 0), label='S03_PopsDuffel')
    put_sm('PopsBody', (OX3, 0, 0), label='S03_Pops')
    # Faint cold pre-dawn fill so the duffel interior reads as cloth, not a black void
    put_light('p', (OX3 + 296, 105, 38), None, 9.0, (.50, .66, 1.0), 220.0, source_radius=12, cast_shadows=False)
    put_sm('NewspaperRack', (OX3 - 68, 62, 15.1), (0, 0, 0), label='S03_NewspaperRack')

    put_interact((OX3 + 298, 115, 18.0), None, unreal.BBInteractType.NUDGE_COLD_HAND, 'S03_NudgePopsWrist', "Nudge Pops", 28.0, True)

    ring = EAS.spawn_actor_from_class(relic_cls, V(OX3 + 286, 98, 16.2), R(0, 0, 0))
    ring.get_editor_property('relic_mesh').set_static_mesh(load_sm('Ring'))
    ring.set_editor_property('is_pops_relic', True)
    ring.set_editor_property('item_display_name', "Pops' Wedding Band")
    ring.set_actor_label('S03_PopsWeddingBand')

    # EMTs: performances are baked in stage coordinates, so the actors sit at the stage origin (B walks the 15 cm sidewalk)
    emt_a = put_human('HumanEMTA', (OX3, 0, 0), 'S03_EMTBootPatrolA', flashlight=True)
    emt_b = put_human('HumanEMTB', (OX3, 0, 15.2), 'S03_EMTBootPatrolB')

    # Storm-drain shelter trigger + Teaser S2 pre-dawn rim light silhouetting the wet iron bars!
    put_zone((OX3 + 7, 58, 2), (26, 16, 12), 'CurbDrainShelter', 'S03_Trigger_CurbDrain')
    # Optional crumbs: some on the way, some that need a climb. Each drops onto the surface below its start point
    for i, c in enumerate(((110, 30, 8), (240, -40, 8), (236, 150, 88))): put_crumb(c, f'S01_Crumb{i + 1}')
    for i, c in enumerate(((OX2 + 200, 62, 24), (OX2 + 110, 18, 8), (OX2 - 68, 62, 125), (OX2 + 90, 100, 100))): put_crumb(c, f'S02_Crumb{i + 1}')
    for i, c in enumerate(((OX3 + 200, 66, 24), (OX3 + 130, 20, 8), (OX3 + 45, 34, 8))): put_crumb(c, f'S03_Crumb{i + 1}')
    put_light('s', (OX3 + 52, -18, 36), (OX3 + 7, 44, 4), 260.0, (0.52, 0.70, 1.0), 320.0, outer_cone_angle=34, source_radius=24)
    put_light('r', (OX3 + 12, 16, 18), (OX3 + 7, 44, 4), 18.0, (0.65, 0.80, 1.0), 160.0, source_width=65, source_height=34, cast_shadows=False)
    put_scent((OX3 + 290, 106, 15.5), -140, unreal.ScentType.PALE_BLUE, 'S03_Scent_ColdFade', (0.55, 0.75, 0.6))

    amb = put_sm('Ambulance', (OX3 + 900, -92, 0), label='S03_Ambulance', movable=True)
    put_light('p', (OX3 + 1000, -92, 215), None, 300.0, (.85, .93, 1.0), 420.0, source_radius=10)

    red_st = put_light('s', (OX3 + 480, -90, 85), (OX3 + 60, 40, 5), 0.0, (1.0, .03, .02), 1400.0, outer_cone_angle=48, source_radius=12, volumetric_scattering_intensity=1.6)
    red_st.set_actor_label('S03_EMTRedStrobe')
    blue_st = put_light('s', (OX3 + 440, -50, 85), (OX3 + 40, 40, 5), 0.0, (.04, .14, 1.0), 1400.0, outer_cone_angle=48, source_radius=12, volumetric_scattering_intensity=1.6)
    blue_st.set_actor_label('S03_EMTBlueStrobe')

    # ==========================================================================
    # PROLOGUE DIRECTOR & PLAYER START
    # ==========================================================================
    dir_cls = unreal.load_class(None, '/Script/BelowBroadway.BBPrologueDirector')
    director = EAS.spawn_actor_from_class(dir_cls, unreal.Vector(0, 0, 0), R(0, 0, 0))
    director.set_actor_label('PrologueDirector')
    director.set_editor_property('spawn01_cage', unreal.Transform(V(8.0, 9.0, 94.5), R(0.0, 12.0, 0.0)))
    director.set_editor_property('spawn02_overhang', unreal.Transform(V(OX2 + 308.0, 112.0, 22.0), R(0.0, -135.0, 0.0)))
    director.set_editor_property('spawn03_cold_hands', unreal.Transform(V(OX3 + 308.0, 112.0, 22.0), R(0.0, -135.0, 0.0)))
    director.set_editor_property('cage_corner_latch', latch)
    director.set_editor_property('stock_worker', worker)
    director.set_editor_property('fluorescent_light_actor', fl_light)
    director.set_editor_property('dropped_bread_crust', crust)
    director.set_editor_property('bus_headlight_actor', bus_hl)
    director.set_editor_property('bus_body_actor', bus)
    director.set_editor_property('ambulance_actor', amb)
    director.set_editor_property('pops_wedding_band', ring)
    director.set_editor_property('emt_boot_patrol_a', emt_a)
    director.set_editor_property('emt_boot_patrol_b', emt_b)
    director.set_editor_property('emt_red_strobe_actor', red_st)
    director.set_editor_property('emt_blue_strobe_actor', blue_st)
    director.set_editor_property('relic_skitter_start', V(OX3 + 282.0, 92.0, 16.0))
    director.set_editor_property('relic_skitter_end', V(OX3 + 20.0, 26.0, 0.5))

    ps = EAS.spawn_actor_from_class(unreal.PlayerStart, V(8.0, 9.0, 94.5), R(0, 12, 0))
    ps.set_actor_label('PlayerStart_Cage')

    assert unreal.EditorLoadingAndSavingUtils.save_map(world, map_path)
    print('DONE_LEVEL', map_path, 'actors', len(EAS.get_all_level_actors()))

if __name__ == '__main__':
    try:
        STEPS = os.environ.get('STEPS', 'tmal')
        if 't' in STEPS: import_textures()
        if 'm' in STEPS: build_materials()
        if 'g' in STEPS or 'a' in STEPS:
            import_meshes()
            import_audio()
        for d in ('Tex', 'Mat', 'Mesh', 'Audio'): EAL.save_directory('/Game/' + d, False, True)   # not Maps: those are in git
        if 'l' in STEPS: build_prologue_level()
        print('DONE_OK')
    except Exception:
        import traceback
        for l in traceback.format_exc().splitlines():
            print('PYFAIL ' + l)
