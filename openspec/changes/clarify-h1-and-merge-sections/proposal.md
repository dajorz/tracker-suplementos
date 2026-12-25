# Proposal

## Why

El `<h1>` solo dice «NutriChollos»: no explica qué hace la página ni nombra creatina o proteína. Bajo la tabla hay dos tarjetas de contacto seguidas con el mismo peso y una explicación larga, que en móvil ocupan más de dos pantallas.

## What Changes

- El `<h1>` pasa a ser «NutriChollos: Compara precios de creatina y proteína en España», en dos líneas visuales. La marca sigue delante, como decidió `establish-nutrichollos-brand`.
- La propuesta de productos y la lista de espera para asistentes de IA comparten una tarjeta, con un solo botón.
- «Cómo funciona este tracker» pasa de seis apartados a cuatro, sin perder ninguna explicación exigida por la spec.

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

- `pricing-tracker-landing-page`: cambian la cabecera, la propuesta de productos y la lista de espera.

## Impact

- Solo `index.html`. No añade clases de Tailwind y conserva los `id` de los enlaces y el evento `agent_waitlist_click`.
- Modifica requisitos de `render-price-table-as-html` y `add-agent-access-waitlist`: hay que archivar aquellos primero.
