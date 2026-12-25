# Design

## Context

`index.html` es un fichero estático que GitHub Pages publica desde `main` sin compilar. La tabla es un iframe a la hoja publicada, acompañado de un script que mide una copia para ajustar su altura.

El change `improve-seo-indexability` dejó expresamente fuera sacar la tabla del iframe y usar una GitHub Action. Este change reabre esa decisión a petición del propietario.

Comprobado el 2026-12-25:

| Hecho | Consecuencia |
|---|---|
| `pubhtml` responde con `X-Robots-Tag: noindex, nofollow, nosnippet` | El contenido del iframe no puede dar visibilidad en buscadores |
| La hoja tiene 42 productos y 9 columnas; la primera fila es la fecha de actualización | Cabe entera en el HTML, sin paginar |
| El CSV publicado trae los textos, pero no los enlaces de los productos; `pubhtml` trae ambos | La fuente debe ser `pubhtml` |
| Los enlaces de `pubhtml` pasan por `google.com/url?q=…` | Hay que extraer la URL real de la tienda |
| El color de cada fila coincide con sus columnas «Valoración» y «Disponibilidad» en las 42 filas | El estado se calcula del texto, sin leer el CSS de Google |
| El ruleset `protect-main` exige PR y no tiene excepciones | Una Action no puede hacer commits en `main` |

## Goals / Non-Goals

**Goals:**

- Que productos, precios, mínimos y €/100 g estén en el HTML servido, sin ejecutar JavaScript.
- Mantener la hoja como única fuente y no añadir trabajo manual diario.
- No publicar nunca una tabla vacía, incompleta o mal interpretada.
- Conservar la información, el orden, los colores y los enlaces actuales.

**Non-Goals:**

- Páginas por categoría (`/creatina/`, `/proteina/`) o dominio propio. Este change las facilita, pero se deciden después con datos de Search Console.
- Marcado `Product` u `Offer`, `dateModified` o `lastmod`.
- Filtros, ordenación o un diseño de tarjetas para móvil.
- Publicar los datos como CSV, JSON o API. Lo decide el change `add-agent-access-waitlist`.
- Cambiar la hoja o el proceso que la actualiza.

## Decisions

### 1. Generar la tabla antes de publicar, no en el navegador

Un script de la página podría leer la hoja y pintar la tabla. Se descarta: el HTML servido seguiría vacío, dependería de que cada rastreador ejecute JavaScript y de que Google mantenga CORS en cada visita. Generándola antes, el fallo de Google afecta a una ejecución y no a los visitantes.

### 2. Publicar con la Action, sin commits diarios

| Opción | Problema |
|---|---|
| Commit diario en `main` | Lo bloquea el ruleset; habría que abrir una excepción y llenaría el historial |
| Commit en una rama `gh-pages` | Un push con `GITHUB_TOKEN` no lanza la publicación de Pages por rama |
| **Artefacto de Pages desde la Action (elegida)** | Requiere cambiar una vez el origen en Settings → Pages |

El artefacto contiene solo una lista explícita: `index.html` generado, `llms.txt`, `robots.txt`, `sitemap.xml` y las imágenes. `openspec/`, el generador y las pruebas dejan de servirse en la web.

### 3. `index.html` sigue siendo la página, con una zona marcada

La tabla se inserta entre dos comentarios, `<!-- price-table:start -->` y `<!-- price-table:end -->`. El generador falla si no hay exactamente un par. En el repositorio, esa zona contiene un enlace a la hoja publicada, así que el fichero sin generar sigue siendo utilizable. No hace falta un motor de plantillas.

### 4. Generador en Python, solo con la biblioteca estándar

`html.parser`, `urllib` y `html.escape` bastan. No hay paquetes que instalar, actualizar ni auditar. Node necesitaría una dependencia para interpretar HTML.

### 5. Validar todo antes de escribir

El generador termina con error, sin escribir nada, si:

- la respuesta no es HTTP 200 con HTML tras tres intentos;
- los nueve encabezados no coinciden exactamente en nombre y orden;
- falta la fecha de actualización o no se puede leer;
- hay menos de 10 productos;
- a alguna fila le faltan columnas, tienda, producto o precio actual.

El mínimo de 10 detecta una hoja cortada sin impedir altas y bajas normales. Una «Valoración» desconocida no es un error: la fila se muestra en blanco y se avisa en el registro de la ejecución.

La hoja se trata como texto no fiable: todo se escapa y solo se aceptan enlaces `https`. Si un enlace no es válido, el producto se muestra sin enlace. No se copia HTML ni CSS de Google.

### 6. Estado de fila a partir del texto

Se evalúa en este orden:

1. «Disponibilidad» empieza por «No disponible» → gris y tachado.
2. «En su mínimo registrado» → verde oscuro `#93c47d`.
3. «Barato para su histórico» → verde claro `#d9ead3`.
4. Cualquier otro valor → blanco.

Son los mismos cuatro estados de la leyenda. El texto de «Valoración» sigue visible, así que el significado no depende del color.

### 7. Presentación: misma tabla, scroll horizontal propio

La tabla conserva las nueve columnas dentro de un contenedor con scroll horizontal accesible por teclado. La fecha de actualización va en el `<caption>`. Cada producto es un encabezado de fila. Se mantiene el ancho máximo actual de 1296 px. Un diseño de tarjetas en móvil podría leerse mejor, pero mezclaría un rediseño con este cambio.

### 8. Cuándo se ejecuta

- Tres veces al día: 07:17, 11:17 y 17:17 UTC. La primera va después de la actualización observada de la hoja (07:31 en Madrid) tanto en invierno como en verano. Los minutos evitan la hora en punto, cuando GitHub acumula más retrasos.
- En cada push a `main`.
- A mano, con `workflow_dispatch`.

En los PR solo se ejecutan las pruebas, con una copia fija de la hoja, sin red ni publicación.

## Risks / Trade-offs

- [GitHub desactiva las ejecuciones programadas de un repositorio público tras 60 días sin actividad, y esta Action no crea commits] → La fecha visible en la tabla lo delata. El README explica cómo reactivarla. Si el proceso que actualiza la hoja puede llamar a la API de GitHub, convendría que lanzase él la Action; queda como pregunta abierta.
- [GitHub puede retrasar u omitir una ejecución programada] → Hay tres al día; perder una deja los datos unas horas más antiguos.
- [Google cambia el HTML de `pubhtml` o bloquea las peticiones de GitHub] → La validación impide publicar datos erróneos y la última versión sigue en línea. Habría que adaptar el generador.
- [Una caída de Google también impide publicar cambios de código] → Se acepta: basta con relanzar la Action.
- [Se fusiona sin haber cambiado el origen de Pages] → Se publicaría el fichero sin generar, con el enlace a la hoja en lugar de la tabla. El plan de migración fija el orden.
- [La leyenda y los colores se separan de la hoja] → Los colores pasan a ser de la página. Generador y leyenda se cambian juntos.
- [Más texto en el HTML] → Son unas decenas de filas, y a cambio desaparecen el iframe y unas 250 líneas de JavaScript.

## Migration Plan

1. Anotar en Search Console las impresiones, clics y consultas de los 28 días anteriores.
2. Abrir el PR con las pruebas en verde.
3. Con el PR listo, el propietario cambia Settings → Pages → Source a «GitHub Actions». La versión publicada debería seguir en línea; comprobarlo antes de seguir.
4. Fusionar el PR. El push a `main` genera y publica la página.
5. Comprobar la web y pedir la indexación en Search Console.

**Vuelta atrás:** revertir el PR y volver a poner el origen en `main` y `/ (root)`. No hay datos que migrar.

El change `add-agent-access-waitlist` sigue activo. No toca los mismos requisitos, así que ambos se pueden archivar en cualquier orden.

## Open Questions

- ¿La hoja se actualiza una vez al día o varias? Si es una, bastaría con dos ejecuciones: la principal y una de reserva.
- ¿Puede el proceso que actualiza la hoja lanzar la Action al terminar? Eliminaría casi todo el retraso y la dependencia del horario.

Ninguna de las dos bloquea la implementación.
