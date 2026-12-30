"""Recrea el paquete y las sumas de los archivos de Git. No modifica el MD ni los instaladores."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import json
import os
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "assets"))
from abrir import abrir_vg, VERSION_VG

ZIP = f"assets/VIDGEMSKILL-v{VERSION_VG}-Activos.zip"
SUMAS = "assets/SHA256SUMS.txt"


def comprobar(condicion, mensaje):
    if not condicion:
        raise ValueError(mensaje)


def sumas(datos):
    return "".join(f"{sha256(b).hexdigest()}  {n}\n" for n, b in sorted(datos)).encode()


def escribir_zip(destino, archivos):
    with tempfile.TemporaryDirectory(dir=destino.parent) as tmp:
        salida = Path(tmp)/destino.name
        with ZipFile(salida, "w", compression=ZIP_DEFLATED, compresslevel=9) as z:
            for nombre, b in sorted(archivos.items()):
                i = ZipInfo(nombre, (2026, 12, 30, 0, 0, 0))
                i.external_attr = 0o100644 << 16
                z.writestr(i, b, compress_type=ZIP_DEFLATED, compresslevel=9)
        with ZipFile(salida) as z:
            comprobar(z.testzip() is None, "ZIP incompleto")
            comprobar(all(z.read(k) == b for k, b in archivos.items()), "Cambió el contenido")
        os.replace(salida, destino)


def preparar():
    def leer(n):
        return (ROOT/n).read_bytes()
    nombres = set(subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode().split("\0"))
    nombres -= {"", SUMAS, ZIP}
    for n in nombres:
        comprobar((ROOT/n).is_file() and not (ROOT/n).is_symlink(), "Falta el archivo regular " + n)
        comprobar(not n.lower().endswith((".jks", ".keystore", ".p12", ".pem", ".key", ".pfx")),
                  "Revisa el índice de Git antes de publicar")
    vista, activos, indice = abrir_vg(ROOT/"VIDGEMSKILL.md")
    comprobar(vista == leer("assets/LECTURA.txt"), "Regenera la lectura")
    comprobar(indice == json.loads(leer("assets/indice.json")), "Regenera el índice")
    comprobar(f"<!-- VG_LECTURA {VERSION_VG} ".encode() in vista, "Versión inesperada")
    paquete = {n: leer(n) for n in ("VIDGEMSKILL.md", "LICENSE", "QA-RIGS.md", "CONTINUAR.md")}
    for nombre, b in activos.items():
        n = "assets/" + nombre
        comprobar(n in nombres and leer(n) == b, "Recurso sin registrar o modificado " + n)
        paquete[n] = b
    for n in ("LECTURA.txt", "indice.json", "HISTORIAL-1.0.0.txt"):
        paquete[n] = leer("assets/" + n)
    for n in ("README.md", "abrir.py", "montaje.py", "animar.mjs", "actuar.mjs", "cartografia.mjs", "vinetas.mjs",
              "geo/FUENTES.md", "geo/LICENSE-MIT.txt", "geo/LICENSE-MPL-2.0.txt",
              "vistas/Escritorio.jpg", "vistas/Vera.jpg", "vistas/Cartografia.png", "vistas/Vinetas.png"):
        paquete["assets/" + n] = leer("assets/" + n)
    for n in ("LECTURA.txt", "indice.json", "HISTORIAL-1.0.0.txt"):
        paquete["assets/README.md"] = paquete["assets/README.md"].replace(
            f"({n})".encode(), f"(../{n})".encode())
    paquete["LEEME.txt"] = f"""VIDGEMSKILL {VERSION_VG} · TecMarcX

Adjunta VIDGEMSKILL.md o usa LECTURA.txt si tu chat admite menos bytes.
Ambos contienen las reglas y el código. La lectura enumera los recursos.
Si hacen falta, adjunta por separado los de la carpeta assets.
Los datos de estudio sirven para reconstruir la acción con rigs.

El taller está en assets/README.md. Las fuentes y licencias de las capas
cartográficas están en assets/geo/FUENTES.md. Consulta LICENSE para el
material de TecMarcX. Verifica el paquete con SHA256SUMS.txt.

Los comandos de QA y mantenimiento se ejecutan desde el repositorio.
https://github.com/TecMarcX/VIDGEMSKILL/tree/v{VERSION_VG}
""".encode()
    paquete["SHA256SUMS.txt"] = sumas(paquete.items())
    escribir_zip(ROOT/ZIP, paquete)
    (ROOT/SUMAS).write_bytes(sumas((n, leer(n)) for n in nombres | {ZIP}))
    print(f"{ZIP} · {len(paquete)} entradas · {len(activos)} recursos · {len(nombres)+1} sumas externas")


if __name__ == "__main__":
    preparar()
