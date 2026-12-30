# Procedencia de la cartografía de VIDGEMSKILL 1.1.0

## Mundo

[Países a 1:10 millones de Natural Earth](https://www.naturalearthdata.com/downloads/10m-cultural-vectors/10m-admin-0-countries/) y [lagos de la misma serie](https://www.naturalearthdata.com/downloads/10m-physical-vectors/10m-lakes/). Datos de [dominio público](https://www.naturalearthdata.com/about/terms-of-use/). La referencia política representa una convención cartográfica de Natural Earth. Los límites disputados necesitan tratamiento editorial específico.

- [Admin 0 Countries v5.1.2](https://github.com/nvkelso/natural-earth-vector/blob/v5.1.2/geojson/ne_10m_admin_0_countries.geojson) aporta 258 entidades de origen. Se conserva ADM0_A3 como ID y NAME_ES o ADMIN como nombre.
- [Lagos](https://github.com/nvkelso/natural-earth-vector/blob/v5.1.2/geojson/ne_10m_lakes.geojson) aporta 46 geometrías seleccionadas con scalerank menor o igual a dos o nombre Titicaca. La selección sirve para orientación mundial.

`mundo.json` utiliza TopoJSON, anillos exteriores en sentido horario para d3-geo y una cuadrícula de 1 000 001 posiciones por eje. La escala de origen 1:10 millones no equivale a resolución de diez metros.

## Lima, Callao y Huaral

[Provincias del Perú](https://github.com/josedaniel-cb/limites-peru-geojson/blob/3a6785ba145250c645cd8080d1c59833d40e9273/LIM_PROVINCIAL_PERU.json) a partir de INEI vía GeoGPSPerú, colección de José Daniel c.b. Se seleccionan las once provincias con CCDD 07 o 15. Se conservan los códigos de cuatro dígitos con ceros iniciales y la atribución original [MIT](LICENSE-MIT.txt).

[Capitales de provincia](https://github.com/juaneladio/peru-geojson/blob/3213eeb1bbe537f88dead45a2aadaa276fa9451d/peru_capital_provincia.geojson) del catálogo de Juan Eladio, con fuente IDEP de 2016. Se seleccionan LIMA CERCADO, CALLAO y HUARAL. El archivo combinado `lima.json` se distribuye como fuente editable bajo [Mozilla Public License 2.0](LICENSE-MPL-2.0.txt), con los avisos MIT de los límites y el reconocimiento de Natural Earth para la isla de contexto. Se puede obtener directamente el [archivo fuente](https://github.com/TecMarcX/VIDGEMSKILL/blob/v1.1.0/assets/geo/lima.json).

Se normalizaron nombres y orientación de anillos. Se creó una topología a 10 000 001 posiciones por eje. La cadena de 1 296 coordenadas del borde del Pacífico en Huaral procede del límite exterior provincial cotejado con el litoral. La topología reutiliza sus arcos. El contorno insular de contexto al oeste de Callao se tomó de la geometría de Perú en Natural Earth. No describe muelles, islotes pequeños, rutas, fondos marinos ni predios.

Todas las posiciones están en grados geográficos WGS84, longitud antes de latitud. El recorte local se centra en la costa. Las fronteras completas pueden sobrepasar el marco de esa vista. Para un hecho concreto hay que consultar una fuente de la fecha y escala adecuadas. Estas capas no certifican deslindes ni permiten navegación marítima.

## Identificación de los originales usados

| Archivo de origen | SHA-256 antes de convertir |
| --- | --- |
| ne_10m_admin_0_countries.geojson | `239eec57ac17f100a11e2536cffc56752c318b50ae765b0918ff7aab4ce8f255` |
| ne_10m_lakes.geojson | `2d036f53dedec578001c5c30c2959ee7d4eebc1306900fa4367c49929ec8f2d9` |
| LIM_PROVINCIAL_PERU.json | `9152da1a64d5f9b42a16f246337dc514c64b4fe66eb6c25df450659c47955de8` |
| peru_capital_provincia.geojson | `798e4c6a6ad15a9c545220b7945732349a29d4854d1c17e5cb1c007ac91d6999` |
