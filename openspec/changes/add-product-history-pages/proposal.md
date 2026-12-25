# Proposal

## Why

Los avisos de Telegram enlazan con «Ver gráfico e histórico en la web», pero la web solo muestra el rango y el mínimo de cada producto.

Además, ningún producto tiene URL propia: no se puede compartir ni puede aparecer en búsquedas como «precio Evowhey».

El histórico acumulado es lo único que un competidor no puede reconstruir. Las páginas deben enseñarlo sin entregarlo.

## What Changes

- Una página por producto en `/producto/<slug>/`: precio actual, valoración, mínimo y máximo registrados, y un gráfico de los últimos 90 días.
- El gráfico es una imagen PNG. La serie de precios no se publica en ningún formato: ni en la página, ni en la hoja, ni en el repositorio.
- Solo para productos con al menos 30 días de datos disponibles. A 2026-12-25 son 35 de 42.
- El tracker genera los gráficos y los sube cada día a una rama de este repo, que la web lee al generarse.
- La tabla enlaza a cada página desde «Rango de precios». El nombre del producto sigue llevando a la tienda.
- Cada aviso de Telegram enlaza a la página de su producto en lugar de a la portada.
- Las páginas nuevas entran en `sitemap.xml`.

## Capabilities

### New Capabilities

- `product-price-pages`: páginas de precio por producto, con el gráfico de los últimos 90 días.

### Modified Capabilities

- `pricing-tracker-landing-page`: la tabla enlaza a las páginas de producto.

## Impact

- **Este repo:** `scripts/build_site.py`, una plantilla nueva, `publish.yml`, `sitemap.xml` generado y tests.
- **Repo `openclaw`:** generar y subir los gráficos, y cambiar el enlace de los avisos. Lleva allí su propia spec y despliegue.
- La hoja de precios no cambia.
- Sin cookies nuevas y sin JavaScript para el gráfico.
