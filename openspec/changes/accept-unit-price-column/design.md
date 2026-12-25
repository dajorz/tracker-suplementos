# Design

## Goals / Non-Goals

**Goals:** que la web funcione y se lea bien antes y después de que cambie la hoja, sin coordinar los dos despliegues.

**Non-Goals:** calcular el €/kg en la web, sacar el peso del nombre del producto y ordenar por precio por cantidad.

## Decisions

### 1. Dos formatos completos aceptados, y solo dos

El actual, de nueve columnas, y el nuevo, de diez, con «Precio por cantidad» y «Tipo». Una mezcla de los dos o cualquier otro encabezado detiene la publicación. El actual se retira cuando la hoja de producción lleve el nuevo.

### 2. La etiqueta móvil sale de la hoja

Las celdas antiguas (`3,92 € (2 kg · 93 %)`) necesitan la etiqueta «€/100 g prot.»; las nuevas (`13,90 €/kg (1 kg)`) ya llevan la unidad. El generador escribe el encabezado de la hoja en `data-label` y el CSS lo muestra, así que etiqueta y celda siempre concuerdan.

### 3. Contenedor de la tabla más ancho

Con la unidad en cada celda la tabla ya no cabía en los 1296 px anteriores: a 1920 px había que desplazarla 37 px. El máximo pasa a 1376 px.

### 4. Textos válidos en los dos momentos

La metodología presenta el €/kg como la medida equivalente para la creatina en polvo, sin afirmar que la tabla ya lo muestre.
