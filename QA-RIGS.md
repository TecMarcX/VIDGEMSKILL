# Pruebas de VIDGEMSKILL 1.1.2

## Timing de la voz y el primer gesto

El [cuadro de obligaciones](VIDGEMSKILL.md#cuadro-de-obligaciones-y-timing) exige el primer cuadro disponible desde el sonido, compatible con el maestro. En el control anterior `verifica_timing_final_pts` aceptaba una espera de un cuadro si seguía dentro de dos intervalos. El cierre de montaje ya era más estricto en ese caso. Ahora ambos rechazan la espera. También bloquean una mezcla adelantada que haya cruzado un cuadro antes del maestro.

Se volvieron a decodificar dos MP4 locales de calibración. Se cotejaron los 396 PTS, los fotogramas YUV420p y las pistas PCM con las huellas de los ensayos originales. Se midieron las ventanas de voz en el maestro y la mezcla a 48 kHz. Para la prensa se observaron las mordazas y la banda de goma. Para la lupa se siguió el aro y se inspeccionó la entrada del centro de la pupila. La tabla usa índices desde cero. Un retraso de un cuadro equivale aquí a perder una presentación completa después de la primera disponible.

| Clip | Hito | Cuadro exigido | Cuadro observado | Resultado de timing |
| --- | --- | ---: | ---: | --- |
| Prensa · 60 fps | Cierra | 8 | 8 | Coincide |
| Prensa · 60 fps | Aprieta | 57 | 57 | Coincide |
| Prensa · 60 fps | Suelta | 117 | 118 | Un cuadro tarde |
| Vera · 45 fps | Sube | 23 | 23 | Coincide |
| Vera · 45 fps | Mira | 66 | 67 | Un cuadro tarde |
| Vera · 45 fps | Baja | 130 | 131 | Un cuadro tarde |

Los clips se conservaron sin cambios. Estas seis observaciones verifican la regla y se reproducen como datos en `tests/test_timing_112.py`. El resto de las comprobaciones incluye señales mudas, audio editado, PTS cuantizados, números de muestra, lectura visible, apoyo tipográfico y el primer y último cuadro. El ensayo de JavaScript comprueba el giro y el inicio de la devolución al soltar. La ejecución en Gemini y la revisión de una producción nueva quedan fuera de esta comprobación.

## Distribución de la guía 1.1.2

El original ocupa 7.497.417 bytes y la vista de lectura 1.525.597 bytes. Hay 204 tablas, 147 bloques de código y 890 enlaces internos. Se conservan los 67 registros de recursos sin cambiar sus bytes. Los instaladores conservan la guía de fábrica 1.1.0. Se comprueban por separado su huella y la correspondencia entre la guía 1.1.2, su lectura, índice y paquete.

## Historial de VIDGEMSKILL y VIDGEM PRO 1.1.0


Se ejecutaron **111 pruebas de Python**, los ensayos de dibujo en Node y las pruebas de interfaz en Chromium. La lectura de Helium y Neon es una simulación mediante casos de entrada. No se enviaron guiones a Gemini. Los tiempos de locución de los ejemplos se sustituyen por los del audio de cada producción.

## Qué se examinó

| Prueba | Método y alcance |
| --- | --- |
| Viñetas | El ejemplo de SkyDive recorre 22 momentos posibles de un monólogo. La comprobación de montaje vincula palabra, dibujo, cambio visible y rastro de movimiento. Hay pruebas negativas con una omisión de un cuadro, una acción tapada, una toma sin progreso, un efecto sin sujeto, un cambio de identidad, una repetición y un rastro de otro dibujo. |
| Actuación y revelación | Se dibujaron los 420 cuadros de un ensayo mudo independiente a 60 fps. Se comprobó cuándo señala el agente, el recorrido del dedo, las seis pulsaciones, la orden, el primer cuadro de error y el instante de activar el frente de marca. El ensayo no presupone qué empresa identifica la palabra SkyDive. |
| Exportación | El ensayo a 720 × 1280 dura 7 s. En el MP4 decodificado no se detectaron negros ni congelaciones de medio segundo al umbral de −55 dB. Se reprodujeron por separado daños de sincronía y cobertura en los casos de exportación, y se exigió una nueva revisión después de reparar. La detección de negro por sí sola no determina si se entiende una acción. |
| Reloj | Se contrastan la señal del audio definitivo y la primera lectura visual respecto a los tiempos de presentación del archivo. Se ensayan el inicio, los anclajes simultáneos, la deriva, la dependencia de un contacto, los límites y el último cuadro. Una ventana de diagnóstico no autoriza un adelanto. |
| Materiales y articulaciones | Se calcularon 405 poses y 1.620 anclas a 30, 45 y 60 fps. El control local detecta una textura desplazada incluso si la cámara sigue al sujeto. También se comprobaron 540 cuadros de apoyo, agarres y cadena posterior, 2.172 poses en cinco tallas y seis superficies de agarre con lupa. |
| Mapas | Se comprobaron la geometría, la orientación de los anillos, el hemisferio visible y los marcadores en 183 encuadres. Las [fuentes y sus escalas](assets/geo/FUENTES.md) delimitan el uso del litoral y de las capitales. Se distingue la provincia costera de Huaral de su capital interior. |
| Imágenes | Se ensayaron una referencia privada, una orden para mostrar un original, una secuencia de cine, la revocación de una autorización y restricciones de acceso. Una fotografía de consulta y una orden de generación tienen permisos independientes. |
| Interfaz de copia | Se rechazaron 19 entradas inválidas. Se probaron 60 etiquetas en Chromium con 49 copias y 11 salidas manuales, siete tamaños de pantalla y cero errores registrados. |

![Prueba del gesto, el teclado, el error y la incógnita](assets/vistas/Vinetas.png)

## Distribución y compatibilidad

- **Guía.** 7.487.207 bytes, 203 tablas, 147 bloques y 883 enlaces internos. Los 65 recursos históricos se conservan byte por byte. Las dos nuevas capas cartográficas llevan el total a 67. Se comparan el cierre de la guía, su índice, su vista de lectura y las sumas del ZIP.
- **Android.** [Instalación y actualización en Android 11 y 15](https://github.com/TecMarcX/VIDGEMSKILL/actions/runs/52790853430). Se probaron el APK firmado en emuladores x86_64, el arranque limpio y la actualización desde la beta 1.0.0. El lector del propio APK comprueba la guía, la lectura, un sello dañado, los dos tamaños válidos junto al límite y el primer tamaño inválido.
- **Windows.** Se arrancó el EXE x64 bajo Wine con perfiles de prueba. El archivo completo y la lectura de Descargas coincidieron byte por byte con los publicados. Con guías de prueba locales se admitieron 9.999.999 y 10.000.000 de bytes. Con 10.000.001 se descartó la guía mayor y se recuperó la incluida. Se verificó la firma del manifiesto de actualización.
- **Alcance.** El límite del MD es de 10 MB decimales. La prueba de tamaños comprueba los lectores y el almacenamiento local. Las políticas de carga de cada chat y la conectividad del dispositivo pueden variar. Falta la comprobación en hardware físico y en Windows nativo.

## Repetir las pruebas nuevas

En un checkout de esta versión usa el entorno de la sección «Repetir las pruebas» más abajo. Añade las dependencias del dibujo en una carpeta temporal para mantener limpio el repositorio.

```sh
deps=$(mktemp -d)
npm install --no-save --prefix "$deps" @napi-rs/canvas@0.1.80 d3-geo@3.1.1 topojson-client@3.1.0
export NODE_PATH="$deps/node_modules${NODE_PATH:+:$NODE_PATH}"
node tests/actuar.mjs
node tests/cartografia.mjs
node tests/vinetas_canvas.mjs "$deps/Vinetas.png"
python3 -B -m unittest discover -s tests -v
sha256sum -c --quiet assets/SHA256SUMS.txt
```

Para recrear el ensayo mudo y comprobar su cadencia se puede usar esta segunda secuencia en Bash.

```sh
set -o pipefail
node tests/vinetas_canvas.mjs "$deps/Vinetas.png" video |
  ffmpeg -nostdin -y -v error -f rawvideo -video_size 720x1280 -framerate 60 \
    -pixel_format rgba -i - -an -pix_fmt yuv420p -c:v libx264 -threads 4 \
    -preset fast -crf 14 -movflags +faststart -fps_mode cfr "$deps/Vinetas.mp4"
ffprobe -v error -show_entries stream=width,height,r_frame_rate,duration,nb_frames "$deps/Vinetas.mp4"
ffmpeg -hide_banner -i "$deps/Vinetas.mp4" \
  -vf 'blackdetect=d=0.01:pix_th=0.05,freezedetect=n=-55dB:d=0.5' -an -f null -
```

La comprobación del montaje sigue necesitando observaciones del archivo final. Un guion validado y un ensayo de componentes no garantizan por sí solos que el resultado de otro modelo cumpla cada indicación.

## Historial de pruebas de VIDGEMSKILL 1.0.2

**Helium y Neon designan dos lecturas simuladas.** Se ensayó la interpretación sobre fichas ya normalizadas. La revisión audiovisual se hizo en local sobre dos MP4 de diagnóstico. Los encargos largos se probaron con datos de tiempo. No se publicaron películas ni se usaron servicios de esos modelos.

## Qué se corrigió

Se partió de [la revisión 1.0.1](https://github.com/TecMarcX/VIDGEMSKILL/commit/4777b645d51b3d110e6b3982397b30781b78d779). La lectura de sus 9.957 líneas operativas se dividió en 41 tramos y se cotejó con la extracción completa. Pasaron las 76 pruebas anteriores. Trece casos adversariales adicionales se aceptaban indebidamente. La revisión los rechaza.

**Resultado de 1.0.2.** Pasaron las 88 pruebas de Python sin omisiones y los ensayos de Node y Chromium. Se compararon 540 cuadros de apoyos y 246 de la prensa en Canvas. Se verificaron la lectura, los 80 archivos del ZIP, las sumas y las firmas de las aplicaciones.

| Causa en la guía anterior | Corrección y comprobación |
| --- | --- |
| La cascada admitía 2D puro a 60 fps. Un plano encargado en 3D podía reaparecer como 2D. | La ficha, el montaje, los planos y la exportación comparten técnica y reloj. Se probaron 30 fps en 2D, 60 en 2.5D y 45 en MID y 3D. Una corrección de audio conserva la pista de imagen y sus tiempos. |
| Un avance podía registrarse en un instante inmóvil o durante una quietud autorizada. | MOV y DVA contrastan la pieza, la fase y su serie local con el plan. Se congelaron tramos al inicio, en medio y al final. Sin plan de la actividad o sin evidencia queda pendiente. |
| El control de frase aceptaba un cuadro anterior a su ancla, uno en el límite exclusivo y una aparición anterior al audio oído. La ventana común podía estar vacía. | Se comprueban las dos anclas sin redondear antes de medir densidad. La primera lectura no se adelanta y admite hasta dos cuadros desde cada ancla. |
| Cuatro fórmulas de negación, cita o estudio podían pasar por encargos de composición. Un catálogo con una huella nula se aceptaba como referencia. | Se contrastan la cláusula afirmativa, la procedencia, el área, el intervalo y la variante. La decisión semántica sigue exigiendo leer el mensaje completo. |
| El farol se centraba en la muñeca. En Vera, la palma y los dedos atravesaban el mango. | Se ancla al hueco de la mano, se verifica la vertical y se contrastan superficies. El ajuste de Vera se aplica a una copia de trabajo identificada por SHA-256. |
| Algunos apartados hablaban de dos pases y bastaban tres cuadros cualesquiera para documentar el cierre. | A y B se conservan dentro de A–E. Se comprueban N−3, N−2 y N−1 en V15, T12, T13 y A11, además de 0 y 1 en V15 y T13. Los índices se limitan al archivo. La pista de audio se contrasta en los cinco pases. |

## Simulaciones de duración y movimiento

> Un vídeo sobre qué carajo es GitHub<br>
> 90 s a más<br>
> Chill, lisuriento y cuestionador<br>
> Marca TecMarcX

La lectura Helium resolvió la ficha y el primer cierre entre opciones medidas de prueba. Neon reconstruyó las ocurrencias y recorrió los PTS sintéticos. Se repitió con «60 s a más» y «¿Cómo voló Ingenuity en Marte?». Ambos nombres describen pruebas de código, sin inferencia de lenguaje natural.

| Entrada | Resultado comprobado |
| --- | --- |
| GitHub, 60 s a más | 2.5D, 60 fps, tono y marca del pedido. Se eligieron 60 o 63 s según la última consecuencia. |
| GitHub, 90 s a más | Se eligieron 90 o 91 cuando bastaban. Se aceptaron por separado 100, 110 y 112 cuando quedaba trabajo pendiente. Se descartaron un final por debajo del mínimo y un ejemplo que sobraba al final. |
| Ingenuity, 60 y 90 s a más, solo la nave en 3D, sin Sculta | MID a 45 fps. Casos de 60 y 91 s con despegue, sustentación y apoyo final. |
| 90 s exactos, 80 a 90 s y hasta 10 s | Se probaron límites, fracciones, pausas, acción, voz, efecto y cola. El remate de voz de 0,35 s se cuenta una vez. El redondeo de cuadros no justifica acortar el relato ni superar un tope. |

Una prueba distinta recorre todas las ventanas MOV y DVA en relojes sintéticos de 60, 90 y 91 s. Las señales de laboratorio no fijan una duración de plano, una cuota de acciones ni un patrón de montaje. El control comprueba datos y cobertura. La calidad narrativa de una película larga queda fuera del ensayo.

## MP4 decodificados de principio a fin

Ambos diagnósticos se hicieron a 1080 × 1920, con cámara fija, voz española local y audio AAC a 48 kHz. A contrastó verbo y efecto con audio. B registró los cuadros en orden para leer el movimiento sin texto. C comparó la imagen previa a la compresión y el MP4. D volvió a medir anclas, muestras y PTS. E siguió las piezas y las uniones. Los cinco recorridos de cada archivo decodificaron la misma imagen y pista PCM. Se cotejaron también las huellas a velocidad normal y a un cuarto de velocidad mediante PTS sin interpolación. La escucha y el examen de secuencias complementaron las mediciones.

| Diagnóstico | Primeros cambios legibles, contando desde 0 | Retraso desde la voz oída, en cuadros | Resultado medido |
| --- | --- | --- | --- |
| Prensa, 3 s a 60 fps | Cierra 8, aprieta 57, suelta 118 | +0,40 / +0,23 / +1,28 | 180 cuadros. Ambos contactos visibles de 57 a 149 inclusive. Separación máxima estimada de 0,90 px entre bordes. El clic ataca en la muestra 45.600 y se acentúa 2 ms después. |
| Vera con lupa, 4,8 s a 45 fps | Sube 23, mira 67, baja 131 | +0,68 / +1,26 / +1,45 | 216 cuadros. El centro del aro dorado se midió en su plano delantero con un error máximo de 0,70 px. Se siguieron ambas cadenas brazo–antebrazo–palma, cuello, cráneo, cabello y agarre hasta el 215. |

- **Lupa.** La curva geométrica hacía prever el cuadro 65. El bisel y el aumento de 1,21× dejaron reconocer el centro de la pupila en el 67. La primera colocación de la voz superaba dos cuadros. Se corrigió el audio del ensayo, se conservó la pista H.264 byte por byte y se repitieron A–E.
- **Prensa.** En el cuadro 94 la altura entera parecía estática. La cobertura de color en una banda de 138 píxeles confirmó la compresión. Se midieron por separado la luminancia de las mordazas y la crominancia de la goma. Se respetó el límite de un píxel.
- **Nitidez y audio.** Sobre 9.233 y 9.179 pares de perfiles, el mayor aumento de la mediana de ancho de borde por cuadro fue de 0,361 y 0,118 px, respectivamente. Se midieron −14,01 y −14,26 LUFS, con picos de −1,72 y −2,26 dBTP. Se conservaron las tres palabras de cada toma. Se verificaron 144.000 y 230.400 muestras presentadas. Las 384 muestras de relleno AAC de la prensa quedan fuera del metraje.
- **Memoria.** El máximo registrado en el grupo de procesos fue de 3.122.860.032 bytes sobre 17.179.869.184. Quedó libre más del 81 %. Es una medición de ese ámbito en este ensayo. Los límites de otra sesión o de una GPU independiente se deben medir allí.
- **Alcance.** Estos ensayos comprueban señales concretas. Quedan pendientes para cada producción su escucha y revisión artística completas, la marca, la portada, los derechos de cada referencia, los límites del dispositivo y los cinco pases sobre los bytes que se entreguen.

<details>
<summary>Huellas de los diagnósticos locales</summary>

| Evidencia | SHA-256 |
| --- | --- |
| Prensa, MP4 | `5903f33bb538017709ac39a3013ccee157c87ff10efc2b67baecb25a01ab26d9` |
| Prensa, PCM s16le decodificado | `5e6efb17969937d164e9366a05f5273f672c2b429a6bf2d834f5eeb2d5aaab06` |
| Prensa, cuadro 179 en YUV420p | `74e4b7447a08359383be1d40fb31098bcb802df48d5785c2628afc6c4550a6fb` |
| Vera, MP4 | `221fc3a2c80dc266c290e3598c7a09d0bfa8a5ba5d4cdf29c4832dde9d4eb602` |
| Vera, PCM s16le decodificado | `6bf9184fad7d09fadfb81d0a854d66ddd25d2fd66dcda5f3413977fe68d73a33` |
| Vera, cuadro 215 en YUV420p | `11821be82e374e562f8cc1a324d256f0f44afe0125da4acfdd14949e45f39e49` |

Las huellas identifican las mediciones de esta sesión. Los MP4 de diagnóstico quedan fuera del paquete. Las pruebas del repositorio producen sus propios archivos temporales de calibración.

</details>


## Otras comprobaciones

- **Agarres.** Three.js r169 recorrió las 2.172 poses del solucionador, cinco tallas, 91 cuadros del personaje sencillo y 576 del personaje articulado. Se contrastaron las cajas orientadas de cada pieza con el farol, incluso con el padre girado y desplazado. El farol no atravesó el cuerpo ni el suelo. La revisión anterior había producido 18 pares con penetración en el recorrido articulado. En la copia calibrada de Vera se contrastaron las seis superficies contra las 24 caras laterales del mango. Se verificó la relación rígida en los 216 cuadros.
- **Pruebas de fallo.** Se generaron patrones cortos con separación de juntas, un destello tres cuadros tarde y un clic fuera de lugar a 30, 45 y 60 fps. Se repararon y se midieron completos de nuevo. También se omitieron extremos, se cambió la pista y se adulteró el mismo cuadro en cinco registros para comprobar el bloqueo.
- **HTML.** La plantilla conservó las cinco casillas. En Chromium se probaron 49 copias automáticas y 11 manuales en siete comprobaciones de distribución. La política del navegador de pruebas bloqueó `file://`. Se usó el servidor HTTP de bucle local del propio ensayo, con permisos denegados, sin API de portapapeles, con espera agotada y en un marco restringido. La vista previa de cada chat depende de su anfitrión.
- **Referencias.** Se contrastaron la creación de una [rama en Git](https://git-scm.com/book/en/v2/Git-Branching-Branches-in-a-Nutshell), el [flujo de GitHub](https://docs.github.com/en/get-started/start-your-journey/hello-world) y la [revisión de propuestas](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/reviewing-changes-in-pull-requests/about-pull-request-reviews). Para ChatGPT se contrastaron la [identidad de OpenAI](https://openai.com/brand/) y la [aplicación Android](https://play.google.com/store/apps/details?id=com.openai.chatgpt). Para el primer vuelo de Ingenuity se distinguieron unos 30 s de vuelo estacionario y 39,1 s en el aire según la [NASA](https://www.nasa.gov/news-release/nasas-ingenuity-mars-helicopter-succeeds-in-historic-first-flight/) y la [cobertura del vuelo](https://www.bbc.com/news/science-environment-56799755). No se incorporaron imágenes web a los recursos.
- **Integridad.** La guía de origen y la corregida ocupan 5.000.000 bytes cada una. Se conservaron el historial, las 169 tablas, los 13 pilares, los 38 controles, los 53 ejemplos de entrada, 141 bloques de código y 850 enlaces internos. En la matriz base se ajustaron únicamente los controles 1, 2, 24, 36 y 37. La vista de lectura pasa de 1.297.415 a 1.314.106 bytes. Se redistribuyeron los saltos de línea de Base64. Los 65 flujos comprimidos y sus archivos extraídos coinciden con los originales. El lector acepta también la guía de fábrica. Las aplicaciones y sus manifiestos se conservaron sin cambios.

## Repetir las pruebas

En la raíz de [la rama principal](https://github.com/TecMarcX/VIDGEMSKILL/tree/main), usa Python 3 con NumPy, Node.js con `three@0.169.0` y `playwright-core`, Chromium, FFmpeg, ffprobe, OpenSSL y las herramientas de verificación de APK y EXE. Ajusta `CHROME_BIN` si hace falta. El ZIP de activos contiene la guía y el taller. Las pruebas están en el repositorio.

```sh
python3 -B -m unittest discover -s tests -v
node tests/animar.mjs
node tests/test_lupa_voz.mjs
node tests/agarres.cjs
CHROME_BIN=/usr/bin/chromium node tests/rigs_canvas.cjs
carpeta=$(mktemp -d)
python3 -B tests/fast_copy_fixture.py "$carpeta"
VG_HTTP_FIXTURES=1 CHROME_BIN=/usr/bin/chromium node tests/fast_copy_browser.cjs "$carpeta"
python3 -B assets/abrir.py VIDGEMSKILL.md "$carpeta/extraido"
cmp assets/LECTURA.txt "$carpeta/extraido/LECTURA.txt"
cmp assets/indice.json "$carpeta/extraido/indice.json"
sha256sum --check --quiet assets/SHA256SUMS.txt
```

La [guía de continuación](CONTINUAR.md) explica cómo conservar la versión publicada y repetir el diagnóstico. Las sumas de los archivos actuales están en el repositorio. Dentro del ZIP, `SHA256SUMS.txt` verifica el contenido de ese paquete.

---

## Historial de las pruebas de VIDGEMSKILL 1.0.1

Los siguientes resultados pertenecen a la edición anterior.


Se simularon **dos lecturas independientes** con pedidos inventados. Dos agentes interpretaron las frases y ejecutaron los validadores locales sobre campos normalizados. Los resultados describen estas pruebas. No se usaron las API de Gemini ni se certificó un video producido por esos modelos.

| Lectura simulada | Primera ronda | Tras corregir y añadir tres pedidos | Qué entendió el agente |
| --- | --- | --- | --- |
| Helium | 14 de 18 claros | 21 de 21 | «Identifico quién realiza la acción y qué consecuencia la demuestra. Si mi captura es de estudio, construyo el mecanismo y dejo la captura fuera». |
| Neon | 17 de 18 rutas correctas | 21 de 21 | «Para una prensa, animo las mordazas y la deformación al contacto. Cuando solo me piden corregir el audio de un original, conservo la imagen y su firma». |

Las respuestas son ejemplos de interpretación. Se resolvieron conflictos sobre el encuadre de una captura autorizada con 3D, la exclusión de Sculta, las correcciones de sonido y el requisito de completar cinco pases de revisión. Se volvió a probar la petición de GitHub sin fijar 110 s.

| Entrada | Decisión comprobada |
| --- | --- |
| «60 s a más» | Empezar con 60. Admitir 63 si ahí acaba la explicación. Rechazar un cuadro por debajo del mínimo. |
| «90 s a más» | Cerrar cerca de 90. Permitir más tiempo si se necesita. Ningún alargamiento obligatorio. |
| «90 s exactos», «hasta 10 s», «entre 80 y 90 s» | Validar los límites de cada pedido, incluido el remate. |
| «Sin internet, combina mi foto con animación» | Separar la condición de conexión de la cláusula positiva. Animar sobre la foto autorizada. |
| «Solo la pinza en 3D, sin Sculta» | Usar MID a 45 fps, con el resto por capas. Saltar Sculta. |
| «El personaje dice “combina la foto”» | Conservar el diálogo. La frase del personaje no concede permiso. |
| «Usa el logo de ChatGPT» sin referencia verificable | Mostrar la operación del producto y documentar la omisión del emblema. |

El código recibe campos ya interpretados. Distinguir la intención de una cita sigue requiriendo una lectura del mensaje completo. Se comprobaron cuatro idiomas, cuatro técnicas y cuatro duraciones en las rutas de mínimos y de tiempos exactos.

### Pruebas locales de 1.0.1

- Los controles de procedencia cubren permisos y dependencias indirectas. Se cruzaron 128 combinaciones de acceso y mezcla.
- Se comparó el control de ritmo con todas las ventanas de 600 secuencias sintéticas. Se verificó que un hito situado en 1,205 s a 60 fps empieza en el cuadro 73.
- Chromium midió 246 cuadros de la prensa a 30, 45 y 60 fps. Se comprobaron las dos mordazas, el hueco y la deformación con la cámara fija. La validación por cálculo se complementa con la revisión visual del montaje final.
- Se preservaron las 65 huellas originales de los recursos extraídos. El comentario histórico se conserva en `assets/HISTORIAL-1.0.0.txt`.

Desde la raíz, con Python, Node, FFmpeg y las herramientas de verificación de firmas disponibles, ejecuta las pruebas. El ensayo de Canvas requiere `playwright-core` y Chromium. Ajusta `CHROME_BIN` a tu instalación.

```sh
python3 -B -m unittest discover -s tests -v
node tests/animar.mjs
node tests/test_lupa_voz.mjs
CHROME_BIN=/usr/bin/chromium node tests/rigs_canvas.cjs
sha256sum --check --quiet assets/SHA256SUMS.txt
```

Para continuar en el entorno de destino, consulta [CONTINUAR.md](CONTINUAR.md).
