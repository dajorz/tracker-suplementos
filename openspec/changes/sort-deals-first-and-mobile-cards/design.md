# Design

## Goals / Non-Goals

**Goals:** que lo primero que se vea sea lo que conviene comprar hoy, y que en móvil el precio se lea sin desplazarse.

**Non-Goals:** filtro por categoría (la hoja no tiene esa columna), ordenación interactiva, precio por kg de creatina y cambios en la hoja.

## Decisions

### 1. Ordenar en el generador

El orden queda en el HTML servido y no necesita JavaScript. Es el de `RATING_CLASSES`: mínimo, barato, habitual, sin cambios, sin histórico, caro y máximo. Los no disponibles van al final aunque estén en su mínimo, porque no se pueden comprar. Una valoración desconocida se coloca junto a «Sin histórico suficiente». Los empates conservan el orden de la hoja.

### 2. Tarjetas solo con CSS

Se reutiliza la misma `<table>` con CSS Grid. Duplicar el contenido en una lista para móvil repetiría 42 productos en el HTML. Se conservan los nueve datos; solo se ocultan las celdas sin valor («—»). Los roles ARIA explícitos mantienen la semántica de tabla, que algunos navegadores pierden al cambiar `display`.

### 3. Corte en 768 px

Desde ese ancho, las cuatro primeras columnas, precio incluido, caben en pantalla.

## Risks / Trade-offs

- [La página móvil es más larga que con la tabla] → Se acepta: los chollos están arriba y las secciones inferiores son secundarias.
- [El CSS depende de la posición de las columnas] → El generador ya falla si cambian los encabezados, y un comentario en el CSS remite a `HEADINGS`.
