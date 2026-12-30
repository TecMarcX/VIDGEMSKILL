# VIDGEM PRO para Windows · 1.1.0

[Descarga el EXE x64](https://github.com/TecMarcX/VIDGEMSKILL/releases/download/v1.1.0/VIDGEM-PRO-1.1.0-Windows-x64.exe) · [Sumas SHA-256](assets/SHA256SUMS.txt) · [Guía principal](README.md)

La aplicación portátil está escrita en Rust. Necesitas Windows 10 u 11 de 64 bits, un controlador gráfico con OpenGL y un navegador actualizado. Puedes abrirla con tu usuario habitual. El manifiesto usa `asInvoker` y la aplicación no solicita elevación de administrador.

El EXE 1.1.0 incluye [VIDGEMSKILL.md 1.1.0](https://github.com/TecMarcX/VIDGEMSKILL/releases/download/v1.1.0/VIDGEMSKILL.md) y acepta documentos de hasta **10.000.000 de bytes**, incluido el sello. La guía del lanzamiento pesa 7.487.207 bytes. Si el chat tiene un límite menor, elige [LECTURA.txt](assets/LECTURA.txt) y conserva el ZIP para consultar los recursos.

## Primera apertura o cambio de versión

1. Si ya usas VIDGEM PRO, cierra la versión anterior y descarga el EXE 1.1.0. La beta 1.0.0 solo puede aceptar guías de hasta 5 MB. Conserva los datos de tu perfil al cambiar el ejecutable.
2. Guarda el EXE en una carpeta de tu usuario. Puedes comparar el resultado de este comando de PowerShell con el publicado para el EXE.

   ```powershell
   Get-FileHash -Algorithm SHA256 .\VIDGEM-PRO-1.1.0-Windows-x64.exe
   ```

3. Comprueba el origen de la descarga y la huella. El certificado del autor es autofirmado y Windows puede mostrar «Editor desconocido». Si el archivo no coincide, descártalo y vuelve a obtenerlo desde esta publicación.
4. Abre el EXE y comprueba los perfiles. Durante la primera migración de datos anteriores, la app conserva una copia local de `studio.json` como `studio.pre-beta-1.0.0.json`. Mantén esa copia hasta comprobar tus datos.

## Del perfil al chat

1. En **Perfiles**, elige Gemini o Antigravity. Comprueba el avatar y la posición de la cuenta en la web. Si cambias de sesión, el orden puede variar.
2. Escribe el tema y la duración en **Tema rápido**. Usa **Prompt** para los ajustes de voz y estilo, u **Orquestar escenas** para ordenar acciones, pausas y personajes.
3. Guarda con **Ctrl+S**. La **×** conserva el borrador. La papelera del generador pide confirmación y limpia los campos de ese perfil. Conserva la cuenta y el historial.
4. Copia el prompt, abre el chat de la cuenta elegida y pega con **Ctrl+V**. Si tienes el chat delante, puedes usar la **barra flotante**.
5. En el selector inferior izquierdo, elige **MD** para la guía completa o **Lectura** para las instrucciones sin los recursos binarios. Arrastra el botón al mensaje. Si el chat no admite el gesto, haz clic en el botón para abrir la carpeta y adjunta el archivo desde el selector de la web. **Comprueba el adjunto antes de enviar.**

La app prepara el encargo. Tú controlas el envío a Gemini y la publicación de los videos. La generación del MP4 depende de que tu sesión permita ejecutar y renderizar el proyecto.

## Cómo se separan las cuentas

| Situación | Qué ocurre |
| --- | --- |
| Quieres usar las sesiones que ya tienes | El grupo 1 permite el navegador predeterminado de Windows. Comparte sus sesiones habituales. |
| Quieres separar el trabajo del navegador habitual | Selecciona Edge, Chrome o Chrome Beta en el grupo. La app necesita el navegador elegido y abre su propia carpeta de datos para ese grupo y navegador. Si falla, revisa la instalación antes de continuar. |
| Has ocupado las diez posiciones | **Añadir perfil** propone una posición libre y, al completar el grupo, el siguiente. La pantalla muestra cinco perfiles por página. |
| Repites una posición o el mismo alias dentro del servicio | Vuelve al original o corrige el dato en el formulario. Evita crear otra ficha con la misma cuenta. Un alias es local y opcional. Usa un apodo sin contraseñas ni datos sensibles. |
| Abres Antigravity por primera vez | Puedes importar hasta cinco perfiles. Mantiene sus propios borradores e historial. |
| Quieres publicar | YouTube usa el navegador. Los espacios de TikTok usan carpetas separadas con Edge o Chrome. Comprueba el canal y la cuenta antes de subir contenido. |

## Datos locales y privacidad

El directorio principal es `%LOCALAPPDATA%\TecMarcX\VIDGEM PRO`. Usa el Explorador de archivos para abrirlo.

| Ubicación | Contenido |
| --- | --- |
| `studio.json` y su copia de migración | Ajustes, perfiles, borradores e historial. Las claves opcionales se cifran para el usuario de Windows mediante DPAPI. No compartas estos archivos. |
| `Espacios\Grupo-…` y `TikTok\space-…` | Carpetas de navegador de los grupos separados. Pueden contener sesiones. |
| `Descargas\VIDGEMSKILL` | `VIDGEMSKILL.md` y `LECTURA.txt`. Si ya existe un archivo ajeno, la app puede usar su copia privada. El botón de arrastre abre la ubicación que está usando. |
| `Descargas\VIDGEMSKILL PRO` | Descargas de actualizaciones verificadas. |

**En un equipo compartido**, cierra sesión en los sitios desde el navegador correspondiente. Para retirar los datos locales, guarda antes los borradores que necesites, sal de la app, cierra los navegadores de esos grupos y retira las carpetas propias de VIDGEM que ya no uses. Borrar solo el EXE deja los datos locales. Las sesiones del navegador predeterminado y los datos de los servicios web se administran por separado.

La guía integrada se puede usar sin conexión. La app comprueba actualizaciones en GitHub al iniciar cuando corresponde. También puedes buscarlas en **Ajustes**. Verifica el manifiesto firmado, el hash y la firma del editor antes de ofrecer una nueva descarga. El cambio de ejecutable es manual. Las funciones de generación con API y las muestras de voz usan servicios externos si las solicitas.

[Licencia de la aplicación](Licencia-VIDGEM-PRO.txt) · [Licencia de la guía](LICENSE) · [Registro de pruebas](CAMBIOS.md)
