# VIDGEMSKILL

Una skill para crear **videos verticales sorprendentes con Gemini Helium, incluso en su versión gratis**. La hice para sacar partido de la opción más básica de Gemini y pasar de una idea a una historia animada en 2D o a un tutorial con tus propias capturas. Por el ritmo del montaje y el detalle de la animación, el resultado me recuerda a Claude.

[Markdown (.md)](VIDGEMSKILL.md) · [Texto (.txt)](VIDGEMSKILL.txt) · [Descargar ZIP](https://github.com/TecMarcX/VIDGEMSKILL/raw/refs/heads/main/VIDGEMSKILL-v0.0.7.zip) · [VIDGEM PRO 1.7.4 para Android](https://github.com/TecMarcX/VIDGEMSKILL/releases/download/v0.0.7/VIDGEM-PRO-1.7.4.apk) · [Reportar un problema](https://github.com/TecMarcX/VIDGEMSKILL/issues/new) · [English](#quick-start-in-english)

El TXT contiene la misma skill en texto plano. El ZIP incluye el Markdown, este README, la licencia y una [página HTML](index.html) con un botón de descarga. Si te falla la descarga directa del Markdown, extrae el ZIP y abre `index.html` en tu navegador.

## Cómo usarla en Gemini

1. Abre [VIDGEMSKILL.md](VIDGEMSKILL.md) en GitHub y usa el botón de descarga junto a **Raw**.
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

## Qué trae la v0.0.7

La edición v0.0.7 añade cinco tablas de decisión y conserva el encabezado interno v0.0.6 del documento original. Para reconocer la nueva descarga, busca [Decisiones que comparten varios controles](VIDGEMSKILL.md#decisiones-que-comparten-varios-controles) justo debajo del mapa.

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

### Cómo usar VIDGEM PRO

[Descargar APK firmado de VIDGEM PRO 1.7.4](https://github.com/TecMarcX/VIDGEMSKILL/releases/download/v0.0.7/VIDGEM-PRO-1.7.4.apk) · [Licencia de la aplicación](https://github.com/TecMarcX/VIDGEMSKILL/blob/main/Licencia-VIDGEM-PRO.txt)

1. En Android 10 o posterior, elige una categoría o escribe tu idea en **Otro tema**. También puedes usar el modo tradicional. Configura voz, duración, marca y los ajustes visuales que quieras.
2. **Sin API**, la app crea el encargo directo. **Con API**, pide tres ideas a Gemini Flash y prepara una ficha con la seleccionada. La consulta de ideas se hace antes de crear el video. No pegues claves en el mensaje.
3. Adjunta el Markdown en Gemini y pega el encargo completo, incluida la última línea. Si ya elegiste una idea, el agente debe producir solo esa. Puedes ver ejemplos de entradas, respuestas simuladas y errores en «Contrato de la API de ideas» dentro de la skill.

El APK 1.7.4 conserva la firma de TecMarcX y la copia integrada de la skill v0.0.5. Puedes instalar la app por primera vez o actualizarla sin desinstalar. En **Créditos → Dar un café ☕** puedes copiar la dirección de Binance para aportes en USDT por la red Ethereum (ERC20). El botón solo copia la dirección.

Si ya usas la app, puedes obtener la skill v0.0.7 sin reinstalarla. Toca **Adjuntar** con conexión a internet. La app consulta [VIDGEMSKILL.md en la rama principal](https://github.com/TecMarcX/VIDGEMSKILL/blob/main/VIDGEMSKILL.md) y guarda el archivo en `Descargas/VIDGEMSKILL/VIDGEMSKILL.md`. Espera **OK · Última versión** y en Gemini selecciona el archivo manualmente desde **Tarea → + → Archivos**. Toca **Guía** para ver el tutorial.

La app tiene [licencia propia](https://github.com/TecMarcX/VIDGEMSKILL/blob/main/Licencia-VIDGEM-PRO.txt) y se distribuye por separado del ZIP de la skill.

### Qué se conserva de la v0.0.6

- El acompañamiento predeterminado es un beat o una base lo-fi instrumental generada en el proyecto. Puedes pedir una pista en Google Flow Music, si está disponible, o indicar «sin música», «solo voz» o «sin audio».
- La narración va en off por defecto. Puedes elegir narradora, pedir que quien narra salga en pantalla o usar diálogos en los que cada personaje mueve la boca al hablar.
- El QA incluye 38 controles y amplía la revisión de la mezcla, las referencias audiovisuales y la continuidad entre tramos.

## Qué puedes hacer con la skill

- **Empezar con una idea.** Dale un tema y deja que Gemini arme la pieza. También puedes elegir cuánto dura, cómo suena y dónde transcurre.
- **Contar la historia con animación 2D.** La skill pide escenarios hechos para cada plano, movimiento de cámara con profundidad y mapas con contornos reales cuando el tema lo necesita.
- **Hacer que voz, imagen y sonido caigan juntos.** La locución marca el ritmo. Los textos de énfasis, las acciones y los efectos entran en el momento de la palabra que los dispara.
- **Mostrar dónde hacer clic.** Si adjuntas capturas o grabaciones para un tutorial, el resaltado se apoya en las coordenadas del botón para seguirlo aunque la cámara se acerque.
- **Hacer que el video vuelva a empezar con naturalidad.** La última frase enlaza con la primera y la imagen final conecta con la inicial.
- **Detectar los fallos antes de exportar.** La skill pide revisar la sincronía de todo el metraje y mirar fotogramas del principio, la mitad y el final.
- **Tener listo el texto para publicar.** Recibes el MP4 vertical de **1080 × 1920** y un TXT con títulos, descripciones y hashtags para TikTok y YouTube.

Para sacar el MP4 necesitas una sesión que pueda ejecutar código, manejar archivos y codificar video. La skill elige entre Remotion con HyperFrames, Remotion solo, un navegador sin interfaz o Python con FFmpeg. Si quieres editar el video por tu cuenta, puedes pedir el ZIP del proyecto fuente con las referencias y licencias de los recursos en `FUENTES.md`.

## Si el video sale raro

Si se adelantó un texto, se marcó el botón equivocado o se cortó la voz al final, cuéntame qué pasó en [Issues](https://github.com/TecMarcX/VIDGEMSKILL/issues). Puedes abrir un reporte o comentar en uno que ya describa el mismo fallo, en el idioma que prefieras. Con estos datos me ayudas a encontrar qué instrucción conviene ajustar.

- La versión de la skill o el enlace a la revisión que usaste, y el modelo o entorno de Gemini.
- El tema o fragmento del prompt, la duración y el segundo en que aparece el fallo.
- Qué esperabas ver y qué salió. Si puedes compartir una captura o un clip breve, quita primero cualquier dato privado.

## Versiones y licencia

La versión actual es [v0.0.7](https://github.com/TecMarcX/VIDGEMSKILL/blob/main/VIDGEMSKILL-v0.0.7.zip). Para comparar, puedes consultar el [Markdown de la v0.0.6](https://github.com/TecMarcX/VIDGEMSKILL/blob/v0.0.6/VIDGEMSKILL.md). Las versiones anteriores están en [Releases](https://github.com/TecMarcX/VIDGEMSKILL/releases).

La skill y el README se publican bajo [Creative Commons Atribución 4.0 Internacional (CC BY 4.0)](LICENSE). Puedes compartirlos y adaptarlos, también para uso comercial, si das crédito a **TecMarcX** (antes MarcoAF02X), enlazas la licencia e indicas qué cambiaste. Para citar esta versión puedes usar «VIDGEMSKILL v0.0.7, de TecMarcX, CC BY 4.0» con los enlaces al archivo y a la licencia.

Gemini, Remotion, HyperFrames y los recursos que uses en tu proyecto se rigen por sus propios términos y licencias. Revisa esos permisos antes de publicar un video y guarda las atribuciones en `FUENTES.md`.

## Pruebas locales

Desde la raíz del repositorio, ejecuta `python3 -B -m unittest discover -s tests -v`. Las pruebas verifican los 13 pilares, los 38 controles, los 52 casos de entrada y los 26 bloques de código y ejemplos de la revisión. También comprueban el contenido del APK y el ZIP, las fichas de la API y las funciones de composición, proyección, nitidez y sincronía. Se ejecutan sin claves ni llamadas a Gemini. Para verificar la firma de Android, usa `apksigner verify --verbose --print-certs VIDGEM-PRO-1.7.4.apk` y compara el certificado con el de la versión anterior.

## Cómo hice la skill

Para hacer esta skill usé **Gemini Carbon en alto**, **Claude** y un poco de **ChatGPT Astra**.

## Quick start in English

VIDGEMSKILL helps you make striking vertical videos with **Gemini Helium, including the free version**. It was developed with Gemini Carbon on High, Claude, and a bit of ChatGPT Astra.

1. [Download VIDGEMSKILL.md](https://github.com/TecMarcX/VIDGEMSKILL/blob/main/VIDGEMSKILL.md) using the download button next to **Raw**. Attach it in Gemini or paste the Markdown into the conversation.
2. Tell Gemini to follow it. Give it a topic and add `Marca: YourName` for a faint, centered watermark, or say «sin marca de agua» to skip it. For a flexible length, try `DURACION: 40s or longer`. Add screenshots or recordings for a walkthrough. To request English narration, add `EXTRAS: Use English narration`.
3. Rendering requires a code-enabled session that can encode video. The skill delivers a vertical MP4 and a TXT with suggested titles, descriptions and hashtags for TikTok and YouTube. The editable project ZIP is available on request.

Found a problem? Open an [issue](https://github.com/TecMarcX/VIDGEMSKILL/issues/new) in your language. Include the skill version, the prompt you can share, the timestamp, and what you expected to see.
