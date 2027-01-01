"""Lector de VIDGEMSKILL para Python 3.9+. Validación local, sin red ni ejecución de adjuntos."""
from pathlib import Path
import argparse
import base64
import hashlib
import json
import re
import zlib

VERSION_VG = "1.1.2"
CIERRE_VG = re.compile(rb"<!-- VG_FIN_SKILL ([0-9]+\.[0-9]+\.[0-9]+) SHA256 ([a-f0-9]{64}) -->\n\Z")
NOMBRE_VG = rb"(?:[a-z][a-z0-9_-]*/)?[a-zA-Z0-9_-]+\.(?:glb|sculta|png|wav|json|py|mjs)"
BLOQUE_VG = re.compile(rb"^(VG_GLTF_1|VG_DATA_1) (" + NOMBRE_VG +
                       rb") ([1-9][0-9]{0,6}) ([a-f0-9]{64})\n([a-zA-Z0-9+/=\n]+)\nVG_FIN$", re.M)
def huella(datos):
    return hashlib.sha256(datos).hexdigest()

def abrir_vg(ruta):
    ruta = Path(ruta)
    if not (1024 <= ruta.stat().st_size <= 10_000_000):
        raise ValueError("Tamaño del original fuera de intervalo")
    b = ruta.read_bytes()
    sello = CIERRE_VG.search(b)
    if not sello or sello[1].decode() not in {VERSION_VG,"1.1.0","1.0.2","1.0.1","1.0.0"} or huella(b[:sello.start()]) != sello[2].decode():
        raise ValueError("Sello incompleto o contenido distinto. Recupera el MD original en UTF-8 con LF.")
    if not b.startswith(b"---\nname: vidgemskill\n") or b.count(b"<!-- VIDGEMSKILL " + sello[1] + b" -->") != 1:
        raise ValueError("Cabecera inválida")
    b.decode("utf-8")
    activos, indice, texto, nombres = {}, [], [], set()
    inicio = total = 0
    for fila in BLOQUE_VG.finditer(b):
        nombre, n, sha = fila[2].decode(), int(fila[3]), fila[4].decode()
        if nombre.casefold() in nombres or n > 5_000_000 or total+n > 16_000_000:
            raise ValueError("Nombre repetido o tamaño no permitido")
        nombres.add(nombre.casefold())
        if any(p.split(".")[0].upper() in {"AUX","PRN","CON","NUL",*("COM"+str(j) for j in range(10)),*("LPT"+str(j) for j in range(10))} for p in nombre.split("/")):
            raise ValueError("Nombre reservado")
        crudo = base64.b64decode(fila[5].replace(b"\n",b""),validate=True)
        z = zlib.decompressobj()
        dato = z.decompress(crudo,n+1)
        if len(dato) != n or not z.eof or z.unused_data or z.unconsumed_tail or huella(dato) != sha:
            raise ValueError("Integridad del recurso: "+nombre)
        activos[nombre] = dato
        total += n
        indice.append(dict(nombre=nombre,bytes=n,sha256=sha,inicio=fila.start(),fin=fila.end()))
        texto.extend((b[inicio:fila.start()],f"VG_EXTERNO {nombre} {n} {sha}".encode()))
        inicio = fila.end()
    if not activos or len(activos) != len(re.findall(rb"^VG_(?:GLTF|DATA)_1 ", b, re.M)):
        raise ValueError("Falta un registro o tiene formato inválido")
    texto.append(b[inicio:sello.start()])
    lectura = b"".join(texto)
    lectura += f"<!-- VG_LECTURA {sello[1].decode()} ORIGINAL {huella(b)} ACTIVOS {len(activos)} -->\n".encode()
    return lectura, activos, dict(archivo=ruta.name,sha256=huella(b),bytes=len(b),
                                   sha256_lectura=huella(lectura),activos=indice)

def volcar_vg(ruta,destino,solo_texto=False):
    lectura, activos, indice = abrir_vg(ruta)
    raiz = Path(destino)
    raiz.mkdir(parents=True,exist_ok=False)
    (raiz/"LECTURA.txt").write_bytes(lectura)
    (raiz/"indice.json").write_text(json.dumps(indice,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    if not solo_texto:
        for nombre,dato in activos.items():
            p=raiz/"assets"/nombre
            p.parent.mkdir(parents=True,exist_ok=True)
            with p.open("xb") as out:
                out.write(dato)
    return indice

if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("documento",type=Path)
    cli.add_argument("destino",type=Path)
    cli.add_argument("--solo-texto",action="store_true")
    args=cli.parse_args()
    r=volcar_vg(args.documento,args.destino,args.solo_texto)
    print(r["bytes"],"bytes del original.",len(r["activos"]),"recursos verificados.",r["sha256"])
