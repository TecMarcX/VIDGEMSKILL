# VIDGEM PRO 1.5.0 para Windows

Esta edición portátil de TecMarcX está escrita en Rust e incluye VIDGEMSKILL v0.0.11. Funciona en Windows 10 y 11 de 64 bits (x64) con un controlador gráfico compatible con OpenGL y un navegador actualizado. No requiere instalar Rust, Java ni un emulador.

## Primer video

1. Descarga el ejecutable desde la [publicación v0.0.11](https://github.com/TecMarcX/VIDGEMSKILL/releases/tag/v0.0.11). Comprueba el nombre y el SHA-256 de la descarga. La firma del autor usa su certificado autofirmado. Windows puede mostrar «Editor desconocido».
2. Abre el archivo con tu usuario habitual de Windows. En **Perfiles**, elige Gemini o Antigravity. Usa **Iniciar sesión en Google** si lo necesitas. La primera sesión del navegador es la cuenta 1. Revisa el avatar que aparece en la web.
3. En **Tema rápido**, escribe una idea, ajusta la duración, el tono, la marca y el 3D. Para dirigir cada plano, entra en **Prompt → Orquestar escenas**. Puedes ordenar hasta 24 piezas y asignar tres personajes. Activa **Usar orquestación** para incluirlas.
4. Elige **Copiar prompt y abrir Gemini** y pega el texto con **Ctrl+V** en el chat que quieras. La barra flotante queda sobre el navegador. Si ya tienes el chat abierto, puedes usar **Solo copiar** y el botón de barra flotante.
5. Mantén pulsado **Arrastrar MD** y suéltalo en el cuadro de mensaje de Gemini. Comprueba que aparezca el archivo completo antes de enviar. Si el chat no acepta el gesto, haz clic en el botón para abrir la carpeta y usa el selector de archivos del chat.

La aplicación prepara la ficha y el archivo. La web decide si acepta el adjunto. El usuario controla el envío, la cuenta activa y la publicación de los videos. La generación del MP4 requiere una sesión de Gemini que permita ejecutar la skill.

## Datos, perfiles y actualizaciones

- **Ctrl+S** guarda el borrador. La **×** cierra el editor y conserva lo escrito. La papelera del perfil pide confirmación y vacía los campos de la cuenta activa, incluidos sus temas y escenas. Mantiene el perfil, el historial y las demás cuentas. **Eliminar perfil** es una acción distinta.
- Antigravity copia como máximo cinco nombres y números de Gemini en la primera visita confirmada. Los borradores y el historial de cada servicio son independientes. Si cambia el orden de sesiones del navegador, corrige el número desde el lápiz del perfil.
- YouTube permite abrir el canal, cambiarlo o acceder a la subida de videos. Para separar sesiones de TikTok, añade hasta ocho espacios en la pestaña correspondiente. Windows usa Edge o Chrome con una carpeta distinta por espacio. Sin un espacio seleccionado se abre el navegador predeterminado.
- Los datos se guardan en la carpeta local del usuario, en `%LOCALAPPDATA%\TecMarcX\VIDGEM PRO`. Los borradores y el historial se guardan localmente y no se sincronizan con Android. Las claves opcionales se cifran mediante DPAPI. La generación con API comparte la idea, los ajustes, los textos de escenas y títulos recientes con Google. La preescucha solicita muestras a Google.
- El MD integrado queda disponible sin conexión. Se guarda en `Descargas\VIDGEMSKILL\VIDGEMSKILL.md`. Si ya hay otro documento en esa ruta se conserva y la barra puede usar la copia privada. Un clic en **Arrastrar MD** abre la carpeta utilizada.
- La aplicación consulta las actualizaciones al arrancar, con un intervalo de 12 horas después de cada consulta correcta. **Ajustes** permite comprobarlas manualmente. Las versiones posteriores se descargan en `Descargas\VIDGEMSKILL PRO`. El cliente valida el manifiesto firmado, la versión, el tamaño y el SHA-256. La instalación requiere confirmación y permiso para escribir en la carpeta del programa.
- **Créditos → Dar un café** desbloquea los nueve temas sin obligación de donar. Las licencias y atribuciones están en **Créditos**.

La aplicación se distribuye bajo la [licencia privada de TecMarcX](Licencia-VIDGEM-PRO.txt). [VIDGEMSKILL.md](VIDGEMSKILL.md) se comparte bajo [CC BY 4.0](LICENSE).
