"""Vera y la lupa. Estudio de agarre, cabello posterior y continuidad de silueta."""
from pathlib import Path
from malla import Figura, np, suave, Rotation
import sys

def crear(dest):
    f=Figura('Vera','Examinar y bajar',dict(unidad='m',duracion_s=4.8,
        nota='Clip condicional de mecánica. La lente es una abertura para componer el recorte del texto real.',
        marcas_s={'reposo':0,'levanta':.66,'examina':2.03,'baja':3.21,'reposo_final':4.8}))
    for id,c in dict(piel='bd7250',rubor='b25642',luz='ffe4c3',pelo='372433',
        hebra='573147',tinta='241627',iris='663f2b',ojo='fffaef',labio='883948',
        jersey='197b7b',sombra='175a60',punyo='39af9e',tejido='243249',costura='435878',
        suela='1b263a',cuero='863e2e',crema='f2d4ad',azul='11273c',cristal='97dddc').items():
        f.material(id,c,.34 if id in ['ojo','iris','cristal'] else .65)
    f.material('laton','eeb760',.28,.77)
    e=f.esfera; ruta=f.camino; p=f.perfil; aro=f.aro
    f.node('Suelo',0,info={'contacto':'plantas'})
    cadera=f.node('Pelvis',0,(0,.891,0))
    e('Cadera',cadera,(0,-.035,-.005),(.145,.128,.092),'tejido')
    for s,L in ((-1,'D'),(1,'I')):
        a=f.node('Cadera_'+L,cadera,(s*.078,-.055,0))
        p('Muslo_'+L,a,(0,0,0),[(-.411,.054,.064,.009),(-.391,.057,.068,.007),(-.23,.062,.073),(-.11,.076,.087),(-.014,.072,.082),(.042,.057,.067)],'tejido')
        rod=f.node('Rodilla_'+L,a,(0,-.393,.009))
        p('Pantalon_'+L,rod,(0,0,0),[(-.336,.044,.054,-.012),(-.323,.046,.058,-.012),(-.15,.059,.074,-.009),(-.078,.058,.067,-.003),(.012,.054,.063)],'tejido')
        p('Dobladillo_'+L,rod,(0,-.33,-.012),[(-.013,.046,.056),(.008,.048,.060),(.019,.047,.06)],'costura')
        pie=f.node('Tobillo_'+L,rod,(0,-.35,-.012),(0,s*10,0))
        p('Bota_'+L,pie,(0,0,0),[(-.072,.05,.123,.049),(-.059,.053,.128,.05),(-.042,.052,.118,.045),(-.027,.05,.084,.014),(-.004,.048,.06),(.031,.049,.057)],'cuero')
        p('Suela_'+L,pie,(0,0,0),[(-.093,.051,.123,.05),(-.088,.055,.129,.05),(-.067,.055,.129,.05),(-.064,.051,.127,.05)],'suela')
        p('Vivo_'+L,pie,(0,-.066,.05),[(-.003,.055,.129),(.003,.055,.129)],'crema')
        e('Boton_'+L,pie,(s*.047,.002,0),(.005,.013,.013),'laton',q=12)
        f.node('Planta_'+L,pie,(0,-.093,.055),info={'apoyo':True})
    torso=f.node('Torax',cadera)
    p('Sueter',torso,(0,0,0),[(-.042,.150,.099),(.016,.154,.1),(.075,.136,.09),(.13,.129,.09),(.244,.151,.103,.009),(.316,.167,.111,.009),(.376,.184,.093),(.401,.17,.082),(.422,.109,.068),(.434,.063,.056)],'jersey',k=36)
    p('Cintura',torso,(0,-.021,0),[(-.026,.151,.100),(-.02,.153,.102),(.012,.154,.102),(.017,.153,.101)],'sombra')
    p('Cuello_piel',torso,(0,.414,0),[(-.018,.072,.06),(.036,.051,.05),(.081,.047,.047),(.139,.058,.058)],'piel')
    p('Escote',torso,(0,.428,0),[(-.016,.107,.074),(.006,.089,.065),(.023,.065,.056),(.026,.061,.055)],'punyo')
    # La base queda dentro de la prenda y la mitad superior dentro de la cabeza.
    head=f.node('Craneo',torso,(0,.626,.007))
    f.node('Nuca',head,(0,-.05,-.102))
    p('Rostro',head,(0,0,0),[(-.135,.025,.045,.047),(-.127,.048,.062,.037),(-.108,.069,.075,.027),(-.077,.094,.089,.015),(-.043,.107,.103,.008),(.005,.11,.108,.004),(.055,.109,.106),(.094,.097,.094),(.13,.065,.065),(.145,.02,.024)],'piel',k=40)
    e('Nariz',head,(0,-.039,.111),(.014,.012,.016),'piel',q=16)
    e('Dorso_nariz',head,(0,-.024,.108),(.01,.021,.009),'piel',q=14)
    ruta('Sonrisa',head,[(-.029,-.073,.102,.0012),(-.012,-.079,.105,.0027),(.003,-.08,.105,.0031),(.018,-.077,.103,.002),(.028,-.071,.102,.0012)],'labio')
    e('Labio',head,(0,-.085,.101),(.018,.0036,.0025),'rubor',q=16)
    ojos=[]
    for s,L in ((-1,'D'),(1,'I')):
        e('Oreja_'+L,head,(s*.106,-.037,.005),(.021,.031,.016),'piel',q=16)
        e('Pendiente_'+L,head,(s*.113,-.06,.014),(.008,.01,.008),'laton',q=12)
        eye=f.node('Parpado_'+L,head,(s*.043,-.005,.102),(0,s*20,0))
        ojos.append(eye)
        e('Esclera_'+L,eye,(0,0,0),(.022,.013,.006),'ojo',q=16)
        e('Iris_'+L,eye,(-.001,0,.004),(.011,.012,.005),'iris',q=16)
        e('Pupila_'+L,eye,(-.001,.001,.008),(.0078,.0084,.0025),'tinta',q=16)
        e('Destello_'+L,eye,(-.004,.005,.0108),(.0027,.0027,.001),'ojo',q=10)
        ruta('Pestanyas_'+L,eye,[(-s*.021,.001,.002,.0008),(-s*.012,.011,.003,.0016),(s*.004,.013,.003,.0019),(s*.019,.008,.002,.002),(s*.025,.007,.002,.0004)],'tinta',10,6)
        ruta('Ceja_'+L,head,[(s*.021,.026,.110,.002),(s*.036,.031,.105,.004),(s*.057,.032,.096,.0036),(s*.074,.026,.084,.001)],'pelo',10,8)
        e('Mejilla_'+L,head,(s*.066,-.046,.089),(.014,.005,.002),'rubor',(0,s*37,0),q=14)
    e('Cabello_raiz',head,(0,.035,-.061),(.126,.134,.091),'pelo')
    e('Coronilla',head,(0,.106,-.009),(.123,.069,.126),'pelo',q=30)
    hair=f.node('Cabello_dorsal',head,(0,.025,-.092),info={'anclaje':'Craneo','secciones':7})
    for j in range(-3,4):
        x=j*.032
        d=abs(j)*.012
        v=(j%3)*.017
        ruta('Mechon_'+str(j),hair,[(x,.051,.029,.038),(x,.0,-.017,.052),(x*1.06,-.122,-.036,.052),
            (x*1.12+.012,-.229,-.053,.047),(x-.007,-.318+d,-.050,.041),(x*1.12,-.397+d+v,-.069,.020),(x+.011,-.421+d+v,-.073,.0008)],
            'pelo' if j%2==0 else 'hebra',17,10,flat=.82)
    for s,L in ((-1,'D'),(1,'I')):
        ruta('Sien_'+L,head,[(.03,.123,.011,.042),(s*.077,.108,.066,.047),(s*.101,.057,.052,.035),(s*.109,.006,.023,.025),(s*.112,-.071,.037,.019),(s*.106,-.119,.041,.006),(s*.097,-.135,.049,.0008)],'pelo',20,12,.86)
    ruta('Flequillo',head,[(.054,.138,.044,.029),(.015,.119,.091,.035),(-.037,.094,.101,.029),(-.079,.07,.083,.019),(-.105,.035,.069,.002)],'hebra',20,12,.62)
    # Cadenas independientes, con continuidad mediante esferas articulares.
    brazos={}
    for s,L in ((-1,'D'),(1,'I')):
        h=f.node('Hombro_'+L,torso,(s*.169,.37,0))
        e('Sisa_'+L,h,(0,0,0),(.058,.051,.067),'jersey')
        p('Manga_'+L,h,(0,0,0),[(-.279,.043,.049),(-.23,.049,.053),(-.128,.052,.057),(-.033,.057,.064),(.022,.051,.056)],'jersey')
        c=f.node('Codo_'+L,h,(0,-.272,0))
        e('Union_'+L,c,(0,0,0),(.048,.05,.052),'jersey')
        p('Antebrazo_'+L,c,(0,0,0),[(-.219,.034,.039),(-.19,.038,.041),(-.113,.045,.049),(-.03,.048,.053),(.012,.047,.051)],'jersey')
        p('Puño_'+L,c,(0,-.208,0),[(-.019,.033,.037),(-.012,.038,.041),(.018,.041,.044),(.021,.037,.042)],'punyo')
        p('Piel_'+L,c,(0,-.246,0),[(-.018,.025,.021),(.03,.029,.024)],'piel',k=16)
        w=f.node('Munyeca_'+L,c,(0,-.255,0))
        brazos[L]=(h,c,w)
        e('Articulacion_'+L,w,(0,0,0),(.025,.025,.026),'piel',q=16)
    iz=brazos['I'][2]
    e('Palma_I',iz,(0,-.036,.005),(.034,.051,.021),'piel',q=16)
    for j,(x,d) in enumerate([(-.022,.066),(-.006,.072),(.011,.066),(.026,.051)]):
        ruta('Dedo_I_'+str(j),iz,[(x,-.058,.006,.009),(x*1.15,-.086,.009,.0083),(x*1.22,-.066-d,.018,.006),(x*1.22,-.069-d,.018,.002)],'piel',8,7)
    ruta('Pulgar_I',iz,[(-.02,-.023,.008,.012),(-.035,-.043,.019,.011),(-.047,-.066,.024,.007),(-.048,-.069,.023,.002)],'piel',9,8)
    der=brazos['D'][2]
    e('Palma_D',der,(-.008,.0,.027),(.024,.041,.042),'piel',q=18)
    grip=f.node('Agarre_D',der,(.007,.0,.053),info={'eje':'+Y','radio_m':.012})
    for j in range(4):
        y=.026-j*.017
        ruta('Dedo_D_'+str(j),grip,[(-.020,y,-.018,.009),(-.019,y,.009,.009),(-.006,y,.019,.0087),(.01,y,.016,.008),(.016,y,.005,.007),(.016,y,-.002,.002)],'piel',12,8)
    ruta('Pulgar_D',grip,[(-.008,.009,-.035,.014),(.014,.017,-.019,.012),(.021,.014,-.008,.011),(.023,.021,.008,.009),(.019,.023,.014,.003)],'piel',10,8)
    lupa=f.node('Lupa',grip,info={'uso':'análisis óptico condicional','escala_fija':True})
    p('Mango',lupa,(0,0,0),[(-.078,.006),(-.075,.012),(-.067,.013),(.126,.012),(.135,.009)],'azul')
    p('Casquillo',lupa,(0,0,0),[(.126,.013),(.134,.013),(.14,.010),(.181,.008),(.188,.014)],'laton')
    p('Remate',lupa,(0,0,0),[(-.081,.009),(-.077,.013),(-.070,.013)],'laton')
    lente=f.node('Centro_lente',lupa,(0,.273,0),info={'radio_util_m':.080,'normal':'+Z'})
    aro('Montura',lente,(0,0,0),.088,.008,'azul',k=48)
    aro('Ajuste',lente,(0,0,.005),.086,.0034,'laton',k=48)
    ruta('Brillo',lente,[(-.071,.028,.007,.001),(-.063,.044,.007,.003),(-.047,.06,.007,.002),(-.028,.071,.007,.0004)],'cristal',9,6)
    # Transformaciones locales derivadas de la orientación absoluta deseada.
    t=np.linspace(0,4.8,97)
    m=[0,.45,.66,1.56,2.03,2.85,3.21,4.21,4.55,4.8]
    peso=suave(t,m,[0,0,.015,.83,1,1,.94,.04,0,0])
    giro=suave(t,m,[0,-1,-2,2,3,1,-1,1,0,0])
    def lista(x,y,z):
        return np.stack(np.broadcast_arrays(x,y,z),axis=-1)
    def mat(v):return Rotation.from_euler('xyz',v,degrees=True)
    def loc(a,b):return (mat(a).inv()*mat(b)).as_euler('xyz',degrees=True)
    tronco=lista(1.6*peso,-1.6*peso,1.5*peso)
    f.anima(torso,t,tronco)
    f.anima(head,t,lista(giro*.8,-4*peso-giro,1.7*peso))
    lag=suave(np.maximum(0,t-.14),m,[0,-1,-2,2,3,1,-1,1,0,0])-giro
    f.anima(hair,t,lista(1.7*lag-2*peso,1.2*lag,1.6*lag))
    for g in ojos:
        tt=[0,.41,.48,.55,2.58,2.65,2.74,4.8]
        f.anima(g,tt,[[1,v,1] for v in (1,1,.07,1,1,.07,1,1)],'scale')
    for L,(h,c,w) in brazos.items():
        if L=='D':
            hombro=lista(-10-31*peso,0,-11+6*peso)
            codo=lista(-65-73*peso,17+36*peso,0)
            mano=lista(-5+5*peso,giro,.5+1.3*peso)
            # Inclinación hacia el centro, la lente sigue al agarre.
            mano[:,2]*=-1
        else:
            hombro=lista(-4+6*peso,0,12+3*peso)
            codo=lista(-20+6*peso,4,4+5*peso)
            mano=lista(-12+3*peso,-49,4*peso)
        for g,u,v in ((h,tronco,hombro),(c,hombro,codo),(w,codo,mano)):
            rot=loc(u,v)
            f.json['nodes'][g]['rotation']=mat(rot[0]).as_quat().tolist()
            f.anima(g,t,rot)
    f.write(dest)
if __name__=='__main__':crear(sys.argv[1])
