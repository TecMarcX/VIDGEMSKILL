# VIDGEMSKILL

Con **VIDGEMSKILL** puedes darle a Gemini Helium un tema y las instrucciones para producir un video vertical con narración, animación y texto para publicar. También sirve para preparar un tutorial con tus capturas. Puedes usar la skill directamente en Gemini o preparar el encargo con **VIDGEM PRO** en Android.

**[Descargar VIDGEMSKILL.md](https://github.com/TecMarcX/VIDGEMSKILL/raw/refs/heads/main/VIDGEMSKILL.md)** · [Publicación v0.0.11a · CORRECCION DE BUGS 1](https://github.com/TecMarcX/VIDGEMSKILL/releases/tag/v0.0.11a)

La skill es **100 % de código abierto** y se comparte con [CC BY 4.0](LICENSE). VIDGEM PRO tiene la [licencia privada de TecMarcX](https://github.com/TecMarcX/VIDGEMSKILL/blob/main/Licencia-VIDGEM-PRO.txt).

[Cómo usar la app](#cómo-usar-vidgem-pro-150) · [Qué cambió en la skill](#qué-trae-la-v0011) · [Reportar un problema](https://github.com/TecMarcX/VIDGEMSKILL/issues/new) · [English](#quick-start-in-english)

## Cómo usarla en Gemini

1. Descarga [VIDGEMSKILL.md](https://github.com/TecMarcX/VIDGEMSKILL/raw/refs/heads/main/VIDGEMSKILL.md).
2. Adjunta el archivo a una conversación en Gemini. Si tu sesión no admite archivos Markdown, pega el contenido al comienzo del chat. Si usas un [Gem personalizado](https://support.google.com/gemini/answer/15235603?hl=es), también puedes pegarlo en sus instrucciones.
3. Escribe «Usa VIDGEMSKILL.md como instrucciones para este video» y añade tu idea. Al final de la skill tienes una plantilla. Aquí va un ejemplo.

```text
TEMA: Por qué las sombras cambian de tamaño durante el día
DURACION: 40s a más
MOOD: documental
ENFOQUE: dos estudiantes comparan sus sombras en el patio al mediodía y al atardecer
EXTRAS: personajes y fluidez
Marca: TecMarcX
```

Pon tu duración preferida en segundos y añade «a más» si quieres darle margen. Con `40s a más`, Gemini apunta a unos 40 segundos y puede alargar el video si hace falta para terminar la narración y cerrar bien la última toma.

Indica el tema y tu marca. `Marca:`, `Cuenta:` o `Usuario:` añaden un texto gris tenue en el centro del video. Si prefieres omitirlo, escribe «sin marca de agua». Si no indicas ninguna opción, Gemini te preguntará si quieres continuar sin ella.

Si no pones duración, la skill apunta a 60 segundos. También puedes contarle a Gemini lo que quieres en líneas separadas, sin etiquetas. Para un tutorial, adjunta las capturas o los clips e indica qué pasos quieres mostrar.

En [Gemini CLI](https://github.com/google-gemini/gemini-cli/blob/main/docs/reference/commands.md#L523-L538), guarda el archivo en tu carpeta de trabajo y empieza el mensaje con `@VIDGEMSKILL.md` seguido de tu pedido.

## CORRECCION DE BUGS 1 · v0.0.11a · VIDGEM PRO 1.6.1a

- Se quitó la pantalla «Perfil / Cuenta N de Chrome / Abrir Gemini web / Todos los perfiles». Al entrar a un perfil, desde el inicio o desde las personitas de la parte baja, se abre Gemini o Antigravity directamente. Si sales de Gemini con atrás, vuelves a la lista de perfiles.
- **Nuevo chat**, en la barra de Chrome, abre el chat nuevo directamente, sin pasar por esa pantalla, con la cuenta seleccionada en ese momento.
- Se mantienen los cinco perfiles por defecto y el cambio de página o de tanda con las flechas.
- La versión de Android sigue siendo 1.6.1 por dentro, con código interno 29, así que se instala encima de la 1.6.1 sin desinstalar. El archivo se llama `VIDGEM-PRO-1.6.1a.apk`.
- La guía VIDGEMSKILL.md y la edición de Windows no cambian respecto de la v0.0.11.

## Qué trae la v0.0.11

[Ver cambios, comprobaciones y sumas SHA-256](CAMBIOS.md)

- **Lectura por decisiones.** La [ruta para Gemini](VIDGEMSKILL.md#ruta-de-lectura-para-gemini) reúne la base común y separa las diferencias de 2.5D, MID y 3D. El catálogo de ejemplos y las pruebas de entrada quedan al final. Una referencia de mapa, calle o vehículo solo interviene si explica el tema.
- **Más acciones por frase.** Cada [hito](VIDGEMSKILL.md#de-la-frase-a-los-hitos-visibles) conecta voz, gráficos, movimiento, cambio de escenario y evidencia del MP4. Se comprueban orden, cobertura y desfase a 60 o 45 fps según la técnica.
- **Personajes y lupa.** La guía ajusta cuello y silueta, verifica cada [apoyo](VIDGEMSKILL.md#auditoría-de-pasos-y-cortes) y permite un corte coherente si caminar sobra. La [lupa](VIDGEMSKILL.md#ajuste-de-la-lupa-a-la-palabra-completa) se dimensiona para la palabra entera antes de entrar.
- **Render.** Se añaden guías de Remotion, HyperFrames, Three.js y medición tipográfica. Los 80 MB son una referencia orientativa por MP4. La duración, el canal y la calidad determinan el peso final.

## Qué trae la v0.0.9

Amplía las pautas de modelado y animación 2.5D y 3D, el seguimiento de la voz y la verificación del video final. Las instrucciones para modelar y animar en 3D detallan cómo usar Sculta, los métodos de la skill y las habilidades adjuntas al encargo.

## Qué trae la v0.0.8

Esta edición conserva todas las líneas de la v0.0.7. La primera nota indica la versión nueva. El rótulo v0.0.6 del texto base se mantiene para conservar el original.

- **Revisión de la exportación completa.** Después del render, el agente tiene que decodificar el MP4 desde el primer cuadro hasta el último y escuchar la mezcla entera. Cruza la voz, las acciones y los cortes con el montaje previsto. Revisa la forma de caras, manos, objetos y uniones en movimiento, también durante las transiciones.
- **Reparación y nueva revisión.** Si falla un solo cuadro, tiene que rehacer la parte afectada, comprobar los empalmes, volver a exportar y reiniciar el QA desde el cuadro 0. El cierre recibe además una inspección a velocidad reducida y cuadro por cuadro. Si el entorno impide completar una prueba, debe dejarla pendiente.
- **Fichas en cuatro idiomas.** La skill reconoce los encabezados de VIDGEM PRO 1.7.5, las duraciones mínimas, la intensidad del 3D, los bloques repetidos a propósito y los diálogos literales.
- **Sculta opcional.** Para una pieza que necesite volumen, encajes o cortes precisos, el agente puede usar [Sculta v0.4.7](https://github.com/wrong-nebula/sculta/releases/tag/v0.4.7). [La sección de modelado](VIDGEMSKILL.md#sculta-como-motor-opcional-de-modelado-3d--v008) incluye cinco descargas oficiales, sus SHA-256 y un ejemplo que exporta una malla GLB. El agente comprueba si puede descargar y ejecutar la herramienta en el equipo que modela. Si no puede, sigue con la ruta 3D disponible. En el teléfono basta con el APK.

### Qué se conserva de la v0.0.7

La edición anterior incorporó cinco tablas de decisión para iconos, brillo, cadencia y efectos.

- **Iconos y brillo.** La firma del creador, el logo del producto y el icono de una acción cumplen funciones distintas. El brillo sigue la superficie visible del objeto durante el movimiento.
- **Cadencia.** Si algún tramo tiene animación 3D, toda la pieza usa 45 fps nativos. En 2.5D sin 3D se usan 60 fps. El 2D puro conserva sus opciones de renderizado.
- **Sonido.** La tabla [Qué instante se mide](VIDGEMSKILL.md#qué-instante-se-mide) separa el momento de la palabra, el primer ataque audible y el acento del efecto.

El [mapa de decisiones](VIDGEMSKILL.md#mapa-de-decisiones) permite ir desde la ficha de VIDGEM PRO hasta las instrucciones de voz, montaje, animación y entrega. Las tablas reúnen las reglas compartidas y mantienen las condiciones particulares junto a cada opción.

- [Voz y visibilidad](VIDGEMSKILL.md#voz-y-visibilidad) distingue la voz en off, la presentación en cámara y los turnos de diálogo.
- [Alcance del 3D](VIDGEMSKILL.md#dos-decisiones-independientes) separa qué tiene volumen, con qué intensidad y cómo aparece. Para combinar dibujo y volumen en la misma acción, puedes escribir «EXTRAS: Hazlo en MID. Una mano dibujada entrega una ficha 3D en la ventanilla».
- Los [52 casos de prueba](VIDGEMSKILL.md#otros-casos-de-regresión-de-la-entrada) están agrupados por tema. Cada entrada conserva su resultado esperado. La sección [Qué comparar en cada prueba](VIDGEMSKILL.md#qué-comparar-en-cada-prueba) vincula las acciones previstas con lo que debe verse en los fotogramas.

### Cómo pedir más movimiento y 3D

```text
TEMA: ¿Por qué crece una sombra al acercar un objeto a la linterna?
DURACION: 40s a más
MOOD: tono documental moderado
ENFOQUE: Mantén la pared fija y sigue dos rayos desde la luz hasta la sombra.
EXTRAS: ejemplo cotidiano, narradora, el fenómeno explicado en 3D inmersivo, emergente
Marca: sin marca de agua
```

- Las explicaciones nuevas muestran qué cambia y qué consecuencia se observa. El movimiento sigue los tiempos de la narración.
- En **Usar 3D**, elige elemento clave, escenario, personajes o toda la escena. La intensidad puede ser sutil, moderada, marcada o inmersiva. Escribe «emergente» en los extras para pedir ese tipo de entrada, también en 2D.
- Si ya te gusta el montaje, adjunta la pieza o su proyecto y pide «Corrige solo el 3D en este tramo. Conserva las entradas emergentes, los cortes y la voz». Añade el segundo del fallo si lo conoces.

<a id="cómo-usar-vidgem-pro-180"></a>

<a id="cómo-usar-vidgem-pro-181"></a>

## Cómo usar VIDGEM PRO 1.5.0

**Instalación.** Descarga [el APK firmado de la versión 1.6.1a](https://github.com/TecMarcX/VIDGEMSKILL/releases/download/v0.0.11a/VIDGEM-PRO-1.6.1a.apk) y ábrelo desde Descargas. Para actualizar, instala encima de la copia oficial anterior y conserva tus perfiles. Si Android muestra «No se instaló la app», comprueba el espacio, el permiso de instalación de la app que abre el archivo y si ya hay una copia con otra firma. Si persiste, incluye el modelo, la versión de Android y el código de error en el reporte. Evita desinstalar antes de guardar tus datos.

**Actualizaciones de la app.** La nueva numeración conserva el paquete y la firma de TecMarcX. El código interno sube de 24 a 26, por lo que Android reconoce la actualización desde la antigua 1.8.2. La compilación intermedia 25 también puede actualizarse. Instala esta versión una vez desde el enlace. A partir de ella, al volver a la pantalla de perfiles la app consulta [el manifiesto de versiones](vidgem-pro.json) de GitHub. Tras una consulta correcta espera 12 horas antes de volver a consultar automáticamente. **Actualizar app** permite comprobarlo en cualquier momento.

Si hay una versión posterior, VIDGEM PRO descarga el APK en segundo plano, comprueba tamaño, SHA-256, paquete, versión y certificado y deja el instalador en `Descargas/VIDGEMSKILL PRO/`. Solo reemplaza su propia descarga anterior tras comprobar la nueva. Puedes elegir **Instalar** o **Más tarde**. Android pide autorización para instalar desde esta fuente y confirmar la actualización. Si prefieres, abre después el APK desde Descargas. La consulta de versión no envía perfiles ni claves de API.

| Nombre de descarga | Versión interna histórica | Código Android |
| --- | --- | --- |
| 1.0.0 | 1.7.4 | 20 |
| 1.1.0 | 1.7.5 | 21 |
| 1.2.0 | 1.8.0 | 22 |
| 1.3.0 | 1.8.1 | 23 |
| 1.4.0 | 1.8.2 | 24 |
| 1.5.0 | 1.5.0 | 26 |

En las publicaciones anteriores, las copias idénticas comparten el mismo número de descarga. Se conservan los binarios firmados y sus etiquetas de Git originales.

### Gemini y Antigravity Remote

Al tocar **Antigravity** por primera vez, la app copia por orden los nombres y números de cuenta de los primeros cinco perfiles de Gemini que tengas. Los espacios que falten quedan disponibles para añadir perfiles. Si la lista está vacía, puedes crear los cinco directamente en Remote. La copia se hace una sola vez. Editar o eliminar un perfil después afecta solo a su pestaña, incluso si cierras la app y vuelves a abrirla. Los perfiles de Remote llevan sus propios borradores, historial y ventanas. Las dos pestañas siguen usando las sesiones de Google que tengas en Chrome.

- Antes de entrar en Remote, lee el aviso y toca **× → Sí**. **No** vuelve al aviso. Puedes regresar a Gemini sin confirmar y consultar el texto cuando quieras en **Ajustes → Cuota de Antigravity**.
- En una prueba de TecMarcX con una cuenta Free, un video **2.5D** en **Helium Medium** consumió el **43 %** de la cuota semanal y dejó el **57 %**. Un trabajo en 3D podría gastar más. En Free o Plus, High puede agotar la cuota antes de terminar un video y la espera puede llegar a siete días. Para uso frecuente se recomienda Pro. Si están disponibles, prueba Helium o Hydrogen en Medium.
- Para preparar varios videos, empieza por Gemini. Las cuotas se contabilizaron por separado en las pruebas de TecMarcX. Comprueba el consumo y la renovación en tu cuenta. La duración, el modelo y el plan pueden cambiar el resultado.
- Selecciona un perfil para abrir [Antigravity Remote](https://antigravity.google.com/remote) en Chrome. La primera cuenta ocupa la posición 1 en VIDGEM y la 0 en la dirección web. Comprueba qué cuenta está activa y que tengas acceso a Remote. En **⋮** puedes editarla, abrir **Prompt** o usar **Tema rápido**. La app no envía el mensaje por ti.

### Aspecto y movimiento

Todos los temas usan un fondo fijo. **Plata polar** tiene fondo gris oscuro y texto blanco tenue. Si usabas **Grafito**, al actualizar se aplica **Plata polar**.

El engranaje de la pantalla principal abre **Ajustes**. Puedes apagar por separado el logo animado y la entrada en 3D. Toca la pantalla para saltar la introducción o elige **Ver introducción** para repetirla. La entrada dura 3,4 segundos y se exportó a 1080 × 1350 con Remotion y Three.js. El reflejo del logo se creó con HyperFrames.

En **Créditos → Dar un café** se desbloquean nueve temas sin necesidad de donar. **Sí** aplica **Café con leche**, con fondo marrón y borde crema. Puedes elegir otro tema en **Ajustes → Temas** o tocar **Regresar al tema anterior**. El tema se aplica a la interfaz, el icono de Android, el logo y la introducción. Algunos lanzadores tardan en actualizar el icono.

### Del tema a Gemini

1. **Configura un perfil.** Toca **Añadir perfil** y elige el número de cuenta de Chrome. Si hace falta otra sesión, toca **Iniciar sesión en Google** dentro del editor de perfil y vuelve a VIDGEM. La primera cuenta es la 1. Selecciona el idioma arriba a la derecha. La app empieza en **ESP (LAT)** y también ofrece **ENG (USA)**, **Русский** y **Português (BR)**.
2. **Prepara la skill.** Abre un perfil y toca **Actualizar MD** en la barra inferior. La app consulta [el Markdown de la rama principal](https://github.com/TecMarcX/VIDGEMSKILL/blob/main/VIDGEMSKILL.md) y lo guarda en `Descargas/VIDGEMSKILL/VIDGEMSKILL.md`. Espera **OK · Última versión** para confirmar la consulta. El APK incluye la v0.0.11. Puedes actualizar la skill sin reinstalar la app.
3. **Elige el modo.** En **⋮ → Tema rápido**, escribe el tema, la duración mínima en segundos y tu marca. El mood recomendado en español es «lisuriento». Puedes editarlo, borrarlo o tocar **No usar recomendación**. Si activas **3D**, la barra elige entre sutil, moderado, marcado e inmersivo para toda la escena.
4. **Copia y revisa.** Toca **Copiar prompt y abrir Gemini** o **Copiar y volver a Gemini** si ya estás en el chat. Pega el mensaje, abre **+ → Archivos**, elige el Markdown y confirma que aparezca el adjunto. Pulsa **Enviar** cuando quieras. La guía de **Actualizar MD** explica estos pasos. El pegado, el adjunto y el envío quedan en tus manos.

Si quieres más opciones, entra en **⋮ → Prompt → Tema · Cambiar**. **Otros temas** muestra **Tema rápido** y **Otro tema**. Los 30 temas agrupados por tipo se abren al tocar su categoría. También puedes buscarlos por nombre.

- **Sin API**, VIDGEM arma una ficha directa. Para el video, elige una sesión de Gemini capaz de ejecutar el proyecto y exportar archivos.
- **Con API**, Google recibe la idea, los ajustes y títulos recientes del perfil para proponer alternativas. La app prepara la ficha elegida. Mantén tu clave en el ajuste de API y fuera de los prompts y capturas. Hay [ejemplos de respuestas simuladas](VIDGEMSKILL.md#contrato-de-la-api-de-ideas-y-simulaciones-para-vidgem-pro) con una o varias cuentas.

### Orquestar escenas

En **Prompt → Orquestar escenas**, arrastra una pieza de color a la secuencia. Suéltala donde quieras insertarla y completa sus ajustes. Para mover una pieza ya colocada, arrástrala por los puntos de la izquierda. También puedes tocar una pieza para editarla o abrir **⋮** para duplicarla, moverla, insertar otra o eliminarla. **↶** y **↷** deshacen y rehacen cambios durante la edición.

| Pieza | Qué puedes dirigir |
| --- | --- |
| Escenario | Lugar, transición, iluminación y objetos que deben permanecer. |
| Personaje | Quién actúa, entrada, posición, mirada, gesto y postura. |
| Diálogo | Hablante o narración, texto literal, intención, destinatario y reacción. |
| Cámara | Movimiento, encuadre, objetivo, recorrido y velocidad. |

Cada pieza admite duración, pausa previa y una palabra o señal de sincronización. Si dejas los tiempos vacíos, el audio guía el ritmo. La secuencia admite hasta **24 bloques y 3 personajes**. En **Reparto** puedes elegir una voz o marcar **Sin voz**. El texto de ese personaje queda guardado en el editor y la ficha indica que actúe en silencio. Comprueba la **Vista previa** y activa **Usar orquestación** para incluir la secuencia en el prompt.

### Perfiles y acceso web

- **Gemini.** Si cambias de cuenta en la web, toca el número del perfil en la barra de VIDGEM para recordar el cambio. Cuando Chrome comunica el número de cuenta, la app lo guarda para la próxima apertura. Si Chrome omite ese dato, VIDGEM conserva el número guardado. Puedes fijarlo en **⋮ → Editar perfil**. Si cambias el orden de las sesiones de Google en Chrome, comprueba ese número.
- **YouTube.** Usa **Iniciar sesión en Google** en la pestaña de Chrome. Añade el número correspondiente en **Mis cuentas**. **Cambiar de canal** te permite revisar qué canal usarás. Confirma siempre el canal antes de subir un video.
- **Barra inferior.** El icono de personas abre todos los perfiles. Se retiraron el icono duplicado de la parte superior y los accesos directos a TikTok. Se conserva el texto para publicar en TikTok y YouTube.

VIDGEM recuerda la última selección de cada red. Los servicios pueden caducar una sesión, pedir verificación o limitar el acceso desde un navegador integrado. Para usar las funciones web necesitas Chrome y Android System WebView actualizados.

### Dar un café ☕

La firma de **TecMarcX** y sus enlaces están en **Créditos**. Si el proyecto te sirvió, tú decides si invitarme un café y cuánto aportar. Siempre estaré agradecido. Toca la taza animada para ver la dirección de Binance y copiarla. Solo recibe **USDT por Ethereum (ERC20)**. Cuando se copia la dirección aparece un agradecimiento. Cualquier transferencia se hace fuera de la app.

## Opciones de voz y música de la v0.0.6

- El acompañamiento predeterminado es un beat o una base lo-fi instrumental generada en el proyecto. Puedes pedir una pista en Google Flow Music, si está disponible, o indicar «sin música», «solo voz» o «sin audio».
- La narración va en off por defecto. Puedes elegir narradora, pedir que quien narra salga en pantalla o usar diálogos en los que cada personaje mueve la boca al hablar.
- El QA incluye 38 controles y amplía la revisión de la mezcla, las referencias audiovisuales y la continuidad entre tramos.

## Qué puedes hacer con la skill

- **Empezar con una idea.** Dale un tema y deja que Gemini arme la pieza. También puedes elegir cuánto dura, cómo suena y dónde transcurre.
- **Contar la historia con animación 2D.** La skill pide escenarios hechos para cada plano, movimiento de cámara con profundidad y mapas con contornos reales cuando el tema lo necesita.
- **Hacer que voz, imagen y sonido caigan juntos.** La locución marca el ritmo. Los textos de énfasis, las acciones y los efectos entran en el momento de la palabra que los dispara.
- **Mostrar dónde hacer clic.** Si adjuntas capturas o grabaciones para un tutorial, el resaltado se apoya en las coordenadas del botón para seguirlo aunque la cámara se acerque.
- **Hacer que el video vuelva a empezar con naturalidad.** La última frase enlaza con la primera y la imagen final conecta con la inicial.
- **Revisar antes y después de exportar.** La skill pide examinar el montaje completo y repetir el control sobre el MP4 definitivo después de cualquier reparación.
- **Tener listo el texto para publicar.** Recibes el MP4 vertical de **1080 × 1920** y un TXT con títulos, descripciones y hashtags para TikTok y YouTube.

Para sacar el MP4 necesitas una sesión que pueda ejecutar código, manejar archivos y codificar video. La skill elige entre Remotion con HyperFrames, Remotion solo, un navegador sin interfaz o Python con FFmpeg. Si quieres editar el video por tu cuenta, puedes pedir el ZIP del proyecto fuente con las referencias y licencias de los recursos en `FUENTES.md`.

## Si el video sale raro

Si se adelantó un texto, se marcó el botón equivocado o se cortó la voz al final, cuéntame qué pasó en [Issues](https://github.com/TecMarcX/VIDGEMSKILL/issues). Puedes abrir un reporte o comentar en uno que ya describa el mismo fallo, en el idioma que prefieras. Con estos datos me ayudas a encontrar qué instrucción conviene ajustar.

- La versión de la skill o el enlace a la revisión que usaste, y el modelo o entorno de Gemini.
- El tema o fragmento del prompt, la duración y el segundo en que aparece el fallo.
- Qué esperabas ver y qué salió. Si puedes compartir una captura o un clip breve, quita primero cualquier dato privado.

## Versiones y licencia

La versión actual es [v0.0.11a · CORRECCION DE BUGS 1](https://github.com/TecMarcX/VIDGEMSKILL/releases/tag/v0.0.11a). Puedes [comparar los cambios con la v0.0.11](https://github.com/TecMarcX/VIDGEMSKILL/compare/v0.0.11...v0.0.11a). Las versiones anteriores están en [Releases](https://github.com/TecMarcX/VIDGEMSKILL/releases).

La skill y el README se publican bajo [Creative Commons Atribución 4.0 Internacional (CC BY 4.0)](LICENSE). Puedes compartirlos y adaptarlos, también para uso comercial, si das crédito a **TecMarcX** (antes MarcoAF02X), enlazas la licencia e indicas qué cambiaste. Para citar esta versión puedes usar «VIDGEMSKILL v0.0.11a, de TecMarcX, CC BY 4.0» con los enlaces al archivo y a la licencia.

Gemini, Remotion, HyperFrames, [Sculta](https://github.com/wrong-nebula/sculta/blob/v0.4.7/LICENSE) y los recursos que uses en tu proyecto se rigen por sus propios términos y licencias. Revisa esos permisos antes de publicar un video y guarda las atribuciones en `FUENTES.md`.

## Pruebas locales

En un clon que incluya las etiquetas de las versiones anteriores, ejecuta `python3 -B -m unittest discover -s tests -v` desde la raíz. Las pruebas comprueban las líneas de la versión anterior, los 13 pilares, los 38 controles, los 52 casos de entrada, las tablas y los ejemplos. También verifican las fichas de API, los catálogos de idiomas y voces, la licencia y los archivos distribuidos. Funcionan sin claves y sin llamar a Gemini.

- Con `ffmpeg` y `ffprobe` en el PATH se generan MP4 sintéticos a 45 y 60 fps. La prueba introduce una separación entre piezas, un desfase de tres cuadros y un clic de audio. Luego vuelve a generar la secuencia corregida y revisa todos los cuadros. Es una comprobación de esas señales concretas. Cada producción necesita su propia inspección visual y sonora.
- Si tienes `aapt` y `apksigner` de Android SDK, también se revisan la versión, los permisos y el certificado de firma.
- Para reproducir el ejemplo de modelado, apunta `SCULTA_BIN` a la CLI verificada de Sculta 0.4.7. La variable opcional `SCULTA_ARCHIVES` permite contrastar las cinco descargas con la tabla de la skill. Las pruebas no descargan ejecutables.

## Cómo hice la skill

Para hacer esta skill usé **Gemini Carbon en alto**, **Claude** y un poco de **ChatGPT Astra**.

## Quick start in English

VIDGEMSKILL helps you make vertical videos with **Gemini Helium**. It was developed with Gemini Carbon on High, Claude, and a bit of ChatGPT Astra.

1. [Download VIDGEMSKILL.md](https://github.com/TecMarcX/VIDGEMSKILL/raw/refs/heads/main/VIDGEMSKILL.md). Attach it in Gemini or paste the Markdown into the conversation.
2. Tell Gemini to follow it. Give it a topic and add `Marca: YourName` for a faint, centered watermark, or say «sin marca de agua» to skip it. For a flexible length, try `DURACION: 40s or longer`. Add screenshots or recordings for a walkthrough. To request English narration, add `EXTRAS: Use English narration`.
3. Rendering requires a code-enabled session that can encode video. The skill delivers a vertical MP4 and a TXT with suggested titles, descriptions and hashtags for TikTok and YouTube. The editable project ZIP is available on request.

The [Android 1.6.1a APK](https://github.com/TecMarcX/VIDGEMSKILL/releases/download/v0.0.11a/VIDGEM-PRO-1.6.1a.apk) includes VIDGEMSKILL v0.0.11. This bug-fix release removes the intermediate «Abrir Gemini web» screen: opening a profile or tapping new chat goes straight to Gemini or Antigravity. **Update MD** refreshes the file from the profile toolbar. **Update app** checks for signed APK updates. Android asks before installing. The version code advances to 26, so you can update from the previous 1.8.2 without uninstalling. The default **Plata polar** theme uses neutral grays and soft white. All themes have static backgrounds. A previous Grafito selection switches to Plata polar. Antigravity Remote copies up to five Gemini profiles once and keeps edits separate. Open the coffee section in Credits to unlock nine themes for free. Use Settings to change the theme and control the logo and intro animations. Switch languages in the top right, choose **Quick topic** or arrange blocks in the scene editor, then copy the prompt. Paste it in Gemini, attach the Markdown and review the message before sending it. The skill is licensed under CC BY 4.0. The publicly downloadable APK has a separate proprietary license.

Found a problem? Open an [issue](https://github.com/TecMarcX/VIDGEMSKILL/issues/new) in your language. Include the skill version, the prompt you can share, the timestamp, and what you expected to see.
