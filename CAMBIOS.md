# Cambios de VIDGEMSKILL y VIDGEM PRO

[Guía actual](VIDGEMSKILL.md) · [Empezar con la guía](README.md) · [Pruebas](QA-RIGS.md)

## VIDGEMSKILL 1.1.3 · Archivo único

- `VIDGEMSKILL.md` reúne lectura, controles y 67 recursos. El paquete de esta versión distribuye ese Markdown como entrada única.
- El cuadro inicial enlaza el ancla audible, la primera presentación válida, la evidencia por hito y el pase D.
- Android Unificado y Windows actualizan el mismo nombre de archivo desde GitHub.

## VIDGEMSKILL 1.1.2 · Timing de voz y acción

- El cuadro inicial separa sujeto, verbo, contacto y resultado. Cada cambio debe entenderse en el primer cuadro disponible desde la señal. Una curva aún inmóvil o tapada pierde ese cuadro.
- Se unificaron los ejemplos, los controles de montaje y el pase D. La revisión se hace por aparición y con los tiempos reales del MP4. El margen de dos cuadros sirve para diagnosticar. Un cuadro tarde ya falla.
- Se corrigieron la salida del reposo y la liberación de una pieza. El cruce MOV y DVA distingue un cambio presente de otro que solo aparece en el cuadro siguiente. La entrada excepcional de apoyo requiere justificación y observación.
- Se conservan los 67 recursos, las técnicas, las cadencias y los instaladores de la versión anterior. El [informe de pruebas](QA-RIGS.md) detalla lo medido en dos clips de calibración.

## Android 1.1.1 · Guardado de la guía

- **Actualizar MD** comprueba los dos destinos antes de escribir. Guarda `VIDGEMSKILL.md` y `LECTURA.txt` en la misma carpeta, `Descargas/VIDGEMSKILL`. Si una copia editada o de otra app ocupa uno de los nombres, conserva los originales y muestra el par numerado. Al repetir la operación reutiliza el par verificado.
- La app comprueba los bytes guardados. Ante un error de escritura intenta recuperar la pareja anterior y permite reintentar. Si falta conexión, identifica la copia local. La guía incluida sirve también para actualizar una copia interna anterior a 1.1.0.
- El APK tiene código 39 y conserva el paquete, el certificado y los permisos de la versión 1.1.0. Se instala sobre ella. Se mantienen la guía, sus 67 recursos, el ZIP y Windows 1.1.0 sin cambios.

## Versión 1.1.0

- El timing dirige el montaje. El cierre revisa la primera lectura compartida con el audio final, los contactos simultáneos, el orden de los efectos y el último cuadro.
- Se incorporan 40 viñetas, 32 moods con ocho mezclas, un monólogo de 22 hitos y una prueba de dibujo por código. El control de continuidad cruza las palabras con los cambios visibles en cada gráfico y detecta huecos, repeticiones y anticipaciones.
- La dirección para TikTok incluye cuatro niveles, 96 acciones adicionales para 64 familias de rig, 18 situaciones de encuadre y ambiente, 24 controles de humanización y una revisión por superficie y por cuadro.
- La investigación visual usa fuentes auténticas y pide permiso si la herramienta lo requiere y permite concederlo. La visibilidad de originales y la generación con Nano Banana se resuelven por separado. La creación predeterminada sigue siendo una animación articulada por código.
- Se sumaron dos capas geográficas y módulos de actuación y proyección. Los 65 recursos anteriores se conservan sin cambios. [Fuentes de los mapas](assets/geo/FUENTES.md).
- Android 1.1.0, código 38, y Windows x64 1.1.0 incluyen el MD de 7.487.207 bytes. Ambos lectores admiten hasta 10.000.000 de bytes. Se mantiene el mismo certificado de TecMarcX y la licencia de las aplicaciones.

## Historial de la beta 1.0.0

[Consultar el lanzamiento anterior](https://github.com/TecMarcX/VIDGEMSKILL/releases/tag/v1.0.0). Las cifras, nombres y resultados que siguen corresponden a las versiones anteriores.

## Revisión de la guía 1.0.2

Se corrigieron contradicciones sobre el primer cierre, las tres cadencias nativas y la revisión de los extremos del MP4. El control de movimiento compara el plano previsto con las piezas observadas. Los ejemplos de agarre comprueban el espacio para el asa y la forma del mango. El estudio de referencias queda separado del permiso para mostrar originales.

Se conservaron los 65 recursos y los instaladores de la beta. Las [pruebas de regresión](QA-RIGS.md) distinguen las dos lecturas simuladas, los MP4 de diagnóstico y los límites del ensayo.

## Revisión de la guía 1.0.1

Se actualizaron el Markdown y el ZIP de la beta. Los instaladores conservan su versión original. La guía incluye 64 familias de rigs, prueba de acción sin cámara, controles de procedencia y 10 obligaciones adicionales. En «N s a más» el primer objetivo es N, con flexibilidad según el tema. Se corrigieron la detección de adelantos, las ventanas de ritmo, el tratamiento de citas y las correcciones exclusivas de audio.

[Resultados de las simulaciones y pruebas](QA-RIGS.md) · [Indicaciones para continuar](CONTINUAR.md)

## Registro original de la beta 1.0.0

Los resultados a continuación corresponden a la publicación inicial.

## De la narración al montaje

El documento principal ocupa **5.000.000 bytes**. Se mantuvieron los 73 bloques de código y datos delimitados de la guía de partida. Se amplió el taller con ejemplos ejecutables y recursos originales. Los archivos forman parte de la guía y se pueden extraer sin conexión.

| Cuando ocurra esto | Qué revisar |
| --- | --- |
| Una frase habla de una semilla unos segundos después del corte | Una transición neutra puede arrancar antes. La semilla se reconoce al mencionarla y el brote crece al oír el cambio. Se comprueba primero el montaje y después el MP4 exportado. |
| La misma palabra se repite en pantalla | La lupa sigue la aparición que corresponde a la voz. El recorte procede del texto visible y debe incluir ambos extremos de la palabra. |
| Alguien se gira, se sienta o levanta una herramienta | El rig conserva la altura, la unión del cuello con el torso, el cabello posterior, los dos brazos y el contacto entre mano y objeto. La cámara debe permitir verificarlo. |
| El plano se ve vacío | Revisa la acción, el encuadre y la luz. Una figura, una calle o un mapa necesitan una razón en el guion. |
| El sonido describe el contacto | La marca del efecto coincide con el gesto en vez de coincidir siempre con el comienzo del archivo. Revisa el resultado junto a la voz. |

Hay **seis modelos GLB**, dos ejemplos Sculta, doce materiales con mapas de color, normales y oclusión, rugosidad y metalicidad, y catorce efectos de acción. El [taller](assets/README.md) incluye las fuentes de los recursos nuevos, instrucciones de carga y vistas renderizadas. Los casos se aplican según el guion, el motor y el presupuesto del plano.

## Qué adjuntar en Gemini

Usa **un archivo por vez**. Si la sesión puede leer archivos por programa, adjunta el [MD completo](https://github.com/TecMarcX/VIDGEMSKILL/releases/download/v1.0.0/VIDGEMSKILL.md). Si procesa el contenido como texto, empieza por [vista de lectura histórica](https://github.com/TecMarcX/VIDGEMSKILL/blob/v1.0.0/assets/LECTURA.txt). Esa vista ocupa **1.258.202 bytes**, conserva las instrucciones y el código y referencia los 65 recursos por nombre, tamaño y huella. Adjunta desde el ZIP los que necesites.

Una estimación local con SentencePiece y el vocabulario Gemma 3 usado por el tokenizador local de Gemini 2.5 dio aproximadamente **340.000 tokens** para la vista de lectura y **2,99 millones** si se interpreta el MD entero como texto, incluidos los recursos codificados. El conteo del servicio puede variar. Hay sesiones que tampoco admitirán la vista. En ese caso utiliza las secciones correspondientes al encargo y aclara qué quedó pendiente de lectura.

Antes de generar, pide que identifique el cierre, separe las reglas comunes de los ejemplos y sitúe la primera aparición de un objeto sobre una frase concreta. Si propone mostrar la semilla mientras se habla de otra cosa, corrige ese plano antes del render. El control local comprueba el archivo, sus enlaces y los ejemplos. **La evaluación no incluyó una sesión autenticada de Gemini Helium** ni garantiza una interpretación idéntica en cada modelo.

## Qué cambia en las apps

- **Android.** La versión interna 37 permite actualizar la instalación oficial anterior aunque el número visible vuelva a 1.0.0. Conserva la firma del autor y los permisos anteriores. Se respeta el navegador predeterminado compatible, se puede recuperar una posición duplicada y el perfil reasignado se mantiene visible aunque cambie de número. **Actualizar MD** prepara ambos formatos y distingue la copia local de una actualización verificada.
- **Windows x64.** El EXE portátil en Rust permite elegir el MD o la vista de lectura y arrastrarlos al chat. Los grupos admiten hasta diez posiciones de Gemini y pueden utilizar carpetas de navegador distintas. Se guarda una copia antes de migrar los datos anteriores. Cambia manualmente al EXE de la beta si vienes de una versión con número mayor. La firma es autofirmada y Windows puede mostrar un aviso.
- **En ambas plataformas.** La × del generador conserva los campos. La papelera permite vaciarlo tras confirmar y mantiene el historial. Comprueba siempre el avatar. El navegador gestiona la sesión real y puede ocultar o cambiar la posición de una cuenta.

## Pruebas de esta entrega

| Entorno | Alcance comprobado |
| --- | --- |
| Guía y paquetes | 55 pruebas públicas con Python, incluidas integridad, 843 enlaces internos, lectura, recursos, sincronía, exportación de un MP4 con FFmpeg, firmas y versiones. El ensayo en JavaScript recorre 540 fotogramas a 30, 45 y 60 fps. |
| Chromium | 36 fotogramas con palabras largas bajo la lupa. En la página de copia servida por HTTP local se probaron 49 copias, 11 salidas manuales y 7 tamaños de pantalla. El entorno restringió el acceso directo mediante `file://`. |
| Modelos y materiales | Se validaron los seis GLB con el validador glTF de Khronos. Se comprobaron los mapas, las muestras de sonido y la regeneración de los recursos procedurales. |
| Android | 86 pruebas con Robolectric y API 36, incluidas migración, preferencias, enlaces, cambio de cuenta, almacenamiento y verificación de la actualización. |
| Android 15 en emulador | Se instaló la beta firmada sobre la 1.6.8 y se conservaron cinco perfiles. Se alternó el navegador predeterminado entre Chrome y Brave y se comprobó dos veces que el MD y la lectura se guardaron sin duplicados. Con un proveedor local de prueba, el perfil 4 que repetía la posición 1 volvió al original, quedó libre y pudo usar la posición 5 después de reiniciar. [Resultado de la prueba](https://github.com/TecMarcX/VIDGEMSKILL/actions/runs/52394802946). |
| Windows | 32 pruebas en Rust bajo Wine x64. Se abrió el EXE firmado, se migraron perfiles de prueba y se arrastraron los dos formatos a un receptor OLE local. Los archivos recibidos coincidieron byte a byte. |

Se usaron datos de prueba. El emulador local de Android 11 sin aceleración no completó el arranque. El ejercicio de Android 15 se ejecutó con aceleración en GitHub Actions. Quedan por comprobar el inicio de sesión con cuentas reales, las variaciones de cada proveedor y el uso en equipos Windows nativos y teléfonos físicos. El repositorio contiene pruebas públicas de distribución. Las pruebas internas de las aplicaciones corresponden al proyecto del autor.

### Repetir las comprobaciones públicas

Desde la raíz de una copia del repositorio, usa Python, Node.js, FFmpeg y las utilidades del SDK de Android. Para las firmas de Windows, instala OpenSSL y osslsigncode. Revisa las dependencias que señalen las pruebas omitidas en tu sistema.

```sh
python3 -B -m unittest discover -s tests -v
node tests/animar.mjs
sha256sum --check assets/SHA256SUMS.txt
```

Para validar una descarga individual, busca el nombre en [SHA256SUMS.txt](assets/SHA256SUMS.txt) y compara su huella. En PowerShell puedes usar `Get-FileHash -Algorithm SHA256` seguido de la ruta del archivo.
