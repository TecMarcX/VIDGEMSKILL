# VIDGEMSKILL

Una skill para crear videos verticales con Gemini. La hice para contar historias con animación 2D y para armar tutoriales a partir de capturas o grabaciones de pantalla.

[Descargar la skill](https://github.com/MarcoAF02X/VIDGEMSKILL/blob/main/VIDGEMSKILL.md) · [Versiones](https://github.com/MarcoAF02X/VIDGEMSKILL/releases) · [Reportar un problema](https://github.com/MarcoAF02X/VIDGEMSKILL/issues/new) · [English](#quick-start-in-english)

## Cómo usarla en Gemini

1. Abre [VIDGEMSKILL.md](VIDGEMSKILL.md) en GitHub y usa el botón de descarga junto a **Raw**.
2. Adjunta el archivo a una conversación en Gemini. Si tu sesión no admite archivos Markdown, pega el contenido al comienzo del chat. Si usas un [Gem personalizado](https://support.google.com/gemini/answer/15235603?hl=es), también puedes pegarlo en sus instrucciones.
3. Escribe «Usa VIDGEMSKILL.md como instrucciones para este video» y añade tu idea. Al final de la skill tienes una plantilla. Aquí va un ejemplo.

```text
TEMA: Por qué las sombras cambian de tamaño durante el día
DURACION: 45s
MOOD: documental
ENFOQUE: patio de una escuela
EXTRAS: compara la sombra de una misma persona al mediodía y al atardecer
```

Con el tema basta. Si no pones duración, la skill apunta a 60 segundos. También puedes contarle a Gemini lo que quieres en líneas separadas, sin etiquetas. Para un tutorial, adjunta las capturas o los clips e indica qué pasos quieres mostrar.

En [Gemini CLI](https://github.com/google-gemini/gemini-cli/blob/main/docs/reference/commands.md#L523-L538), guarda el archivo en tu carpeta de trabajo y empieza el mensaje con `@VIDGEMSKILL.md` seguido de tu pedido.

## Qué hace la skill

La locución marca el ritmo. La skill le pide a Gemini que tome el tiempo de cada palabra para saber cuándo destacar texto, mover un objeto o lanzar un efecto de sonido. Si usas capturas, también le pide medir la posición de cada botón para que el resaltado siga en su sitio al acercar la cámara.

El video va en vertical a **1080 × 1920** y el cierre enlaza con el inicio tanto en la voz como en la imagen. Antes de exportar, la skill pide revisar los tiempos de todo el video y comprobar fotogramas del principio, la mitad y el final. La entrega prevista es el MP4 y el proyecto editable, con las fuentes y licencias de los recursos en `FUENTES.md`.

Para sacar el MP4 necesitas una sesión que pueda ejecutar código, manejar archivos y usar Remotion, HyperFrames, Python y FFmpeg. La música nativa de Gemini es opcional. Si tu sesión permite armar el proyecto pero no exportar el video, la skill pide el proyecto y el comando de render.

## Si el video sale raro

Si se adelantó un texto, se marcó el botón equivocado o se cortó la voz al final, cuéntame qué pasó en [Issues](https://github.com/MarcoAF02X/VIDGEMSKILL/issues). Puedes abrir un reporte o comentar en uno que ya describa el mismo fallo, en el idioma que prefieras. Con estos datos me ayudas a encontrar qué instrucción conviene ajustar.

- La versión de la skill o el enlace a la revisión que usaste, y el modelo o entorno de Gemini.
- El tema o fragmento del prompt, la duración y el segundo en que aparece el fallo.
- Qué esperabas ver y qué salió. Si puedes compartir una captura o un clip breve, quita primero cualquier dato privado.

## Versiones y licencia

La primera versión es [v0.0.1](https://github.com/MarcoAF02X/VIDGEMSKILL/releases/tag/v0.0.1). Para citarla o repetir una prueba, usa el [archivo de esa versión](https://github.com/MarcoAF02X/VIDGEMSKILL/blob/v0.0.1/VIDGEMSKILL.md). La descarga de arriba apunta a la versión actual de `main`.

La skill y el README se publican bajo [Creative Commons Atribución 4.0 Internacional (CC BY 4.0)](LICENSE). Puedes compartirlos y adaptarlos, también para uso comercial, si das crédito a **MarcoAF02X**, enlazas la licencia e indicas qué cambiaste. Para citar la versión original puedes usar «VIDGEMSKILL v0.0.1, de MarcoAF02X, CC BY 4.0» con los enlaces al archivo y a la licencia.

Gemini, Remotion, HyperFrames y los recursos que uses en tu proyecto se rigen por sus propios términos y licencias. Revisa esos permisos antes de publicar un video y guarda las atribuciones en `FUENTES.md`.

## Quick start in English

1. [Download VIDGEMSKILL.md](https://github.com/MarcoAF02X/VIDGEMSKILL/blob/main/VIDGEMSKILL.md) using the download button next to **Raw**. Attach it in Gemini or paste the Markdown into the conversation.
2. Tell Gemini to follow it. Give it a topic, desired length, tone and any extra context. Add your own screenshots or screen recordings for a walkthrough. To request English narration, add `EXTRAS: Use English narration`.
3. Rendering requires a code-enabled session with the tools listed above. The intended outputs are a vertical MP4 and its editable source project.

Found a problem? Open an [issue](https://github.com/MarcoAF02X/VIDGEMSKILL/issues/new) in your language. Include the skill version, the prompt you can share, the timestamp, and what you expected to see.
