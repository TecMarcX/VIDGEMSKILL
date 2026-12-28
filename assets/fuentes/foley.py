"""Foley de acciones sin música. PCM mono de 16 bits a 48 kHz. Anclaje en muestras."""
from pathlib import Path
import numpy as np
from scipy.signal import butter,sosfilt
import sys, wave, json
F=48000
def producir(tipo,dur_ms,impacto_ms,semilla=0):
    n=round(F*dur_ms/1000)
    rng=np.random.default_rng(900+semilla)
    t=np.arange(n)/F
    a=t-impacto_ms/1000
    def ruido(lo,hi):
        v=sosfilt(butter(3,[lo,hi],btype='bandpass',fs=F,output='sos'),rng.standard_normal(n))
        return v/max(v.std(),1e-9)
    def pulso(x,ataque,cola):
        x=np.maximum(x,0.)
        return (-np.expm1(-x/ataque))*np.exp(-x/cola)
    def golpe(offset,mods,ru):
        x=a-offset
        out=np.zeros_like(t)
        for i,(hz,vol,decay) in enumerate(mods):
            out+=vol*np.sin(np.pi*2*hz*x)*pulso(x,.0002,decay)
        return out+ru*ruido(520,12700)*pulso(x,.0004,.0038)
    def env(x,banda):
        return np.exp(-.5*(x/banda)**2)
    if tipo=='cristal':
        x=golpe(0,[(1427,.36,.082),(3194,.74,.132),(5071,.44,.065),(7743,.2,.031)],.56)
        x+=ruido(4800,12800)*pulso(a,.001,.034)*.09
    elif tipo=='ceramica':
        x=golpe(0,[(418,.4,.037),(1183,.84,.062),(2221,.52,.045),(3786,.23,.021)],.44)
        x+=golpe(.039,[(406,.09,.019),(1117,.19,.022)],.08)
    elif tipo=='mesa':
        x=golpe(0,[(132,.8,.027),(341,.5,.022),(477,.22,.02),(810,.21,.008)],.17)
        x+=ruido(135,825)*pulso(a,.0007,.028)*.31
    elif tipo=='papel':
        x=ruido(1200,6900)*(.6*env(a+.094,.046)+env(a-.023,.037)+.64*env(a-.09,.037))
        x*=(.8+.15*ruido(14,50))
        x+=ruido(330,1800)*1.4*pulso(a,.003,.033)
    elif tipo=='rotulo':
        x=golpe(0,[(891,.7,.014),(1158,.61,.019),(2548,.4,.014)],.48)+golpe(.021,[(514,.26,.016)],.28)
    elif tipo=='lapiz':
        x=ruido(1600,8800)*(.58+.22*ruido(12,42))
        x*=.87*env(a-.052,.039)+.43*env(a-.126,.026)+env(a-.204,.03)
        x+=golpe(0,[(906,.64,.006)],.41)
    elif tipo=='interruptor':
        x=golpe(0,[(420,.65,.008),(1973,.91,.015),(3162,.3,.008)],.62)
        x+=golpe(.036,[(819,.71,.012),(2496,.52,.017)],.46)
    elif tipo=='bisagra':
        x=ruido(200,1180)*env(a+.103,.068)*.37
        x+=golpe(0,[(529,.7,.028),(1806,.42,.051),(4211,.48,.033)],.37)
    elif tipo=='tela':
        x=ruido(350,4400)*(.74*env(a+.064,.062)+.32*env(a-.08,.05))
        x*=.9+.16*ruido(21,47)
    elif tipo=='paso-blando':
        x=.57*ruido(90,660)*pulso(a,.001,.032)+.25*ruido(560,2650)*pulso(a-.06,.007,.034)
        x+=golpe(0,[(82,.65,.032),(152,.31,.02)],.046)
    elif tipo=='paso-duro':
        x=golpe(0,[(114,.53,.029),(232,.24,.017),(926,.62,.009)],.48)
        x+=golpe(.078,[(163,.5,.028),(589,.14,.025)],.23)
        x+=.18*ruido(100,1170)*pulso(a-.052,.003,.028)
    elif tipo=='deslizar':
        x=ruido(270,1450)*env(a,.045)+.47*ruido(90,300)*env(a-.041,.049)+.25*ruido(700,3800)*env(a+.036,.036)
    elif tipo=='acercar':
        x=.51*ruido(105,270)*env(a+.032,.066)+.73*ruido(480,2560)*env(a,.024)
        x+=golpe(0,[(196,.95,.042),(423,.24,.014)],.04)
    elif tipo=='agua':
        x=.81*ruido(600,6100)*pulso(a,.001,.025)
        for k in range(16):
            u=a-.002-rng.uniform(0,.115)
            fr=rng.uniform(540,2810)
            x+=np.sin(2*np.pi*fr*(u+u**2*2.5))*rng.uniform(.072,.36)*pulso(u,.0005,.016)
    else: raise KeyError(tipo)
    # Retirar continua por debajo de los transitorios y cerrar el último tramo sin clic.
    x=sosfilt(butter(2,33,btype='highpass',fs=F,output='sos'),x)
    x*=np.clip(t/.001,0,1)*np.clip((t[-1]-t)/.017,0,1)
    return np.round(x/np.max(np.abs(x))*21800).astype('<i2')
EVENTOS=[
('cristal',625,2,'contacto breve con vidrio íntegro'),
('ceramica',346,2,'taza apoyada en superficie firme'),
('mesa',219,2,'apoyo seco de objeto sobre madera'),
('papel',420,196,'página al cruzar el lomo'),
('rotulo',107,2,'confirmación tipográfica discreta'),
('lapiz',311,2,'punta al tocar el papel'),
('interruptor',131,2,'clic mecánico y retorno'),
('bisagra',330,180,'cierre de articulación con tope'),
('tela',407,196,'pico del roce de manga o abrigo'),
('paso-blando',249,2,'talón en superficie amortiguada'),
('paso-duro',237,2,'zapato con suela firme'),
('deslizar',299,143,'cruce de dos planos contiguos'),
('acercar',329,173,'llegada de travelling corto'),
('agua',244,2,'contacto de gota con agua')]
def generar(dest):
    carpeta=Path(dest)
    carpeta.mkdir(parents=True,exist_ok=True)
    datos={}
    for i,(id,dur,marca,accion) in enumerate(EVENTOS):
        onda=producir(id,dur,marca,i)
        name=id
        with wave.open(str(carpeta/(name+'.wav')),'wb') as fp:
            fp.setparams((1,2,F,len(onda),'NONE','not compressed'))
            fp.writeframes(onda.tobytes())
        datos[name]=dict(hz=F,muestras=len(onda),ancla=round(marca*F/1000),accion=accion)
    (carpeta/'marcas.json').write_text(json.dumps(datos,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':generar(sys.argv[1])
