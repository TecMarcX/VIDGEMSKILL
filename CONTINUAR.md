# Para la siguiente IA · VIDGEMSKILL 1.1.3

Trabaja desde la última versión de `main`. Comprueba el sello de `VIDGEMSKILL.md`, su índice y las huellas de los binarios publicados. La lectura y los recursos están en el Markdown. Verifica la descarga completa y el límite de 10.000.000 de bytes. Revisa [las pruebas](QA-RIGS.md).

## Prueba de timing

Ejecuta `python3 -B tests/test_timing_112.py` y `node tests/actuar.mjs` en el repositorio. Verifica el primer cuadro al oír la señal, la identidad del gesto y la diferencia respecto del cuadro anterior. Si la voz ha cruzado una presentación antes del maestro, realinea la mezcla. Comprueba el corte en los PTS del MP4. Un aviso de retraso bloquea la aprobación aunque quede dentro del margen numérico. Las pruebas con datos de calibración no acreditan videos de terceros.

## Cómo repetir la revisión

1. Usa «Helium» y «Neon» como nombres de dos lecturas simuladas. En la primera resuelve la ficha y el primer final completo. En la segunda reconstruye la línea de tiempo, los PTS y el inventario de acciones. Distingue esas pruebas del material decodificado. Usa un adjunto por sesión. Si se trunca el adjunto, recupera el mismo MD completo con las herramientas de la sesión.
2. Prueba «Un vídeo sobre qué carajo es GitHub. 90 s a más. Chill, lisuriento y cuestionador. Marca TecMarcX». Repite con «60 s a más». Cada N es el mínimo y el primer objetivo. Cierra cerca de N sin apurar el habla ni rellenar. Para 90 pueden bastar 90 o 91. Solo extiende a 100, 110 o excepcionalmente un poco más si lo exige el tema. No impongas un rango, una cuota de planos ni un porcentaje. El remate de 0,35 s ya está dentro del total. Prueba también un tema diferente. El ensayo con Ingenuity usa MID y conserva 45 fps de principio a fin. Una prueba de duración sobre datos no implica producir un video largo.
3. Comprueba que entrega animación programada 2.5D a 60 fps por defecto. Exagera la acción del rig y su consecuencia. Congela la cámara de diagnóstico y oculta los efectos para verificar movimiento local. Mantén el estilo emergente, la lupa, los apoyos y el timing. Prueba 3D parcial a 45 fps y «sin Sculta». Revisa especialmente morfología y contacto hasta el último cuadro. Prueba `barre_enlaces_vg` en el medio y los extremos. En Vera usa la corrección de agarre en la copia que coincide con el SHA del modelo.
4. Verifica la tienda Mass, una marca tecnológica, una noticia y un mapa de la costa de Huaral. La red permitida es obligatoria para las referencias. Si puede autorizarse, solicita el permiso una vez. Sin red o ante denegación, sigue con fuentes disponibles. Por defecto, todo se reconstruye por código con nivel alto. Contrasta una cita, una negación, una generación interna con Nano Banana y diez imágenes expresamente proyectadas en un cine. Verifica también la orden de diez fotogramas y el recuento por unión de intervalos.
5. Ensaya el monólogo de SkyDive y una frase nueva con otra marca. Cruza cada idea con su viñeta en el video final. Prueba un cuadro en blanco, una identidad adelantada, una pausa expresiva y una toma estática bajo un zoom. Revisa el señalamiento, la tecla, la negativa y la primera demostración con y sin audio.
6. Si falla, registra pedido, entorno, primera divergencia, cuadro esperado y observado. Repara la causa y añade una regresión. Repite los cinco pases A–E sobre el mismo MP4. No declares una película aprobada sin verla y escucharla. Conserva las reglas útiles y los modelos existentes.

## Mantenimiento

La fuente distribuida es `VIDGEMSKILL.md`. Conserva UTF-8, LF, el máximo de 10.000.000 de bytes y los 67 recursos. Evita editar manualmente los bloques de datos. Si cambia código compartido, sincroniza los módulos externos e internos. Calcula el SHA-256 del cuerpo anterior a `VG_FIN_SKILL` y verifica el sello. Ejecuta `python3 -B assets/abrir.py VIDGEMSKILL.md salida-nueva`. Actualiza el índice y el ZIP. Renueva las sumas de comprobación después de todos los cambios.

Repite los comandos de [QA](QA-RIGS.md) desde el repositorio actualizado. Usa `python3 -B tests/empaquetar.py` para regenerar el ZIP y las sumas con los nuevos archivos ya registrados en Git. Mantén las pruebas de calibración separadas de la publicación. Conserva el historial de las versiones anteriores y comprueba cada descarga.
