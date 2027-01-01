# Recursos de VIDGEMSKILL

Estos son los mismos 67 recursos que contiene el [Markdown original](../VIDGEMSKILL.md). Elige los que necesite el guion. Puedes abrir los modelos en un visor glTF, escuchar los efectos o usar el código del taller sin tener las aplicaciones instaladas.

[Versiones y paquetes](https://github.com/TecMarcX/VIDGEMSKILL/releases) · [Vista de lectura](LECTURA.txt) · [Índice de archivos](indice.json)

## Animación por código en la guía 1.1.2

Se conservaron los 65 recursos de la edición original con las mismas huellas tras extraerlos. Las vistas de este taller sirven para estudiar la construcción y revisar el modelado. La pista de video predeterminada se construye con piezas animadas. El [historial de 1.0.0](HISTORIAL-1.0.0.txt) conserva un comentario antiguo separado para evitar que se interprete como instrucciones actuales.

El [cuadro de obligaciones y timing](../VIDGEMSKILL.md#cuadro-de-obligaciones-y-timing) abre la guía. `montaje.py` aplica el cierre estricto al MP4 y `actuar.mjs` ubica el primer cuadro con tiempos enteros. Usa `abrir.py` de esta versión para extraer la guía 1.1.2 o las versiones anteriores compatibles.

## Dirección, actuación y mapas

| Recurso | Aplicación |
| --- | --- |
| [montaje.py](montaje.py) | Interpreta la ficha normalizada, calcula ventanas, contrasta las anclas de la mezcla y revisa continuidad de planos, permisos de soportes y estabilidad de texturas. |
| [vinetas.mjs](vinetas.mjs) | Dibuja el agente, el señalamiento, el teclado, la incidencia y la incógnita. Admite un frente vectorial propio tras la señal de revelación. |
| [actuar.mjs](actuar.mjs) | Calcula el primer cuadro desde ticks enteros y resuelve apertura, giro con perspectiva, piezas flexibles, transmisión y biela. |
| [cartografia.mjs](cartografia.mjs) | Crea el mapa desde los datos incluidos con `d3-geo` 3 y `topojson-client` 3. La cámara y los marcadores usan la misma proyección. |
| [mundo.json](geo/mundo.json) | TopoJSON con 258 entidades y una selección de 46 lagos de Natural Earth. |
| [lima.json](geo/lima.json) | Once provincias, tres capitales, el tramo costero de Huaral y una isla de referencia. [Fuentes y licencias](geo/FUENTES.md). |

![Cinco viñetas del ensayo sin marca](vistas/Vinetas.png)

El ejemplo de siete segundos usa 420 cuadros. El test compara la dirección del gesto, la distancia entre pulsaciones, la respuesta del campo y la primera aparición del color de error. Es un ensayo de dibujo independiente de la duración del monólogo del MD.

![Ensayo del globo, el planisferio y dos vistas de la costa](vistas/Cartografia.png)

Las dos capas geográficas nuevas están dentro del MD. Los módulos están también en los bloques de código de la vista de lectura. Se conservan las medidas de 5.000.000 de bytes por recurso individual descomprimido y de 16.000.000 en total para la extracción con Python. El límite de **10.000.000 de bytes** corresponde al documento completo en disco.

## Ejemplo de movimiento

Para probar la interacción de dos mordazas, prepara un Canvas de 1080 × 1920 con soporte para `roundRect`, importa [animar.mjs](animar.mjs) y recorre los cuadros 0 a 108 a 60 fps. La cámara queda fija. Tras el contacto en el cuadro 30, la goma cede y se ensancha verticalmente. En el 54 alcanza la presión máxima y en el 78 recupera su sección de reposo.

```js
import { pintarPrensa } from "./assets/animar.mjs";

function dibujar(ctx, cuadro) {
  ctx.save();
  try {
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.clearRect(0, 0, 1080, 1920);
    ctx.translate(540, 960);
    return pintarPrensa(ctx, cuadro, [0, 30, 54, 78, 108]);
  } finally {
    ctx.restore();
  }
}
```

En [montaje.py](montaje.py), `fuentes_rig_vg` revisa las dependencias declaradas desde la salida hasta cada fuente. Rechaza material de estudio conectado a la composición y apariciones originales sin permiso, región o intervalo válidos. Requiere un inventario fiel del proyecto y una inspección del MP4.

Para «60 s a más» puedes comprobar dos finales medidos con el siguiente ejemplo. La primera opción deja la acción abierta. La voz ya incluye las pausas internas. El final de la acción, el instante en que se entiende el resultado y la cola del efecto se miden desde el mismo origen.

```python
from assets.montaje import primer_cierre_vg

ruta = {"minimo_s": 60, "fps": 60}
opciones = [
    {"id": "corte", "falta": "La goma aún no recuperó la forma", "evidencia": "medición de ejemplo a los 60 s"},
    {"id": "salida", "voz": "62.65", "accion": "62.8", "resultado": 63,
     "pausa": 0, "efecto": "62.9", "evidencia": "medición de ejemplo de la recuperación"},
]
assert primer_cierre_vg(ruta, opciones)["total_frames"] == 3780
```

## Una mano que sostiene la lupa

![Vera en reposo, primer plano del agarre, vista posterior del cabello y pose de lectura](vistas/Vera.jpg)

[**Vera.glb**](modelos/Vera.glb) incluye un movimiento de 4,8 segundos. Sigue el brazo desde el hombro hasta la muñeca. El mango depende de la mano derecha y el centro de la lente depende del agarre. El cabello posterior sigue el cráneo. En el giro, revisa el perfil del cuello, la distancia entre las puntas y la espalda y la continuidad de ambos brazos.

Para usar el agarre calibrado en Three.js, importa `ajustarAgarreVera` de [animar.mjs](animar.mjs). Calcula el SHA-256 del archivo que se cargó y pásalo en hexadecimal junto con la raíz de la escena importada. Aplica el ajuste antes de reproducir el clip. El archivo original y la imagen de estudio se conservan. La corrección solo cambia la palma y los cinco dedos en la copia de trabajo. Si usas un modelo diferente, mide sus propias superficies.

Para una palabra hablada, compón el recorte del texto real en la abertura de la lupa. Usa el punto `Centro_lente`, mide el renglón y comprueba que se vean las letras de los dos extremos. El aro por sí solo no amplía la imagen. Si el texto no cabe, abre el encuadre o usa un detalle del mismo plano.

## Un cambio de luz y una página

![Lámpara Iris y Cuaderno en dos momentos del movimiento](vistas/Escritorio.jpg)

La lámpara [Iris](modelos/Iris.glb) gira sobre la base y flexiona el codo. Vincula una luz de área al nodo `Emisor` y ajusta el haz a la superficie de trabajo. En el [Cuaderno](modelos/Cuaderno.glb), las dos caras de la página tienen referencias distintas. Fija la ilustración a la cara que corresponde y sincroniza el roce con el cruce del lomo.

Las vistas de esta página son fotogramas de los modelos importados en Blender. La iluminación de estudio, el suelo y el encuadre se añadieron para la demostración. El paquete incluye también los modelos originales [Bruno](Bruno.glb), [Chispa](Chispa.glb) y [Farol](Farol.glb), y los ejemplos de Sculta [chancho](chancho.sculta) y [farol](farol.sculta).

## Superficies y sonido

- **12 materiales, 36 PNG.** El [atlas](pbr/atlas.json) indica el lado físico de cada textura, su relieve, rugosidad y uso. Para cada material, carga `-base.png` en sRGB y `-normal.png` y `-orm.png` como datos lineales. En ORM, rojo controla oclusión, verde rugosidad y azul metalicidad. Las normales están en espacio tangente. Comprueba la convención del canal verde en tu motor.
- **14 efectos de acción.** Los WAV son mono, PCM de 16 bits a 48 kHz. [Las marcas](foley/marcas.json) identifican la muestra que debe coincidir con el gesto, por ejemplo al apoyar una taza o pasar una página. Alinea esa marca con el contacto y revisa el ataque y la cola al mezclar con la voz.
- **Un ejemplo de sincronización.** Si la página cruza el lomo en el cuadro 30 a 30 fps, el cruce corresponde a la muestra 48.000. La marca de `papel.wav` está en la 9.408, así que inicia el archivo en la 38.592 si el movimiento ya empezó. Si empieza después, recorta la entrada hasta el primer movimiento visible. Comprueba que el roce siga sonando natural.

## Extraer y verificar

En la carpeta que contiene el MD, con Python 3.9 o posterior y un destino nuevo, ejecuta uno de estos comandos.

```sh
python3 assets/abrir.py VIDGEMSKILL.md extraccion
python3 assets/abrir.py VIDGEMSKILL.md para-chat --solo-texto
```

El [lector](abrir.py) verifica el cierre, los tamaños y las huellas antes de escribir. El primer comando genera `LECTURA.txt`, `indice.json` y `assets/`. El segundo genera solo la lectura y el índice. Conserva los saltos de línea LF del archivo original. No guardes el HTML del visor de GitHub como Markdown.

En el ZIP, `LECTURA.txt`, `indice.json` y `SHA256SUMS.txt` están en la raíz junto al MD. Los accesos a esos documentos en esta página corresponden a la [carpeta pública](https://github.com/TecMarcX/VIDGEMSKILL/tree/main/assets).

## Herramientas para adaptar el proyecto

| Herramienta | Qué resuelve |
| --- | --- |
| [montaje.py](montaje.py) | Elige el primer cierre completo con `primer_cierre_vg`, calcula ventanas de acción con fracciones exactas, contrasta tiempos observados, sitúa el sonido y detecta revisiones obsoletas del MP4. Requiere mediciones del archivo real. |
| [animar.mjs](animar.mjs) | Evalúa por fotograma la trayectoria, el pie en vuelo, el agarre, el cabello y la lupa sobre un lienzo. |
| [malla.py](fuentes/malla.py), [vera.py](fuentes/vera.py) y [objetos.py](fuentes/objetos.py) | Construyen los tres modelos articulados y sus animaciones. |
| [materiales.py](fuentes/materiales.py) y [foley.py](fuentes/foley.py) | Regeneran las superficies y los sonidos con parámetros reproducibles. |

Para experimentar en una carpeta independiente, instala NumPy, SciPy y Pillow en un entorno virtual. Usa una carpeta nueva para no sustituir versiones que hayas editado.

```sh
mkdir taller
python3 assets/fuentes/vera.py taller/Vera.glb
python3 assets/fuentes/objetos.py taller
python3 assets/fuentes/materiales.py taller/pbr
python3 assets/fuentes/foley.py taller/foley
```

**Crédito sugerido** · «Modelos, materiales y efectos basados en VIDGEMSKILL de TecMarcX, [CC BY 4.0](../LICENSE)». Indica los cambios si has adaptado los recursos.
