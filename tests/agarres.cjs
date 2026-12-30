// Pruebas de la guía con Three r169. No hay descargas, claves ni escenas externas.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const {execFileSync} = require("node:child_process");
const {createHash} = require("node:crypto");
const {pathToFileURL} = require("node:url");
const path = require("node:path");
const T = require("three");

const raiz = path.resolve(__dirname, "..");
const archivo = path.join(raiz, "assets", "LECTURA.txt");
const texto = fs.readFileSync(archivo, "utf8");
const programas = Array.from(texto.matchAll(/^```js\n([\s\S]*?)^```$/mg), m => m[1])
  .filter(s => /function (mundoVoxel|fichaCorporalVG|personajeTallerVG|aplicarBrazoVG|pruebaRepartoVG)\(/.test(s));
const vg = new Function(programas.join("\n") +
  "\nreturn {mundoVoxel,fichaCorporalVG,personajeTallerVG,aplicarBrazoVG,pruebaRepartoVG}")();
const kit = vg.mundoVoxel(T);
const punto = o => o.getWorldPosition(new T.Vector3());
const ejes = [new T.Vector3(1,0,0), new T.Vector3(0,1,0), new T.Vector3(0,0,1)];

// Las mallas del kit son cajas unitarias. Ejes de cada caja más los nueve productos cruzados.
function caja(o) {
  assert.equal(o.geometry.type, "BoxGeometry");
  const q = o.getWorldQuaternion(new T.Quaternion());
  const semiejes = o.getWorldScale(new T.Vector3()).multiplyScalar(.5).toArray();
  return {p:punto(o), e:semiejes, v:ejes.map(d => d.clone().applyQuaternion(q))};
}
function solape(a, b) {
  const distancia = a.p.clone().sub(b.p);
  const radio = (c, eje) => c.v.reduce((r, n, i) => r + Math.abs(eje.dot(n))*c.e[i], 0);
  let h = Infinity;
  for (const k of [...a.v, ...b.v, ...a.v.flatMap(u => b.v.map(v => u.clone().cross(v)))]) {
    if (k.lengthSq() < 1e-14) continue;
    k.normalize();
    h = Math.min(h, radio(a,k) + radio(b,k) - Math.abs(k.dot(distancia)));
    if (h < 0) break;
  }
  return h;
}
function pruebaFarol(actor, brazo, N, posar) {
  const escena = new T.Scene(), soporte = new T.Group(), objeto = kit.objeto("farol");
  escena.add(actor.raiz, soporte);
  soporte.position.set(.5, -.4, 1.3);
  soporte.rotation.set(.3, -.8, .2);
  soporte.add(objeto);
  let minimo = Infinity, puente = Infinity;
  for (let f=0; f<N; f++) {
    posar(f);
    kit.sujetar(brazo, objeto);
    escena.updateMatrixWorld(true);
    const asa = objeto.getObjectByName("Asa");
    assert(punto(asa).distanceTo(punto(brazo.m)) > .01);
    assert(Math.abs(solape(caja(asa), caja(brazo.base))) < 1e-7);
    const partes = objeto.children.map(caja);
    for (const parte of partes) {
      const y = parte.p.y - parte.v.reduce((r,v,j) => r + Math.abs(v.y)*parte.e[j], 0);
      minimo = Math.min(minimo, y);
    }
    puente = Math.min(puente, solape(caja(brazo.c.children[1]), caja(brazo.union)),
                      solape(caja(brazo.union), caja(brazo.base)));
    let id = 0;
    actor.raiz.traverse(o => {
      if (!o.isMesh) return;
      const a = caja(o);
      id++;
      for (const [j, b] of partes.entries()) {
        const h = solape(a, b);
        assert(h < 1e-7, `Penetración f=${f}, pieza=${id}, farol=${j}, metros=${h}`);
      }
    });
  }
  assert(minimo > 0 && puente > 0, `Suelo ${minimo}, unión ${puente}`);
  objeto.scale.y = 1.5;
  assert.throws(() => kit.sujetar(brazo, objeto), /canal/);
  objeto.scale.y = 1;
  brazo.dedos.rotation.x = -.2;
  assert.throws(() => kit.sujetar(brazo, objeto), /canal/);
  console.log("Farol", N, "cuadros, altura mínima", minimo, "unión mínima", puente);
}

function taller() {
  const simple = kit.persona();
  pruebaFarol(simple, simple.brazos[1], 91, f => {
    const u = Math.min(1, f/(.45*45));
    simple.pose(f/45, {mirar:.36*u, alzar:.58+.57*u, doblar:.26+.26*u});
  });
  const ficha = vg.fichaCorporalVG({id:"Bruno", edad:24, etapa:"adulto",
                                    altura:1.79, suela:.022, mano:"derecha"});
  const script = String.raw`
from pathlib import Path
import json,re,sys
bloques = Path(sys.argv[1]).read_text(encoding="utf-8").split(
    "### Implementación de brazos y agarres",1)[1].split("### Reparto paramétrico",1)[0]
d={}
for b in re.findall(r"^\x60{3}python\n(.*?)^\x60{3}$", bloques, re.M|re.S):
    exec(b,d)
ficha = json.load(sys.stdin)
prueba = d["prueba_brazos_vg"]()
pistas = d["hornear_brazos_vg"](ficha, 45, 576, d["gesto_farol_vg"])
print(json.dumps(dict(prueba=prueba, pistas=pistas)))
`;
  const datos = JSON.parse(execFileSync("python3", ["-B","-c",script,archivo],
      {input:JSON.stringify(ficha), maxBuffer:8*1024*1024}));
  const {prueba, pistas} = datos;
  const [medidas, n] = vg.pruebaRepartoVG(T, {ficha,pistas});
  assert.equal(medidas.length, 5);
  assert.equal(n, 576);
  console.log("Poses del solucionador", prueba, "tallas", medidas.length);
  const actor = vg.personajeTallerVG(T, kit, ficha);
  pruebaFarol(actor, actor.brazos[0], n, f => {
    actor.raiz.rotation.y = .7;
    actor.gesto(f/45, {inclinar:.06*Math.sin(f*.07),rotar:.76*Math.sin(f*.05)});
    const orientacionPalma = new T.Quaternion().setFromAxisAngle(ejes[0], -actor.torso.rotation.x);
    for (const [j,b] of actor.brazos.entries())
      vg.aplicarBrazoVG(T, b, pistas[f][j], j ? {} : {orientacionPalma});
  });
}

taller();

// Recorta cada triángulo de la mano contra los 24 semiespacios del mango.
// Así se detecta una cara que cruza la barra aunque sus vértices queden fuera.
function toca(malla, local, margen) {
  const pos = malla.geometry.attributes.position;
  const indices = malla.geometry.index.array;
  const puntos = Array.from({length: pos.count}, (_,i) =>
    new T.Vector3().fromBufferAttribute(pos, i).applyMatrix4(local));
  assert(puntos.every(p => -.067 <= p.y && p.y <= .126));
  const costado = Array.from({length: 24}, (_,i) => {
    const a = (2*i+1)*Math.PI/24, x = Math.cos(a), z = Math.sin(a);
    return p => (p.x*x+p.z*z)/Math.cos(Math.PI/24)-(.013-.001*(p.y+.067)/.193)-margen;
  });
  for (let j=0; j<indices.length; j+=3) {
    let pol = [0,1,2].map(i => puntos[indices[j+i]]);
    for (const distancia of costado) {
      const salida = [];
      for (let i=0; i<pol.length; i++) {
        const a = pol[i], b = pol[(i+1)%pol.length], d = distancia(a), e = distancia(b);
        if (d <= 0) salida.push(a);
        if ((d > 0) !== (e > 0)) salida.push(a.clone().lerp(b, d/(d-e)));
      }
      pol = salida;
      if (!pol.length) break;
    }
    if (pol.length) return true;
  }
  return false;
}

async function vera() {
  const {ajustarAgarreVera} = await import("../assets/animar.mjs");
  const loader = require.resolve("three/examples/jsm/loaders/GLTFLoader.js");
  const {GLTFLoader} = await import(pathToFileURL(loader).href);
  const bytes = fs.readFileSync(path.join(raiz, "assets", "modelos", "Vera.glb"));
  const sha = createHash("sha256").update(bytes).digest("hex");
  const {scene, animations} = await new GLTFLoader().parseAsync(
      bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength), "");
  const m = n => scene.getObjectByName(n);
  const partes = ["Palma_D", "Dedo_D_0", "Dedo_D_1", "Dedo_D_2", "Dedo_D_3", "Pulgar_D"].map(m);
  const local = o => m("Mango").matrixWorld.clone().invert().multiply(o.matrixWorld);
  scene.updateMatrixWorld(true);
  assert.throws(() => ajustarAgarreVera(scene, "otra huella"), /distinta/);
  for (const pieza of partes) assert(toca(pieza, local(pieza), -.0005), pieza.name);
  ajustarAgarreVera(scene, sha);
  const originales = partes.map(local);
  // El contacto es tangente dentro de una micra. Las raíces quedan dentro de la palma.
  for (const [j, pieza] of partes.entries()) {
    assert(toca(pieza, originales[j], 1e-6), "Hueco " + pieza.name);
    assert(!toca(pieza, originales[j], -1e-6), "Cruce " + pieza.name);
    if (j) {
      const a = pieza.geometry.attributes.position;
      const q = partes[0].matrixWorld.clone().invert().multiply(pieza.matrixWorld);
      let min = Infinity;
      for (let i=0; i<a.count; i++) {
        min = Math.min(min, new T.Vector3().fromBufferAttribute(a,i).applyMatrix4(q).length());
      }
      assert(min < .9, "Raíz separada " + pieza.name);
    }
  }
  ajustarAgarreVera(scene, sha); // Una segunda preparación no acumula escalas.
  const mixer = new T.AnimationMixer(scene);
  const clip = mixer.clipAction(animations[0]);
  clip.setLoop(T.LoopOnce, 1);
  clip.clampWhenFinished = true;
  clip.play();
  for (let f=0; f<216; f++) {
    mixer.setTime(f/45);
    scene.updateMatrixWorld(true);
    // Las seis mallas son rígidas. Su relación con el mango debe ser la ya medida.
    for (const [j, pieza] of partes.entries()) {
      const a = originales[j].elements, b = local(pieza).elements;
      assert(a.every((x,i) => Math.abs(x-b[i]) < 1e-7), pieza.name + " en " + f);
    }
    assert(Math.abs(punto(m("Centro_lente")).distanceTo(punto(m("Mango")))-.273) < 1e-6);
  }
  console.log("Vera, 6 superficies de agarre, 216 cuadros y distancia a la lente");
}

vera().catch(e => { console.error(e); process.exitCode = 1; });
