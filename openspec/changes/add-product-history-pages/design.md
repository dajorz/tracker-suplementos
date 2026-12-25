# Design

## Decisiones

### 1. Se publica la imagen, no los datos

| Público | Privado |
|---|---|
| Gráfico de los últimos 90 días, como PNG | Serie diaria de precios |
| Precio actual, valoración, mínimo, máximo y fecha del mínimo (ya están en la tabla) | Lista de cambios de precio |
| | Todo lo anterior a 90 días, salvo el mínimo y el máximo |

Descartado: una pestaña «Histórico» en la hoja o un gráfico SVG. Los dos entregan los precios exactos en una sola descarga.

De una imagen se pueden estimar valores, y quien la guarde cada día irá acumulando histórico. No se intenta impedir: el objetivo es no regalar la base completa. Hoy los productos con más datos tienen unos 4 meses, así que el límite de 90 días protege más cuanto más tiempo pasa.

### 2. Los gráficos llegan por una rama que se sobrescribe

Se repite el mecanismo de `kit-media`, que ya sube a este repo las imágenes de X: una rama `product-media` con un único commit huérfano, reemplazado cada día. Así el repo no acumula gráficos antiguos.

La rama contiene un PNG por producto, `<slug>.png`, y `products.json` con `slug`, `shop` y `product`. Estos dos últimos son iguales que en la hoja y sirven para enlazar cada página con su fila. El fichero **no lleva precios ni fechas de precios**.

`publish.yml` descarga la rama y el generador copia los PNG al sitio. Las cifras de la página salen de la hoja, como en el resto de la web.

### 3. El gráfico rotula su propio periodo

El mínimo registrado puede ser anterior a los 90 días. El gráfico rotula «mínimo de 90 días» y la página muestra aparte el mínimo registrado con su fecha, para que las dos cifras no parezcan contradecirse.

### 4. El tracker decide el slug y qué productos tienen página

Los avisos y la web necesitan la misma URL, así que solo la calcula uno. El slug sale de tienda, producto y variante, nunca del identificador interno. Cambiar el nombre de un producto cambia su URL, y GitHub Pages no permite redirigir la antigua.

### 5. Mínimo de 30 días disponibles

Con menos datos el gráfico no dice nada y Google puede tratar la página como contenido pobre. El umbral vive solo en el tracker.

### 6. Los fallos siguen la regla actual

Si la rama falta o su contenido no es válido, no se publica nada y queda en línea la última versión válida. Si un día no se suben gráficos nuevos, se usan los anteriores: la imagen lleva su fecha.

### 7. El gráfico es también la imagen social

Al compartir una página se ve su gráfico. Las aplicaciones guardan la imagen según su URL, así que esta lleva la fecha de la hoja (`?v=AAAA-MM-DD`). Un enlace ya compartido puede conservar un gráfico antiguo: la imagen lleva su fecha. Mide 1200×675 y algunas aplicaciones recortan los bordes superior e inferior, donde no hay precios.

## Riesgos

- **Aviso con enlace a una página que aún no existe.** Los avisos salen a las 07:30 y la web se genera después. Un aviso solo enlaza a la página si el producto ya la tenía el día anterior; si no, a la portada.
- **La página puede ir por detrás del aviso** hasta la primera generación de la mañana. Muestra la fecha del dato.
- **Poco texto para Google.** Sin lista de cambios, las páginas se parecen más entre sí. Se revisará con Search Console a los 28 días.
- **Un producto retirado pierde su página** y su URL devuelve 404. Se acepta por ahora.

## Fuera de alcance

- Comparar varios productos en un gráfico.
- Descarga de datos o API.
- Cambiar los gráficos que ya se publican en X.
