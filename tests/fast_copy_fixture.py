"""Prueba la plantilla extraída del Markdown en una carpeta temporal."""
from pathlib import Path
import copy
import hashlib
import json
import re
import sys
import zipfile

root = Path(__file__).resolve().parents[1]
dest = Path(sys.argv[1])
dest.mkdir(parents=True, exist_ok=True)
md = (root / "VIDGEMSKILL.md").read_bytes()
src = md.decode("utf-8")
assert len(md) <= 10_000_000
assert src.count("<!-- FASTCOPY_VG INICIO -->") == src.count("<!-- FASTCOPY_VG FIN -->") == 1
p = src.index("<!-- FASTCOPY_VG INICIO -->")
q = src.index("<!-- FASTCOPY_VG FIN -->")
plantilla = src[p:q].split("```html\n")[1].split("\n```")[0]
body = src[q:].split("```python\n")[1].split("\n```")[0]
assert body.startswith("def fast_copy_vg(plantilla, fichas):")
assert src.index("REGLA OBLIGATORIA DE ENTREGA") < src.index("## L0")
assert src.count("def fast_copy_vg(") == 1
for n in [*(f"H{i}" for i in range(1,7)),*(f"P{i}" for i in range(1,6))]:
    assert f"| {n} · " in src
assert "probar las tres cajas" not in src
assert "control" not in plantilla.split("</html>")[-1]
assert src.count("VG_GLTF_1 ") >= 3
for id in ("tt-todo", "yt-titulo", "yt-descripcion", "fb-titulo", "fb-descripcion"):
    assert plantilla.count(f'id="{id}"') == 1
    assert plantilla.count(f'aria-controls="{id}"') == 2
ns={}
exec(compile(body,"fast_copy_vg","exec"),ns)
build=ns["fast_copy_vg"]
tt_title = '¿Lluvia & sol? ☔ <30°> "Lima"'
tt_desc = "¡Mira el arcoíris! 🌈 Un cambio de posición revela otros colores."
tt_tags = "#Lluvia #Luz #Óptica #Arcoíris #Ciencia"
yt_title = "¿Qué hay detrás del arcoíris? | Luz y gotas"
yt_desc = "Del sol a tus ojos. Aprende qué le ocurre a la luz dentro de una gota."
yt_tags = "#Luz #Lluvia #Sol #Óptica #Ciencia #Educación #Colores #Prisma #Física #Reflexión #Agua"
fb_title = "Lo que ves cuando sale el sol después de llover"
fb_desc = "¿Has seguido alguna vez un arcoíris? Los colores que ves dependen de dónde estás mirando.\n\nPrueba a moverte. La escena cambia porque otras gotas desvían la luz hacia tus ojos. En esta animación puedes seguir el recorrido de un rayo y ver por qué ocurre."
fb_tags = "#Arcoíris #Lluvia #Física #Naturaleza #CienciaCotidiana #Sol #LuzSolar #Fenómenos #Aprender"
fichas={k: dict(titulo=t, descripcion=d, hashtags=h.split()) for k,t,d,h in [
    ("tt",tt_title,tt_desc,tt_tags),("yt",yt_title,yt_desc,yt_tags),("fb",fb_title,fb_desc,fb_tags)]}
esperado={"tt-todo":"\n\n".join([tt_title,tt_desc,tt_tags]),"yt-titulo":yt_title,
          "yt-descripcion":yt_desc+"\n\n"+yt_tags,"fb-titulo":fb_title,"fb-descripcion":fb_desc+"\n\n"+fb_tags}
pagina,objetivos=build(plantilla,fichas)
assert esperado==objetivos
assert b"telef" not in pagina.lower()
assert b"&amp;" in pagina and b"&lt;30" in pagina
(dest/"index.html").write_bytes(pagina)
(dest/"original.html").write_text(plantilla,encoding='utf-8')
(dest/"campos.json").write_text(json.dumps(esperado,ensure_ascii=False),encoding="utf-8")
pruebas=0
def negativo(t, f):
    global pruebas
    try:
        build(t,f)
    except (KeyError,TypeError,ValueError):
        pruebas+=1
        return
    raise AssertionError("La plantilla aceptó un dato inválido")
for canal,k,v in [
    ("tt","hashtags",tt_tags.split()[:4]),("tt","hashtags",tt_tags.split()+["#Nube"]),
    ("tt","hashtags",["#Agua","#AGUA","#Lluvia","#Luz","#Sol"]),
    ("tt","hashtags",["#Sol","#Luz","#Agua","#Lluvia","sinEtiqueta"]),
    ("tt","titulo","  "),("tt","descripcion","primero\n\nsegundo"),
    ("yt","hashtags",["#Luz"+str(i) for i in range(61)]),
    ("yt","descripcion","Gancho #Ciencia"),("fb","titulo","Título de ejemplo"),
    ("fb","descripcion","Dos"),("fb","hashtags",[]),("fb","hashtags",["#dos palabras"]),
    ("yt","titulo","Título\nmal"),("fb","titulo","xxx\x00")]:
    f=copy.deepcopy(fichas)
    f[canal][k]=v
    negativo(plantilla,f)
for id in esperado:
    negativo(plantilla.replace('id="'+id+'"','id="duplicado"',1),fichas)
f=copy.deepcopy(fichas)
f["yt"]["hashtags"]=["#Tema"+str(i) for i in range(60)]
assert build(plantilla,f)[1]["yt-descripcion"].count("#")==60
f["yt"]["titulo"]='</pre><script>window.falso=true</script> & <p>luz</p>'
f["fb"]["hashtags"]=["#"+("f"*88),"#Óptica"]
x,e=build(plantilla,f)
assert x.count(b"<script>")==1
(dest/"escape.html").write_bytes(x)
print("Negativos rechazados",pruebas,"/ datos correctos, caracteres especiales y 60 etiquetas comprobados")
print("Skill",len(md),hashlib.sha256(md).hexdigest())
print("HTML",len(pagina),hashlib.sha256(pagina).hexdigest())
