# Proposal

## Why

La tabla mezcla 42 productos de tipos distintos. Quien busca solo creatina, o compra siempre en la misma tienda, tiene que recorrerla entera; en móvil son 42 tarjetas seguidas.

## What Changes

- Encima de la tabla hay tres filtros combinables: tipo (proteína, creatina, otros), tienda y «Solo chollos».
- Se ve cuántos productos quedan y se pueden quitar todos los filtros a la vez.
- Los filtros elegidos se recuerdan en el navegador para la próxima visita.
- La leyenda explica qué es «Solo chollos».
- Sin JavaScript la tabla se ve completa, como hasta ahora.

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

- `pricing-tracker-landing-page`: requisito nuevo «Price table filters» y cambio en «Accessible cookie policy», que menciona los filtros guardados.

## Impact

- `scripts/build_site.py`, sus pruebas, `index.html` y `README.md`.
- Sin dependencias ni peticiones nuevas.
- La hoja gana la columna «Tipo», que publica el tracker (`openclaw-infra`). Se entrega junto con `accept-unit-price-column`.
