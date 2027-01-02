"""Monólogo de ensayo. Mide contratos del guion y cruza el verificador MOV del Markdown."""
from fractions import Fraction as F
from pathlib import Path
import re
import sys
import unittest

ASSETS = Path(__file__).resolve().parents[1]/"assets"
sys.path.insert(0,str(ASSETS))
from montaje import revisar_vinetas_vg

texto=(ASSETS.parent/"VIDGEMSKILL.md").read_text(encoding="utf-8")
bloque=next(b for b in re.findall(r"^```python\n(.*?)^```$",texto,re.M|re.S)
            if "def verifica_movimiento_grafico(" in b)
namespace={}
exec(compile(bloque,"MOV-01 y MOV-02 del MD","exec"),namespace)
movimiento=namespace["verifica_movimiento_grafico"]


class Vinetas(unittest.TestCase):
    def setUp(self):
        self.pts=[F(f,60) for f in range(120)]
        self.plan=dict(meta=dict(fps=60,total_frames=120),
                       planos=[dict(id="mesa",inicio=0,fin=120)],sync_events=[])
        self.palabras=[]
        self.obs=[]
        self.unidades=[]
        self.evidencias=[]
        self.mov=dict(actividad=[],progresos=[],rastros={},plan_local={},hitos_dva=[])
        for i,(sujeto,verbo,recibe,antes,despues,palabra) in enumerate([
            ("yema","pulsar","tecla","arriba","abajo","pulsas"),
            ("campo","rechazar","dato","activo","bloqueado","falla"),
            ("soporte","encajar","base","libre","ocupada","tenemos"),
            ("frente","revelar","distintivo","oculto","visible","SkyDive")
        ]):
            f=i*30
            t=F(f,60)
            k="v"+str(i)
            r="r"+str(i)
            h="h"+str(i)
            p="p"+str(i)
            self.palabras.append(dict(id=p,palabra=palabra,frase_id="F",inicio=t,fin=t+F(1,4)))
            self.plan["sync_events"].append(dict(id=h,clave=k,plano_id="mesa",frase_id="F",palabra_id=p,
                    palabra=palabra,segundo_maestro=t,fin=f+30,prueba_visible=despues))
            self.obs.append(dict(id=h,clave=k,primera_lectura=f,anterior_limpio=True,palabra_id=p,
                                 evidencia_visual=despues,evidencia_audio=palabra,audio_pts=t))
            base=dict(id=k,grafico=sujeto,verbo=verbo,receptor=recibe,antes=antes,despues=despues)
            self.unidades.append(dict(**base,palabras=[p],hitos=[h],clase="mecanismo",idea=palabra,
                                      motivo_gesto_unico="un solo gesto de media duración"))
            self.evidencias.append(dict(**base,presencia=[(f,f+30)],aparece={h:(f,r)},rastros=[r],
                                        evidencia="ensayo-"+k))
            self.mov["actividad"].append((f,f+30,r))
            self.mov["progresos"].append((f,r))
            identidad=(sujeto,recibe,verbo,"accion_local")
            self.mov["plan_local"][r]=(f,f+30,*identidad)
            self.mov["rastros"][r]=(*identidad,{j:j-f+1 for j in range(max(0,f-1),f+30)},0)
            self.mov["hitos_dva"].append((h,f,*identidad,r))

    def verificar(self):
        return revisar_vinetas_vg(self.plan,self.palabras,self.pts,self.obs,self.unidades,
                                  self.evidencias,self.mov,verificar_mov=movimiento)

    def test_flujo_completo(self):
        self.assertEqual(self.verificar(),dict(unidades=4,hitos=4,palabras=4,representaciones_distintas=4,
                                                avances=4,cuadros=120))
        self.palabras.insert(2,dict(id="que",inicio=F(4,5),fin=F(9,10),palabra="que",frase_id="F"))
        with self.assertRaisesRegex(ValueError,"sin representación"):
            self.verificar()
        self.unidades[2]["palabras"].insert(0,"que")
        self.assertEqual(self.verificar()["palabras"],5)

    def test_hueco_de_un_cuadro(self):
        self.evidencias[1]["presencia"]=[(30,44),(45,60)]
        with self.assertRaisesRegex(ValueError,"sin viñeta en 44"):
            self.verificar()

    def test_gesto_que_no_se_ve(self):
        self.evidencias[2]["presencia"]=[(61,90)]
        with self.assertRaisesRegex(ValueError,"hito invisible"):
            self.verificar()

    def test_toma_muerta_disfrazada_de_movimiento(self):
        self.mov["rastros"]["r2"][-2].update({j:5 for j in range(60,90)})
        with self.assertRaisesRegex(ValueError,"movimiento sin resolver"):
            self.verificar()

    def test_el_siguiente_cuadro_no_prueba_el_gesto(self):
        serie=self.mov["rastros"]["r1"][-2]
        self.assertEqual(serie[29],0)
        self.assertEqual(serie[30],1)
        serie[30]=serie[29]
        with self.assertRaisesRegex(ValueError,"avance sin cambio local"):
            self.verificar()
        del serie[29]
        with self.assertRaisesRegex(ValueError,"PENDIENTE"):
            self.verificar()

    def test_cruza_la_lectura_del_verbo_con_dva(self):
        self.mov["progresos"].append((31,"r1"))
        self.mov["hitos_dva"][1]=("h1",31,*self.mov["rastros"]["r1"][:4],"r1")
        with self.assertRaisesRegex(ValueError,"DVA distinto"):
            self.verificar()

    def test_efecto_sin_grafico(self):
        for clase in ("camara","particulas","zoom","desenfoque","texto","color"):
            self.unidades[0]["clase"]=clase
            with self.assertRaisesRegex(ValueError,"efecto sin representación"):
                self.verificar()

    def test_rastro_ajeno_a_la_idea(self):
        self.unidades[0]["grafico"]="reloj"
        self.evidencias[0]["grafico"]="reloj"
        with self.assertRaisesRegex(ValueError,"gráfico principal"):
            self.verificar()

    def test_salto_de_identidad(self):
        self.evidencias[3]["aparece"]["h3"]=(89,"r3")
        with self.assertRaisesRegex(ValueError,"destiempo"):
            self.verificar()
        self.evidencias[3]["aparece"]["h3"]=(90,"r2")
        with self.assertRaisesRegex(ValueError,"destiempo"):
            self.verificar()

    def test_repeticion_no_cuenta_dos_veces(self):
        for registro in (self.unidades,self.evidencias):
            for clave in ("grafico","verbo","receptor","antes","despues"):
                registro[1][clave]=registro[0][clave]
        with self.assertRaises(ValueError):
            self.verificar()
        self.unidades[1]["motivo_repeticion"]="segundo intento solicitado"
        self.evidencias[1]["diferencia_visible"]="otra tecla"
        self.mov["rastros"]["r1"]=(*self.mov["rastros"]["r0"][:4],*self.mov["rastros"]["r1"][4:])
        self.mov["plan_local"]["r1"]=(30,60,*self.mov["rastros"]["r1"][:4])
        self.mov["hitos_dva"][1]=("h1",30,*self.mov["rastros"]["r1"][:4],"r1")
        self.assertEqual(self.verificar()["representaciones_distintas"],3)

    def test_dos_acciones_en_una_vineta(self):
        self.unidades[0].pop("motivo_gesto_unico")
        with self.assertRaises(ValueError):
            self.verificar()
        self.evidencias[0]["rastros"].append("tecla")
        self.evidencias[0]["enlace_visible"]="tecla se hunde"
        self.mov["actividad"].append((0,30,"tecla"))
        partes=("teclado","enter","bajar","respuesta")
        self.mov["rastros"]["tecla"]=(*partes,{f:-f for f in range(30)},0)
        self.mov["plan_local"]["tecla"]=(0,30,*partes)
        self.mov["progresos"].append((8,"tecla"))
        self.assertEqual(self.verificar()["avances"],5)

    def test_moods_y_vinetas(self):
        for serie,cantidad in [("M",32),("VI",40)]:
            ids=re.findall(r"^\| ("+serie+r"[0-9]{2}) · ",texto,re.M)
            self.assertEqual(ids,[serie+f"{i:02d}" for i in range(1,cantidad+1)])
        zona=texto.split("### Caso dirigido · Un agente, un problema",1)[1].split("**Durante la explicación",1)[0]
        puntos=re.findall(r"^\| (\d+,\d\d) · (\d+) \| ([^|]+) \|",zona,re.M)
        self.assertEqual(len(puntos),22)
        prev=-1
        for seg,f,_ in puntos:
            self.assertEqual(F(seg.replace(",","."))*60,int(f))
            self.assertTrue(prev<int(f)<=prev+60)
            prev=int(f)
        self.assertIn("SkyDive",puntos[-2][2])
        self.assertEqual(int(puntos[-2][1]),693)


if __name__=="__main__":
    unittest.main()
