"""Pruebas sintéticas del mismo manifiesto. No equivalen a visionar la producción final."""
import copy
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"assets"))
from montaje import (auditar_vg,ventanas_vg,colocar_foley_vg,leer_json_vg,vigencia_vg)

class Reloj(unittest.TestCase):
    def setUp(self):
        self.words=[
            dict(id="a",palabra="página",inicio="0.18",fin="0.49",frase_id="F1"),
            dict(id="b",palabra="página",inicio="1.205",fin="1.54",frase_id="F2")]
        self.plan=dict(meta=dict(fps=60,total_frames=120),
            planos=[dict(id="A",inicio=0,fin=60),dict(id="B",inicio=60,fin=120)],
            sync_events=[
              dict(id="vista",clave="pagina.cerrada",frase_id="F1",palabra="página",palabra_id="a",
                   plano_id="A",segundo_maestro="0.18",fin=60,prueba_visible="Borde quieto a la derecha"),
              dict(id="giro",clave="pagina.cruce",frase_id="F2",palabra="página",palabra_id="b",
                   plano_id="B",segundo_maestro="1.205",fin=110,preparacion=60,apoyo_previo="marco de cubierta",
                   prueba_visible="Canto cruza lomo",sfx=dict(tipo="pasada",objetivo="p1"))])
        self.observ=[
            dict(id="vista",palabra_id="a",clave="pagina.cerrada",audio_pts="0.18",primera_lectura=11,
                 evidencia_visual="f11",anterior_limpio=True,evidencia_audio="a"),
            dict(id="giro",palabra_id="b",clave="pagina.cruce",audio_pts="1.21",primera_lectura=73,
                 evidencia_visual="f73",evidencia_audio="b",anterior_limpio=True,preparacion_neutra=True,
                 efecto=dict(objetivo="p1",inicio_visible=68,ataque_pts="1.14",acento_pts="1.22",evidencia="b.wav"))]
        self.pts=[Fraction(i,60) for i in range(120)]
    def mirar(self):
        return auditar_vg(self.plan,self.words,self.pts,self.observ)
    def test_inmediato(self):
        r=self.mirar()
        self.assertEqual([x["ideal"] for x in r],[11,73])
        self.assertFalse(any(f["revisar"] for f in r))
        self.observ[1]["primera_lectura"]=74
        self.assertTrue(self.mirar()[1]["revisar"])
    def test_dos_anclas(self):
        for t in ["1.201","1.204","1.21","1.2166"]:
            self.observ[1]["audio_pts"]=t
            self.assertEqual(self.mirar()[1]["cuadro"],73)
        for t in ["1.15","1.2167","1.25","nan","1/0"]:
            self.observ[1]["audio_pts"]=t
            with self.assertRaises(ValueError):self.mirar()
    def test_orden_de_presentacion(self):
        for f in [0,42,119]:
            p=self.pts.copy()
            p[f]+=Fraction(1,120)
            with self.assertRaises(ValueError):auditar_vg(self.plan,self.words,p,self.observ)
        self.pts.pop()
        with self.assertRaises(ValueError):self.mirar()
    def test_otro_origen(self):
        desplazamiento=Fraction(11,7)
        for fila in self.observ:
            fila["audio_pts"]=Fraction(fila["audio_pts"])+desplazamiento
        for k in ("ataque_pts","acento_pts"):
            f=self.observ[1]["efecto"]
            f[k]=Fraction(f[k])+desplazamiento
        reloj=[v+desplazamiento for v in self.pts]
        self.assertEqual(len(auditar_vg(self.plan,self.words,reloj,self.observ,desplazamiento)),2)
    def test_reconocible_antes(self):
        for j in [0,1,60,72,75,110,120,False]:
            self.observ[1]["primera_lectura"]=j
            with self.assertRaises(ValueError):self.mirar()
    def test_entrada_neutra(self):
        self.observ[1]["preparacion_neutra"]=False
        with self.assertRaises(ValueError):self.mirar()
        self.observ[1]["preparacion_neutra"]=True
        self.plan["sync_events"][1]["preparacion"]=42
        with self.assertRaises(ValueError):self.mirar()
    def test_palabra_repetida(self):
        for campo,valor in [("palabra_id","a"),("palabra","pagina"),("frase_id","F1"),("plano_id","A"),("fin",73),("id","vista")]:
            p=copy.deepcopy(self.plan)
            p["sync_events"][1][campo]=valor
            with self.assertRaises(ValueError):ventanas_vg(p,self.words)
    def test_omision_y_duplicado(self):
        with self.assertRaises(ValueError):leer_json_vg('{"fps":45,"fps":60}')
        with self.assertRaises(ValueError):leer_json_vg('{"t":NaN}')
        self.assertEqual(leer_json_vg('{"t":1.205}')["t"],Fraction(241,200))
        self.observ.pop()
        with self.assertRaises(ValueError):self.mirar()
        self.observ.append(self.observ[0])
        with self.assertRaises(ValueError):self.mirar()
    def test_mudo(self):
        self.plan["meta"]["con_voz"]=False
        for e in self.plan["sync_events"]:
            del e["palabra_id"],e["palabra"]
            e["senal"]="acción autorizada"
        for v in self.observ:
            del v["audio_pts"],v["palabra_id"]
        self.words=[]
        self.assertIsNone(self.mirar()[0]["desvio_A"])
        self.observ[0]["audio_pts"]="0.179"
        with self.assertRaises(ValueError):self.mirar()
    def test_efectos(self):
        for k,x in [("objetivo","p2"),("acento_pts","1.29"),("ataque_pts","1.109"),("inicio_visible",74)]:
            f=copy.deepcopy(self.observ)
            f[1]["efecto"][k]=x
            with self.assertRaises(ValueError):auditar_vg(self.plan,self.words,self.pts,f)
        marcas=json.loads((ROOT/"assets/foley/marcas.json").read_text(encoding="utf-8"))
        for hz in [30,45,60]:
            for m in marcas.values():
                for cuadro in [0,1,7,13,24]:
                    r=colocar_foley_vg(m,hz,max(0,cuadro-2),cuadro,cuadro+6)
                    a,b=r["fuente"]
                    i,j=r["destino"]
                    self.assertEqual(b-a,j-i)
                    self.assertTrue(0<=a<=m["ancla"]<b<=m["muestras"])
                    self.assertEqual(m["ancla"]-a+i,r["muestra_impacto"])
                    self.assertLess(Fraction(i+m["ancla"]-a,48000)-Fraction(cuadro,hz),Fraction(1,48000))
    def test_candidato(self):
        sha=hashlib.sha256(b"fixture").hexdigest()
        self.plan["meta"]["sha256_mp4"]=sha
        pases=[dict(id=k,estado="PASS",sha256_mp4=sha,evidencia="nota "+k,tramos=[[0,60],[59,120]]) for k in "ABCDE"]
        self.assertEqual(len(vigencia_vg(self.plan,sha,pases)),5)
        for cambio in [dict(evidencia="nota A"),dict(tramos=[[0,60],[61,120]]),dict(estado="PENDIENTE"),dict(sha256_mp4="1"*64)]:
            p=copy.deepcopy(pases)
            p[-1].update(cambio)
            with self.assertRaises(ValueError):vigencia_vg(self.plan,sha,p)
        with self.assertRaises(ValueError):vigencia_vg(self.plan,sha,pases[:2])

if __name__=="__main__":unittest.main()
