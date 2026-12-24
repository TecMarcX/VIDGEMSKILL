# VIDGEMSKILL v0.0.11 · VIDGEM PRO 1.5.0

## VIDGEM PRO 1.6.1

- Al entrar, Gemini y Antigravity crean los perfiles 1 a 5 por defecto, sin tener que agregarlos uno por uno. El sexto aparece en la página siguiente y en la tanda de abajo. Si después se borra uno de esos cinco, no se vuelve a crear solo.
- Se corrigió el cierre al abrir la app. Android rechazaba `MainActivity.refresh()` por un registro mal usado al dibujar las páginas de perfiles.
- Se corrigió el regreso de la tanda de perfiles 6 en adelante a la tanda 1–5. Al pintar los colores de la barra, se perdía el número de tanda, la flecha hacia arriba quedaba desactivada y no volvía. Vale igual para Gemini y Antigravity.
- Se corrigió el cierre al abrir un usuario, al entrar a un perfil y al agregar. Al elegir un perfil en la barra, Android recibía un número en lugar del Intent y rechazaba la clase. También se devolvieron los colores de la barra inferior y de los números de página, que habían quedado transparentes.

- En **Todos los perfiles**, tanto en Gemini como en Antigravity, se muestran cinco perfiles por página. Las flechas izquierda y derecha cambian de página, y también se puede tocar el número de página. En la primera página, la flecha izquierda no salta a la última.
- Dentro de Gemini y de Antigravity, la barra inferior sigue mostrando cinco perfiles. Abajo a la derecha hay una flecha hacia arriba y otra hacia abajo. La flecha hacia abajo muestra la siguiente tanda, solo con los perfiles que ya existen, y la flecha hacia arriba vuelve a la tanda anterior.
- No se agregó ningún aviso que obligue a iniciar sesión en Google. El botón que ya estaba dentro de **Editar perfil** se mantiene.
- La versión de Android es 1.6.1, con código interno 28 y la misma firma. El archivo de la release v0.0.11 se llama `VIDGEM-PRO-1.6.1.apk`.
- La edición de Windows no cambia en esta publicación.


[Cambios desde la última publicación v0.0.9](https://github.com/TecMarcX/VIDGEMSKILL/compare/v0.0.9...v0.0.11) · [Guía de uso](https://github.com/TecMarcX/VIDGEMSKILL/releases/download/v0.0.11/README.md)

## Qué descargar

| Archivo | Para qué sirve |
| --- | --- |
| [VIDGEMSKILL.md](https://github.com/TecMarcX/VIDGEMSKILL/releases/download/v0.0.11/VIDGEMSKILL.md) | Adjunta este archivo en Gemini junto con tu encargo. Es la guía completa. |
| [VIDGEM-PRO-1.6.1.apk](https://github.com/TecMarcX/VIDGEMSKILL/releases/download/v0.0.11/VIDGEM-PRO-1.6.1.apk) | Instala o actualiza la app de Android 10 o posterior. Incluye la misma guía. |
| [README.md](https://github.com/TecMarcX/VIDGEMSKILL/releases/download/v0.0.11/README.md) | Consulta cómo preparar una ficha, elegir voces, adjuntar la guía y actualizar la app. |
| CAMBIOS.md | Este resumen de cambios, pruebas y huellas de los archivos. |

## Dirección de vídeo

- **Lectura más rápida.** Una ruta inicial separa encargo, planificación, reloj, construcción y comprobación. La base compartida se consulta una vez. El cuadro de diferencias conserva proyección, contactos y cadencia por técnica.
- **Modelos condicionales.** Un mapa, una avenida, un auto o un globo requieren una razón en el guion. Las referencias especializadas, los ensayos y las regresiones se agrupan al final para evitar que se interpreten como pedidos.
- **Personajes.** Se acorta el cuello visible de los modelos de ejemplo, se distingue la clavícula de la altura del cuello y se refina la silueta. Cada variante conserva sus proporciones en los giros. La marcha incluye transferencia de peso, anclaje del pie, recepción y frenado. Si no hace falta caminar, puede bastar un gesto o un cambio de plano.
- **Voz y movimiento.** Cada frase puede generar varias acciones, reacciones, gráficos y cambios de escenario. Las mismas claves permiten contrastar el plan con la voz y el vídeo decodificado. Se revisan el orden, los huecos y el desfase a 60 fps en 2.5D sin 3D y 45 fps si hay 3D real.
- **Lupa.** La lente calcula su radio con toda la palabra y el movimiento previsto. El primer y el último carácter tienen que ser legibles desde el comienzo. Se incorpora el caso «esquizofrenia».
- **Render.** Se amplían las referencias de Remotion, HyperFrames, Three.js y medición de texto. Se planifica la calidad con el límite real de cada canal. Los 80 MB son orientativos.
- **Reglas revisadas.** La marca activa mantiene el 8 % salvo indicación distinta. Se separan permisos visuales, investigación de hechos y documentación técnica. La verificación del MP4 ocurre tras exportar el candidato.

## VIDGEM PRO para Android

1. Instala sobre la versión oficial anterior sin desinstalar. El paquete sigue siendo `com.techmarx.perfiles.studio`. El código Android 26 permite actualizar desde la antigua 1.8.2 (24) o desde la compilación intermedia 25. La numeración de los instaladores anteriores está en el README.
2. En **Añadir perfil** o **Editar perfil** puedes iniciar sesión en Google. Se quitaron los accesos independientes a Markdown, añadir cuenta y TikTok de la pantalla de cuentas. La barra del perfil conserva YouTube y el acceso inferior a perfiles, sin icono duplicado arriba.
3. **Actualizar MD** guarda la guía en `Descargas/VIDGEMSKILL/`. El envío a Gemini continúa siendo manual.
4. **Actualizar app** comprueba la versión sin esperar a la consulta automática. La app verifica el APK antes de reemplazar su propia descarga en `Descargas/VIDGEMSKILL PRO/`. El permiso `REQUEST_INSTALL_PACKAGES` permite solicitar la instalación. Android pide confirmación.

## Control de calidad

- El Markdown pasa de 449 399 a 472 094 bytes (+5,05 %). Conserva los 13 pilares, 38 controles y 52 casos de entrada. Contiene 64 tablas y 35 bloques de código y ejemplos.
- Se conservaron 30 de los 32 bloques anteriores sin modificaciones. Se ajustó la geometría del cuello y se reemplazó el balanceo del pie de apoyo por una trayectoria entre huellas. Se añadieron las comprobaciones de apoyos, ajuste de lente y cobertura de la frase.
- Pruebas de regresión locales con Python, FFmpeg, FFprobe, Sculta y herramientas Android. Las muestras sintéticas verifican señales específicas. Cada vídeo generado necesita su propia revisión.
- Se verifican paquete, certificado y contenido del APK. El archivo de licencia y los recursos de autoría se conservan. El instalador no contiene la clave privada.

## SHA-256

| Archivo o certificado | Huella |
| --- | --- |
| VIDGEMSKILL.md | `932f4118e1e76ed16c2e74ce350591100cb34c4891ad633631d7dfe84457c190` |
| VIDGEM-PRO-1.6.1.apk | `e3e67dd1c2ca3909d7e54539a2acdb17cb0609edeabe17b1e40c7ae5716081ff` |
| README.md | `8153f0cc20d2fac745872e4575b1b1d3faa3cf1bc708a68cc9adc5008514a668` |
| Certificado de firma de TecMarcX | `0e3cb0ed109d9e446e0a238de16d454b6509d6115fb7e38f3b2e728df4da9d8f` |

La guía se comparte bajo [CC BY 4.0](https://github.com/TecMarcX/VIDGEMSKILL/blob/v0.0.11/LICENSE). La app mantiene la [licencia privada de TecMarcX](https://github.com/TecMarcX/VIDGEMSKILL/blob/v0.0.11/Licencia-VIDGEM-PRO.txt).
