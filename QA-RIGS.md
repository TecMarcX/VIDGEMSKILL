# Pruebas de VIDGEMSKILL 1.0.1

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

## Pruebas locales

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
