# Proposal

## Why

La columna «€/100 g prot.» sale «—» en todas las creatinas, así que no se pueden comparar entre tiendas y formatos. El tracker va a publicar el €/kg de la creatina en polvo en esa misma columna, que pasará a llamarse «Precio por cantidad», con la unidad dentro de cada celda. El generador exige encabezados exactos: si la hoja cambia antes que la web, la publicación falla y los precios se quedan congelados.

## What Changes

- El generador acepta el formato actual de la hoja y el nuevo, con «Precio por cantidad» y una décima columna «Tipo» que no se muestra (la usa `add-price-table-filters`).
- En móvil, la etiqueta de ese dato sale del encabezado de la hoja en lugar de estar fija en el CSS.
- El contenedor de la tabla se ensancha 80 px para que quepan las celdas nuevas.
- La metodología y `llms.txt` explican el €/kg de la creatina en polvo.

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

- `pricing-tracker-landing-page`: cambian los requisitos «Price table in served HTML» y «Methodology and provenance section».

## Impact

- `scripts/build_site.py`, sus pruebas, `index.html`, `llms.txt` y `README.md`.
- Debe estar publicado antes de desplegar el cambio del tracker (`openclaw-infra`).
- Parte del requisito de la tabla que modifica `sort-deals-first-and-mobile-cards`: hay que archivar aquel primero.
