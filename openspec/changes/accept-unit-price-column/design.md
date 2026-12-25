# Design

## Goals / Non-Goals

**Goals:** que la web funcione y se lea bien antes y después de que cambie la hoja, sin coordinar los dos despliegues.

**Non-Goals:** calcular el €/kg en la web, sacar el peso del nombre del producto y ordenar por precio por cantidad.

## Decisions

### 1. Dos formatos solo durante el cambio

Para no coordinar los dos despliegues, el generador aceptó a la vez el formato de nueve columnas y el nuevo, de diez. Con el nuevo en producción (2026-12-25) se retiró el antiguo, junto con la deducción del tipo.

### 2. Etiqueta móvil fija

Mientras convivieron los dos formatos, la etiqueta salía del encabezado de la hoja. Con uno solo vuelve a estar en el CSS, como las demás.

### 3. Contenedor de la tabla más ancho

Con la unidad en cada celda la tabla ya no cabía en los 1296 px anteriores: a 1920 px había que desplazarla 37 px. El máximo pasa a 1376 px.

### 4. Textos válidos en los dos momentos

La metodología presenta el €/kg como la medida equivalente para la creatina en polvo, sin afirmar que la tabla ya lo muestre.
