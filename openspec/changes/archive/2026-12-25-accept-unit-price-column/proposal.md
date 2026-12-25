# Proposal

## Why

La columna «€/100 g prot.» sale «—» en todas las creatinas, así que no se pueden comparar entre tiendas y formatos. El tracker va a publicar el €/kg de la creatina en polvo en esa misma columna, que pasará a llamarse «Precio por cantidad», con la unidad dentro de cada celda. El generador exige encabezados exactos: si la hoja cambia antes que la web, la publicación falla y los precios se quedan congelados.

## What Changes

- El generador lee el formato nuevo de la hoja, con «Precio por cantidad» y una décima columna «Tipo» que no se muestra (la usa `add-price-table-filters`).
- En móvil, la etiqueta de ese dato pasa a «Precio por cantidad».
- Durante el cambio, el generador aceptó también el formato anterior.
- El contenedor de la tabla se ensancha 80 px para que quepan las celdas nuevas.
- La metodología y `llms.txt` explican el €/kg de la creatina en polvo.

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

- `pricing-tracker-landing-page`: cambian los requisitos «Price table in served HTML» y «Methodology and provenance section».

## Impact

- `scripts/build_site.py`, sus pruebas, `index.html`, `llms.txt` y `README.md`.
- Se publicó antes de desplegar el cambio del tracker (`openclaw-infra`).
- Parte del requisito de la tabla que modifica `sort-deals-first-and-mobile-cards`: hay que archivar aquel primero.
