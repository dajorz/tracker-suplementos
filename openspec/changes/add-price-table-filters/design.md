# Design

## Goals / Non-Goals

**Goals:** llegar a los productos que interesan con uno o dos toques, también en móvil y con teclado.

**Non-Goals:** buscador, filtro por precio (comparar botes de distinto tamaño engaña), ordenación interactiva, guardar los filtros en la URL y medir su uso.

## Decisions

### 1. El tipo lo publica la hoja

El tracker añade «Tipo» como décima columna: «Proteína», «Creatina» u «Otros». Alimenta el filtro y no se muestra. Un tipo desconocido va a «Otros» con un aviso, como las valoraciones.

Mientras la hoja use el formato anterior, sin esa columna, el generador lo deduce: proteína si tiene €/100 g de proteína; si no, creatina si lo dice el nombre; y «Otros» en el resto. Con el formato nuevo no se deduce nada: la creatina en polvo ya tiene valor en la quinta columna (€/kg) y saldría como proteína.

### 2. Pestañas para el tipo, una línea para el resto

El tipo es lo primero que se decide, así que va siempre a la vista como pestañas subrayadas. La tienda va en un desplegable y «Solo chollos» en una casilla. Una primera versión con tres filas de botones se descartó: ocupaba 192 px en móvil y pesaba más que la tabla.

Son `radio`, `select` y `checkbox` nativos, así que el teclado y los lectores de pantalla funcionan sin código propio.

### 3. Filtrar en el navegador

Todas las filas siguen en el HTML servido y JavaScript solo las oculta. El número de cada tipo se recalcula con los demás filtros, para ver antes de tocar si quedará algo.

### 4. Estilos en el bloque `<style>`

La barra la escribe el generador, y Tailwind solo lee las clases de `index.html`.

### 5. Recordar los filtros en el navegador

Los filtros se guardan en `localStorage` (`price-filters`) al cambiarlos y se borran al quitarlos. No pasan por el aviso de cookies: los elige el visitante, no salen de su navegador y no sirven para medir. La política de cookies los menciona. Una tienda que ya no está en la hoja se ignora.

## Risks / Trade-offs

- [Quien vuelve puede no recordar que dejó un filtro] → El recuento y «Quitar filtros» están a la vista desde la carga.

- [La barra retrasa la tabla en móvil] → Se acepta a cambio de poder reducir las 42 tarjetas.
- [Un producto sin familia ni % de proteína en el tracker sale en «Otros»] → Se corrige en su lista de productos.
