# Design

## Goals / Non-Goals

**Goals:** quitar la petición al CDN y el JavaScript que bloquea la carga, sin cambiar el aspecto.

**Non-Goals:** migrar a Tailwind 4, reescribir las clases o cambiar el diseño.

## Decisions

### 1. Fichero generado y guardado en el repositorio

Generarlo al publicar añadiría Node.js y npm a un proceso que corre tres veces al día, y un fallo de npm impediría actualizar los precios. Guardado en el repositorio, publicar sigue dependiendo solo de Python.

### 2. Fichero aparte, no CSS incrustado

Incrustarlo ahorraría una petición al mismo origen, pero Tailwind leería como clases su propio resultado dentro de `index.html` y nunca eliminaría las que dejan de usarse.

### 3. Tailwind 3.4.19 fijado

Es la misma versión menor que servía el CDN (3.4.17), así que los estilos son equivalentes. Se desactiva autoprefixer porque su resultado depende de datos de navegadores que cambian con el tiempo y haría fallar la comprobación sin motivo.

## Risks / Trade-offs

- [Añadir una clase y no regenerar el CSS] → La comprobación de los pull requests lo detecta. Un push directo a `main` no la pasa.
