# Proposal

## Why

La página promete encontrar buenos precios, pero los esconde. El 2026-12-25 los tres productos en su mínimo registrado ocupaban las filas 31, 32 y 40 de 42, porque la tabla iba por tienda. Además, a 375 px la columna «Precio actual» quedaba fuera de la pantalla: había que desplazar la tabla en horizontal para ver un precio.

## What Changes

- La tabla se ordena por valoración: primero los mínimos registrados, al final los no disponibles. La hoja no cambia.
- Por debajo de 768 px cada producto se muestra como una tarjeta, con el nombre, el precio y la valoración a la vista y sin scroll horizontal.
- La leyenda explica el orden.

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

- `pricing-tracker-landing-page`: cambia el orden y la presentación móvil del requisito «Price table in served HTML».

## Impact

- `scripts/build_site.py`, sus pruebas, los estilos y la leyenda de `index.html`, y `README.md`.
- Sin JavaScript, dependencias ni peticiones nuevas.
- Este change modifica un requisito añadido por `render-price-table-as-html`: hay que archivar aquel primero.
