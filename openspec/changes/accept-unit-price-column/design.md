# Design

## Goals / Non-Goals

**Goals:** que la web funcione y se lea bien antes y después de que cambie la hoja, sin coordinar los dos despliegues.

**Non-Goals:** calcular el €/kg en la web, sacar el peso del nombre del producto y ordenar por precio por cantidad.

## Decisions

### 1. Dos encabezados aceptados, y solo dos

Cualquier otro sigue deteniendo la publicación. El antiguo se retira cuando la hoja de producción lleve el nuevo.

### 2. La etiqueta móvil sale de la hoja

Las celdas antiguas (`3,92 € (2 kg · 93 %)`) necesitan la etiqueta «€/100 g prot.»; las nuevas (`13,90 €/kg (1 kg)`) ya llevan la unidad. El generador escribe el encabezado de la hoja en `data-label` y el CSS lo muestra, así que etiqueta y celda siempre concuerdan.

### 3. Textos válidos en los dos momentos

La metodología presenta el €/kg como la medida equivalente para la creatina en polvo, sin afirmar que la tabla ya lo muestre.
