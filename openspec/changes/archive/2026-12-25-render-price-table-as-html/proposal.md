# Proposal

## Why

Los nombres de producto, los precios y los mínimos son el contenido más valioso de la página, pero no están en su HTML: viven en un iframe de Google Sheets. Google sirve ese documento con la cabecera `X-Robots-Tag: noindex, nofollow, nosnippet` (comprobado el 2026-12-25), así que los buscadores tienen orden expresa de no indexarlo. Búsquedas como «precio creatina Creapure HSN» no pueden encontrar esta página por su tabla, y un asistente de IA que la visite tampoco ve los precios.

## What Changes

- La tabla de precios pasa a ser una `<table>` HTML dentro de la página servida, con los mismos productos, columnas, colores y enlaces a las tiendas que la hoja.
- Un script lee la hoja publicada, la valida y genera la página. Una GitHub Action lo ejecuta varias veces al día, al cambiar `main` y a mano. La hoja sigue siendo la única fuente de datos y no se modifica.
- **BREAKING (despliegue):** GitHub Pages deja de publicar la rama `main` directamente y pasa a publicar lo que genera la Action. El propietario debe cambiar una opción en Settings → Pages.
- Si la hoja no se puede leer o no tiene la forma esperada, no se publica nada: sigue en línea la última versión válida, con su fecha de actualización visible, y la ejecución queda en error.
- Se eliminan el iframe y todo el código que calcula su altura. La página ya no hace peticiones a Google Sheets y la política de cookies deja de mencionarlo.
- La página, vista sin JavaScript, muestra la tabla completa.

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

- `pricing-tracker-landing-page`: el requisito del iframe se sustituye por una tabla HTML generada y se añade el de su generación y publicación. Se actualizan los requisitos que mencionaban el iframe o la ausencia de build.

## Impact

- `index.html`: marcadores donde se inserta la tabla, sin iframe ni script de medición, y un párrafo menos en la política de cookies.
- Nuevos: el script generador con sus pruebas y `.github/workflows/`.
- `README.md`: nuevo despliegue, vista previa local y qué hacer si falla una ejecución.
- Configuración del repositorio: origen de GitHub Pages. El ruleset `protect-main` no cambia, porque la Action no hace commits.
- Frescura: hoy cada visita ve la hoja al momento; después verá la última generación, con unas horas de retraso como máximo si las ejecuciones programadas funcionan.
- Sin coste, servidor, dependencias externas en el generador ni cookies nuevas.
- Resultado SEO no garantizado: se elimina el obstáculo principal, pero la página seguirá compitiendo con tiendas y comparadores con más autoridad.
