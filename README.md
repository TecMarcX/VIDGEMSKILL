# VIDGEMSKILL 1.0.2 · VIDGEM PRO 1.0.0

**De una frase a una escena que se entiende al verla.** Creé VIDGEMSKILL para dirigir videos verticales con un asistente que pueda ejecutar código y renderizar. La comparto para que cualquiera pueda usarla, adaptarla y aprender de ella. Si prefieres preparar el encargo desde una app, VIDGEM PRO organiza los perfiles, los prompts, las escenas y el historial.

[Descargar la beta](https://github.com/TecMarcX/VIDGEMSKILL/releases/tag/v1.0.0) · [Guía de Windows](WINDOWS.md) · [Modelos y sonidos](assets/README.md) · [Cambios y pruebas](CAMBIOS.md)

| Elige tu punto de partida | Qué contiene |
| --- | --- |
| [**VIDGEMSKILL.md**](https://github.com/TecMarcX/VIDGEMSKILL/releases/download/v1.0.0/VIDGEMSKILL.md) | El archivo completo de **5.000.000 bytes**. Incluye instrucciones, código, ejemplos y 65 recursos que pueden extraerse sin conexión. |
| [**Android 1.0.0**](https://github.com/TecMarcX/VIDGEMSKILL/releases/download/v1.0.0/VIDGEM-PRO-1.0.0.apk) | APK firmado para Android 10 o posterior. Incluye la guía y prepara ambos archivos en Descargas. |
| [**Windows 1.0.0 x64**](https://github.com/TecMarcX/VIDGEMSKILL/releases/download/v1.0.0/VIDGEM-PRO-1.0.0-Windows-x64.exe) | Aplicación portátil en Rust para Windows 10 y 11. Arrastra el archivo al chat de tu perfil. |
| [**Paquete de recursos**](https://github.com/TecMarcX/VIDGEMSKILL/releases/download/v1.0.0/VIDGEMSKILL-v1.0.0-Activos.zip) | El mismo MD, la vista de lectura, los modelos, las texturas, los efectos de sonido, las fuentes del taller y las utilidades. |

Los cuatro archivos son gratuitos. La skill se puede usar sin instalar las aplicaciones. Gemini y los demás servicios externos tienen sus propias condiciones, límites y posibles costes.

**La guía se actualiza por separado.** En los activos de la beta `v1.0.0`, el MD y el ZIP contienen la guía **1.0.2**. Los instaladores originales incluyen la **1.0.0** para trabajar sin conexión. En Android pulsa **Actualizar MD** con conexión o descarga directamente el MD de arriba. En Windows puedes adjuntar esa misma descarga. Comprueba `VIDGEMSKILL 1.0.2` al principio del archivo. El código fuente que GitHub genera desde la etiqueta corresponde a la edición inicial.

En la [revisión 1.0.2](QA-RIGS.md) se probó el cierre del montaje, el contacto entre piezas, el agarre de la lupa y la sincronía con la voz. «Helium» y «Neon» identifican simulaciones de lectura en esas pruebas. Los MP4 de diagnóstico se procesaron en local.

## Tu primer video

1. **Descarga y adjunta un solo archivo.** Usa el MD si tu sesión permite abrirlo y procesarlo como archivo. Si el chat lo recorta o solo admite texto, descarga [LECTURA.txt](https://raw.githubusercontent.com/TecMarcX/VIDGEMSKILL/main/assets/LECTURA.txt) y adjúntalo en su lugar.
2. **Da un encargo específico.** Indica el tema, la duración, el estilo y cualquier restricción. Por ejemplo, prueba este encargo.

   > Explica en 30 segundos por qué se empaña una ventana. Usa 2.5D y una voz tranquila. Cuando digas «vapor», muestra el aire húmedo junto al cristal. Cuando digas «gotas», acerca la cámara y deja que se formen. Al final, un dedo dibuja un camino en el vidrio. Sin música ni marca de agua.

3. **Comprueba la lectura.** Pide al modelo que identifique el cierre del documento y explique qué aparecerá al oír «gotas». Si solo recibió un fragmento, recupera la guía antes de continuar. Una frase de confirmación por sí sola no demuestra que haya leído el archivo.
4. **Revisa el resultado.** En una sesión con herramientas de ejecución y renderizado, el flujo completo prepara el HTML de publicación, el MP4 y la portada vertical. Comprueba la voz, los primeros fotogramas de cada acción y la legibilidad de los textos antes de publicar.

`LECTURA.txt` conserva las reglas y el código. Sustituye los datos binarios por el nombre, el tamaño y la huella de cada recurso. Si el modelo necesita utilizar uno de ellos, facilita ese archivo desde el ZIP. El tamaño de los adjuntos y la capacidad de contexto son límites diferentes. El modelo y las herramientas disponibles determinan cuánto puede procesarse en cada sesión.

## Cómo se anima una explicación

El modo inicial usa **2.5D a 60 fps**. Cada plano identifica qué se mueve, qué lo impulsa y qué cambia en consecuencia. La guía incluye 64 familias de rigs, conjuntos de piezas y controles que permiten animar desde una mano hasta una válvula o una red de datos. La actuación exagera el esfuerzo y la reacción según el tema. El encuadre puede quedarse quieto y la acción debe seguir entendiéndose.

> Un video sobre qué carajo es GitHub. 90 s a más. Chill, lisuriento y cuestionador. Marca TecMarcX.

Al crear una rama, dos punteros señalan el mismo commit. Al confirmar una edición avanza el puntero de la rama de trabajo. Se abre una propuesta, el equipo revisa la línea y la rama base incorpora el cambio al integrar. La duración apunta a cerrar cerca de 90 s. Si hace falta explicar la resolución del conflicto, el video se extiende lo justo para entenderla. La misma lógica rige para «60 s a más» o cualquier otro mínimo.

| Pedido | Cómo se trata |
| --- | --- |
| «Busca fotos reales» o «guíate por la captura» | Las imágenes ayudan a estudiar formas y relaciones. Se dibuja o modela la acción por código. La guía excluye generar imágenes con Nano Banana y otros generadores. |
| «Combina esta foto con animación encima» | La foto autorizada aparece solo en la zona y el tiempo pedidos. Se ancla el mecanismo animado a la foto y se verifica su acción por separado. |
| «Explica ChatGPT» en un encargo de video | Se contrasta el distintivo con fuentes oficiales. Sin una referencia verificable se muestra cómo funciona el producto y se omite el logo. |
| «Solo la pinza en 3D» | Se usa volumen en la pieza indicada y capas en el resto, con un reloj común de 45 fps. |

La guía pide investigar con la red disponible y permitida. Cuando falta acceso, continúa con fuentes locales sin pedir credenciales. Un archivo de instrucciones no puede habilitar la navegación ni instalar capacidades en el modelo. Consulta el [ensayo de lectura con ejemplos](QA-RIGS.md).

## Qué controla la skill

[![Vera en Blender, detalle de la mano que sostiene la lupa y vistas de la articulación del cabello](assets/vistas/Vera.jpg)](assets/README.md)

En este ejemplo, el giro de Vera pone a prueba el cabello, el cuello y el agarre de la lupa. [Explora los modelos y sus movimientos](assets/README.md) para probar otras acciones.

| En el guion | En la imagen y el sonido |
| --- | --- |
| Una palabra que cambia el sentido | Ancla la primera aparición reconocible a la grabación. La entrada previa puede preparar cámara o luz sin anticipar el dato. Revisa la sincronía en el montaje y en el MP4. |
| Una palabra larga bajo la lupa | Mide la palabra completa, ajusta el aumento y coteja la zona original con la ampliación. Si se repite, sigue la aparición que se oye. |
| Un personaje que camina, se sienta o usa una herramienta | Comprueba altura, apoyos, manos, agarre, continuidad del cuello y recorrido del cabello en cada pose. |
| Un cambio de escenario | Conserva la dirección de movimiento y la relación entre causa y resultado. Una calle, un mapa o una figura geométrica necesitan una función en la historia. |
| Un material o un gesto | Elige luz, normal, rugosidad, sombras y reflejos según el plano. Sincroniza el efecto de sonido con la parte audible de la acción. |
| Una historia con diálogo | MARCX STORY ENGINE coordina réplica, mirada, gesto, reacción y cambios de plano. |

El 2D puro usa 30 fps y el 2.5D usa 60. En MID o 3D, todo el montaje comparte un reloj de 45 fps. La guía conserva los ejemplos de Sculta y distingue las reglas comunes de las que dependen de la técnica. Los ejemplos son referencias condicionales. El tema y las instrucciones del usuario deciden qué entra en la escena.

## VIDGEM PRO en Android

- **Para actualizar**, instala el APK firmado sobre la instalación oficial anterior. La numeración visible comienza en 1.0.0 y el código interno sube a 37. Conserva la aplicación instalada para mantener sus datos. Android pide confirmación antes de instalar.
- **Para organizar cuentas**, abre **Cuentas**, comprueba el orden de Google y confirma las posiciones que utilizas. Hay hasta diez por navegador y cinco perfiles por página. Se respeta el navegador predeterminado de Android cuando es compatible y cualquier elección explícita del usuario.
- **Si un perfil repite una cuenta**, la app vuelve al perfil original cuando puede identificar la coincidencia. Cierra la pestaña repetida y deja la posición disponible en **Elegir cuenta**. Puedes tocar el número activo o entrar en **⋮ → Cambiar cuenta** y elegir otra. Si el navegador está completo, usa otro compatible.
- **Para llevar la guía al chat**, pulsa **Actualizar MD**. Busca `VIDGEMSKILL.md` y `LECTURA.txt` en `Descargas/VIDGEMSKILL`. Si no se puede verificar GitHub, comprueba el aviso de copia local. Los APK de actualización usan `Descargas/VIDGEMSKILL PRO`.
- **Para escribir y guardar**, usa **Tema rápido**, **Prompt** u **Orquestar escenas**. La × conserva los campos. La papelera del generador pide confirmación y mantiene el historial. Eliminar el perfil es una operación distinta.

## Cuentas y privacidad

La app usa las posiciones que confirmas y, en Android, la información que el navegador facilita al interactuar con la barra. Una posición de Google puede cambiar si cierras sesiones. **Comprueba el avatar antes de enviar o publicar.** La app no puede enumerar las sesiones privadas del navegador ni garantizar que detectará la misma dirección de correo en todas las pestañas.

Los borradores y el historial son locales. Android y Windows se administran por separado. Las funciones opcionales con API pueden enviar el tema, las instrucciones y el contexto reciente al proveedor. Las consultas de actualización se realizan en GitHub. Quitar un perfil o borrar el ejecutable no cierra las sesiones abiertas en un navegador. Revisa las [carpetas y sesiones de Windows](WINDOWS.md) si usas un equipo compartido.

## Autoría, uso y soporte

**TecMarcX** comparte VIDGEMSKILL, sus ejemplos y recursos originales bajo [Creative Commons Atribución 4.0](LICENSE). Puedes utilizarlos, adaptarlos y compartirlos dando crédito e indicando los cambios. Una atribución de ejemplo es «Basado en VIDGEMSKILL de TecMarcX, CC BY 4.0, con adaptaciones propias».

Las aplicaciones oficiales firmadas se pueden instalar y usar gratuitamente conforme a la [licencia de VIDGEM PRO](Licencia-VIDGEM-PRO.txt). Su código e interfaz originales tienen condiciones propias. Las marcas y dependencias pertenecen a sus respectivos titulares.

Consulta las [sumas SHA-256](assets/SHA256SUMS.txt) o [informa de un problema](https://github.com/TecMarcX/VIDGEMSKILL/issues/new). Incluye la plataforma, los pasos y el resultado esperado. Oculta correos, claves y datos de sesión en las capturas.

[GitHub de TecMarcX](https://github.com/TecMarcX) · [LinkedIn](https://www.linkedin.com/in/marco-antonio-abanto-flores-27437b43b/)
