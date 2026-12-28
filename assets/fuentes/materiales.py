"""Atlas VIDGEMSKILL. Campos periódicos, normales en espacio tangente y ORM.
Cada familia tiene escala, semilla y relieve propios. Solo se necesita NumPy,
SciPy y Pillow para regenerar los mapas. Para usarlos, basta un lector PNG.
"""
from pathlib import Path
import sys, math, json, hashlib
import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image

# lado de una repetición en metros, relieve en mm, propósito, color sRGB
MATS = {
 'lino': (.106, .23, 'camisa, cortina o estuche de tejido plano', '#bdab91'),
 'roble': (.45, .29, 'tapa de mesa, canto o zócalo con veta', '#a36b43'),
 'papel': (.22, .052, 'fibra de hoja, cartulina o cubierta mate', '#eee8db'),
 'gres': (.32, .72, 'arcilla cocida con esmalte mineral', '#598789'),
 'acero': (.30, .035, 'chapa pulida a cepillo, sin pintura', '#bcc0c5'),
 'goma': (.18, .32, 'suela, junta o empuñadura moldeada', '#383d48'),
 'pizarra': (.70, 1.25, 'placa, muro o baldosa estratificada', '#505b62'),
 'cuero': (.18, .30, 'correa, cubierta, tapizado de grano fino', '#864b31'),
 'sarga': (.085, .17, 'costura, pantalón o chaqueta de algodón', '#384f6e'),
 'yeso': (.65, .81, 'pared o cielo raso de grano blanco', '#d2c3ae'),
 'fieltro': (.08, .18, 'paño, interior de estuche, base de apoyo', '#4e786c'),
 'corcho': (.23, .65, 'tapón, tablón o salvamanteles', '#bd8755'),
}
def rnd(seed):
    return int.from_bytes(hashlib.sha256(seed.encode()).digest()[:4], 'big')
def normaliza(h):
    return (h-h.mean()) / max(h.std(),1e-8)
def recorta(t):
    return np.clip(t,0,1)
def mat(nombre,n=256):
    lado, mm, uso, color=MATS[nombre]
    random=np.random.default_rng(rnd('VG:'+nombre))
    y,x=(np.indices((n,n))+.5)/n
    tau=math.tau
    def ruido(rx,ry=None):
        # La convolución circular evita una costura entre dos baldosas.
        ry=rx if ry is None else ry
        return normaliza(gaussian_filter(random.normal(size=(n,n)),(n/ry,n/rx),mode='wrap'))
    def relieve_celulas(k,desvio):
        # Dos distancias más próximas en un toro de una unidad de lado.
        centros=random.uniform(-desvio,desvio,(k,k,2))+.5
        ax=x*k
        ay=y*k
        i=ax.astype(int); j=ay.astype(int)
        cerca=lejos=np.full_like(x,1e9)
        for dy in [-1,0,1]:
            for dx in [-1,0,1]:
                u,v=centros[(j+dy)%k,(i+dx)%k].transpose(2,0,1)
                d=np.hypot(ax-i-dx-u,ay-j-dy-v)
                lejos=np.minimum(lejos,np.maximum(d,cerca))
                cerca=np.minimum(cerca,d)
        return cerca,lejos-cerca
    polvo,grano,fondo=ruido(400),ruido(100),ruido(9)
    metal=0.
    if nombre in ('lino','sarga'):
        doble=nombre=='sarga'
        k=36 if doble else 28
        u=k*x+ruido(9,16)*.085
        v=k*y+ruido(15,11)*.10
        a=(1-np.cos(tau*u))*.5
        b=(1-np.cos(tau*v))*.5
        par=(np.floor(u)+np.floor(v))%(3 if doble else 2)
        encima=(par<1).astype(float)
        h=np.maximum(a*(.43+.57*encima),b*(1-.57*encima))
        h=gaussian_filter(h,n/512,mode='wrap')+.03*polvo
        tinte=(encima-.55)*(20 if doble else 7)+2*polvo+1.8*fondo+7*(h-.6)
        rug=.81-.08*(h-.55)+.016*grano
    elif nombre=='roble':
        veta=x+.019*ruido(11,4)+.004*ruido(50,9)+.009*np.sin(tau*(2*y+x))
        iris=((.5+.5*np.cos(17*tau*veta))**5)
        poro=ruido(230,35)
        h=.25*ruido(65,13)-.46*iris+.18*poro+.1*grano
        tinte=9*ruido(32,7)+3.9*poro-22*iris+4.7*fondo
        rug=.50-.036*h+.012*grano
    elif nombre=='papel':
        fibras=np.maximum(0,ruido(29,310)-1.26)+np.maximum(0,ruido(232,32)-1.45)
        h=.5*grano+.35*polvo+.50*fibras+.24*fondo
        tinte=1.8*fondo+1.6*grano-2.5*fibras
        rug=.83+.018*grano+.01*polvo
    elif nombre=='gres':
        mote=recorta(ruido(165)*1.75-3.4)
        h=.40*fondo+.13*ruido(35)+.023*grano-.42*mote
        tinte=5.2*ruido(14)+2.8*fondo-60*mote+1.5*grano
        rug=.22+.035*ruido(19)+.088*mote+.006*grano
    elif nombre=='acero':
        lineas=ruido(4,510)
        rastro=ruido(14,390)
        h=.63*lineas+.15*rastro+.05*polvo
        tinte=4*lineas+2*rastro+.84*grano+.97*fondo
        rug=.31+.025*rastro+.045*lineas+.007*grano
        metal=1.
    elif nombre=='goma':
        baldosas=np.maximum(abs((x*24+.5)%1-.5),abs((y*24+.5)%1-.5))
        h=.85*recorta((.49-baldosas)*6)+.047*grano+.018*polvo
        tinte=1.9*grano+.77*polvo+1.8*fondo
        rug=.73+.019*grano+.022*fondo
    elif nombre=='pizarra':
        beta=np.sin(tau*(8*y+3*x+.14*ruido(10,15)+.08*ruido(33)))
        h=.22*np.tanh(beta*4)+.48*ruido(10,18)+.12*ruido(52)+.038*polvo
        tinte=7*fondo+3*grano+9*h+3.5*beta
        rug=.71+.052*ruido(16)-.02*h+.012*polvo
    elif nombre=='cuero':
        _,orilla=relieve_celulas(31,.45)
        h=.5*np.tanh(6*orilla)+.08*fondo+.057*grano+.02*polvo
        tinte=11*(h-.4)+2*grano+4*fondo
        rug=.47+.037*grano-.086*(h-.38)
    elif nombre=='yeso':
        h=.3*fondo+.31*ruido(43)+.16*grano+.055*polvo
        tinte=2*fondo+1.6*grano+1.5*ruido(25)
        rug=.86+.018*grano+.018*ruido(22)
    elif nombre=='fieltro':
        red=ruido(255,58)*ruido(64,334)
        h=.18*grano+.24*polvo+.16*red+.11*fondo
        tinte=3*fondo+4*grano+5*polvo+2.2*red
        rug=.87+.022*grano+.015*polvo
    else:
        d,orilla=relieve_celulas(20,.43)
        huecos=recorta(ruido(92)-1.3)
        h=.4*np.tanh(orilla*6)-.3*d+.05*polvo-.35*huecos
        tinte=13*ruido(62)+6*grano+11*fondo-28*huecos-18*d
        rug=.73+.064*grano-.031*h
    base=np.array(list(bytes.fromhex(color[1:])),float)
    # No se incorpora la iluminación a la capa de color.
    rgb=base[None,None,:]+tinte[:,:,None]*np.clip(base/base.mean(),.7,1.3)
    z=h*mm*.001
    delta=lado/n
    dx=(np.roll(z,-1,1)-np.roll(z,1,1))/(2*delta)
    dy=(np.roll(z,-1,0)-np.roll(z,1,0))/(2*delta)
    normal=np.stack([-dx,dy,np.ones_like(x)],axis=-1)
    normal/=np.linalg.norm(normal,axis=-1,keepdims=True)
    # AO exclusivamente de microrelieve. La sombra de contacto se calcula en escena.
    concavo=np.maximum(gaussian_filter(h,n/60,mode='wrap')-h,0)
    ao=np.clip(1.-concavo*.22,.76,1)
    orm=np.stack([ao,np.clip(rug,.08,.98),np.full_like(x,metal)],axis=-1)
    return dict(base=np.clip(rgb,0,255),normal=(normal+1)*127.5,orm=orm*255), dict(
        lado_m=lado,escala_relieve_mm=mm,uso=uso,resolucion=n,color_base=color,
        rugosidad_media=round(float(orm[:,:,1].mean()),4), metalico=int(metal))
def generar(dest,res):
    dest=Path(dest)
    dest.mkdir(parents=True,exist_ok=True)
    metadatos={}
    for nombre,n in res.items():
        mapas,metadatos[nombre]=mat(nombre,n)
        total=0
        for pieza,datos in mapas.items():
            path=dest/f'{nombre}-{pieza}.png'
            Image.fromarray(np.rint(datos).astype('uint8')).save(path,compress_level=9)
            total+=path.stat().st_size
        print(nombre,n,total,flush=True)
    out=json.dumps(metadatos,indent=2,ensure_ascii=False)
    (dest/'atlas.json').write_text(out+'\n',encoding='utf-8')
if __name__=='__main__':
    generar(sys.argv[1],{k:int(sys.argv[2]) if len(sys.argv)>2 else 256 for k in MATS})
