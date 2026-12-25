# Proposal

## Why

Los filtros de proteína y creatina no tienen URL propia, así que los buscadores solo pueden posicionar la portada para búsquedas como «precio creatina».

## What Changes

- Dos páginas nuevas, `/creatina/` y `/proteina/`, con los productos de su tipo ordenados por precio por cantidad.
- La primera frase y la lista de la opción más barata de cada tipo se generan con los datos de la hoja. La frase incluye la valoración y el mínimo registrado, porque lo más barato puede estar caro para su histórico.
- La página de proteína destaca la whey y menciona aparte la más barata de todas, que suele ser vegetal.
- La portada enlaza a ambas páginas, y las dos entran en `sitemap.xml` y `llms.txt`.

## Capabilities

### New Capabilities

- `category-price-pages`: páginas de precios por tipo de producto.

### Modified Capabilities

- `pricing-tracker-landing-page`: el sitio deja de ser una sola página, y el sitemap lista las tres URL.

## Impact

- Estilos, franja de Telegram, leyenda, pie y consentimiento siguen solo en `index.html`; el generador los copia en las páginas nuevas.
- Whey, caseína, vegetal y Creapure® se reconocen por el nombre del producto, porque la hoja no tiene esa columna.
