"""Accesorios de mesa con pivotes locales, medidas métricas y marcas de acción."""
from pathlib import Path
import sys
from malla import Figura,np,suave

def lampara(path):
    f=Figura('Iris','Ajustar el haz',dict(unidad='m',nota='Vincula la luz de la escena al nodo Emisor. Eje local -Y; sombra suave de área.',contacto='Base',duracion_s=4))
    for id,c,r,m in [('esmalte','e56337',.32,.0),('base','23353c',.36,.32),('cable','222329',.78,.0),
        ('bisagra','c48141',.31,.82),('color','f8c090',.52,.0),('difusor','f7ecdc',.59,.0)]:
        f.material(id,c,r,m)
    f.material('bombilla','fff4d0',.33,0,[1.,.79,.53])
    p=f.perfil
    p('Base',0,(0,0,0),[(0,.094),(.003,.107),(.016,.107),(.023,.102),(.029,.088),(.032,.040)],'base',k=48)
    p('Base_color',0,(0,.015,0),[(0,.108),(.004,.108)],'esmalte',k=48)
    p('Soporte',0,(0,.03,0),[(0,.041),(.009,.037),(.013,.020),(.061,.016)],'bisagra')
    p('Interruptor',0,(-.064,.027,0),[(0,.012),(.012,.012),(.015,.009)],'esmalte')
    def junta(n,g):
        p(n,g,(0,0,0),[(-.022,.014),(-.019,.022),(.019,.022),(.022,.014)],'base',(90,0,0))
        for s in (-1,1):
            p(n+'_tapa_'+str(s),g,(0,0,s*.022),[(-.003,.013),(.002,.013),(.004,.009)],'bisagra',(90,0,0))
    g=f.node('Base_giro',0,(0,.089,0),(0,0,30))
    junta('Eje_base',g)
    for s in (-1,1):
        p('Vara_'+str(s),g,(0,0,s*.012),[(0,.007),(.235,.007)],'esmalte',k=16)
    p('Nervio',g,(0,0,0),[(.02,.003),(.219,.003)],'base',k=12)
    c=f.node('Codo',g,(0,.235,0),(0,0,-91))
    junta('Eje_codo',c)
    p('Brazo',c,(0,0,0),[(0,.011),(.26,.011)],'esmalte',k=16)
    p('Anilla',c,(0,0,0),[(.21,.012),(.225,.012)],'bisagra')
    h=f.node('Orientacion',c,(0,.26,0),(0,0,82))
    junta('Eje_pantalla',h)
    p('Portalamparas',h,(0,0,0),[(-.058,.029),(-.026,.026),(-.019,.012),(0,.011)],'base')
    p('Corte',h,(0,0,0),[(-.043,.0285),(-.036,.0285)],'bisagra')
    # Perfil de revolución con interior hueco y labio independiente
    from malla import rings
    def cubierta(n,per,m):
        k=48
        a=np.arange(k)*np.pi*2/k
        coords=np.array([(r*np.cos(t),y,r*np.sin(t)) for y,r in per for t in a])
        f.node(n,h,mesh=f.malla(n,coords,rings(len(per),k),m))
    cubierta('Pantalla',[(-.166,.103),(-.16,.104),(-.145,.103),(-.11,.092),(-.08,.070),(-.061,.048),(-.05,.024),(-.051,.020)],'esmalte')
    cubierta('Boveda',[(-.051,.020),(-.062,.044),(-.081,.066),(-.11,.088),(-.145,.099),(-.16,.100),(-.166,.099),(-.166,.103)],'difusor')
    f.aro('Borde',h,(0,-.165,0),.101,.0032,'bisagra',(90,0,0),48,8)
    p('Casquillo',h,(0,0,0),[(-.112,.019),(-.057,.018)],'base')
    f.esfera('Bombilla',h,(0,-.134,0),(.039,.042,.039),'bombilla')
    f.node('Emisor',h,(0,-.179,0),info={'direccion':[0,-1,0],'radio_m':.052})
    t=np.linspace(0,4,81)
    x=suave(t,[0,.4,1.35,1.58,2.4,3.48,3.7,4],[0,0,1.017,1,1,-.018,0,0])
    for pivote,a,b in [(g,30,-11),(c,-91,-26),(h,82,19)]:
        f.anima(pivote,t,[[0,0,a+v*b] for v in x])
    f.write(path)

def libro(path):
    f=Figura('Cuaderno','Pasar una hoja',dict(unidad='m',duracion_s=3.5,
        nota='Z positivo en el pie de página. El eje del lomo es Z. Reserva 12 mm en los cuatro bordes de cada cara.'))
    f.material('oliva','176366',.75)
    f.material('borde','18464b',.68)
    f.material('hoja','f3e8d2',.82)
    f.material('hoja_alt','e9ddbd',.78)
    f.material('filo','cea16b',.67)
    f.material('broche','c18240',.34,.72)
    f.material('cinta','cc5329',.75)
    from malla import cap,rings
    def plano(n,g,y,alto,ancho,largo,r,m,off,a):
        ang=np.linspace(0,np.pi/2,7)
        rows=[]
        for k,(X,Z) in enumerate(((ancho-r,largo-r),(r,largo-r),(r,-largo+r),(ancho-r,-largo+r))):
            for t in ang+k*np.pi/2:
                rows.append((X+r*np.cos(t),Z+r*np.sin(t)))
        k=len(rows)
        coords=np.array([(x,h,z) for h in [-alto/2,alto/2] for x,z in rows])
        p,t=cap(coords,rings(2,k),k)
        mesh=f.malla(n,p,t,m)
        return f.node(n,g,(off,y,0),(0,0,a),mesh=mesh)
    for s,label in [(-1,'izq'),(1,'der')]:
        ang=180 if s<0 else 0
        plano('Tapa_'+label,0,.002,.004,.158,.108,.009,'oliva',0,ang)
        plano('Guardas_'+label,0,.0045,.001,.151,.103,.008,'borde',.003*s,ang)
        for j in range(9):
            plano('Pliego_'+label+str(j),0,.0055+j*.001,.001,.148-(j%3)*.00035,.101,.007,
                'hoja_alt' if j%2 else 'hoja',.003*s,ang)
        f.node('Registro_'+label,0,(s*.077,.01405,0),info={'area_m':[.121,.178]})
    f.perfil('Lomo',0,(0,.007,0),[(-.108,.005),(.108,.005)],'borde',(90,0,0))
    for i in range(8):
        f.aro('Encuadernacion_'+str(i),0,(0,.008,(i-3.5)*.026),.0083,.00075,'broche',k=20,b=6)
    piv=f.node('Bisagra_pagina',0,(0,.015,0))
    pagina=plano('Pagina',piv,0,.00045,.142,.1,.006,'hoja',.0085,0)
    for s,key in ((1,'Anverso'),(-1,'Reverso')):
        f.node(key,pagina,(.071,s*.00024,0),info={'normal':[0,s,0],'area_m':[.118,.176]})
    plano('Cinta',0,.0047,.0004,.012,.123,.0009,'cinta',-.122,0)
    f.perfil('Seguro',0,(-.116,.005,.115),[(-.001,.0035),(.001,.0035)],'broche',k=12)
    t=np.linspace(0,3.5,71)
    q=suave(t,[0,.31,.52,.95,1.46,1.63,2.14,2.57,3.19,3.5],[0,0,8,91,180,179.8,180,124,0,0])
    f.anima(piv,t,[[0,0,v] for v in q])
    f.write(path)
if __name__=='__main__':
    lampara(Path(sys.argv[1])/'Iris.glb')
    libro(Path(sys.argv[1])/'Cuaderno.glb')
