# Tasks

## 1. Punto de partida

- [ ] 1.1 (Propietario) Anotar en Search Console impresiones, clics y consultas principales de los últimos 28 días
- [x] 1.2 Guardar una captura de la página actual a 1920 px para comparar

## 2. Generador

- [x] 2.1 Guardar como fixture una copia reducida de `pubhtml` con los cuatro estados de fila, un producto sin €/100 g y otro sin rango
- [x] 2.2 Crear `scripts/build_site.py`, solo con la biblioteca estándar: descarga con tres intentos o lectura de un fichero local, y extracción de fecha, encabezados, filas y enlaces reales de las tiendas
- [x] 2.3 Añadir las validaciones de la decisión 5 del diseño y comprobar que, si falla una, el script termina con error y no escribe la salida
- [x] 2.4 Generar la tabla con `<caption>`, encabezados de columna y de fila, estado de fila según la decisión 6, todo el texto escapado y solo enlaces `https`
- [x] 2.5 Insertarla entre los marcadores de `index.html` y crear la carpeta de salida con la lista explícita de ficheros públicos
- [x] 2.6 Escribir pruebas con `unittest`: caso correcto, cada validación, precedencia de «No disponible», valoración desconocida, texto con HTML, enlace no válido y marcadores ausentes o duplicados

## 3. Página

- [x] 3.1 Sustituir el iframe por los marcadores, con un enlace a la hoja publicada como contenido de reserva
- [x] 3.2 Eliminar el script `fitPriceSheetIframe` completo
- [x] 3.3 Dar estilo a la tabla y a su contenedor con scroll horizontal, foco visible y nombre accesible, sin añadir nada encima de la tabla
- [x] 3.4 Quitar de la política de cookies el párrafo «Contenido incrustado» y actualizar el comentario de la leyenda

## 4. Automatización

- [x] 4.1 Crear el workflow de publicación: horarios de la decisión 8, push a `main` y ejecución manual; permisos mínimos y sin publicaciones simultáneas
- [x] 4.2 Crear la comprobación de PR, que ejecuta las pruebas sin red ni publicación
- [x] 4.3 Actualizar `README.md`: despliegue, vista previa local, qué hacer si falla y cómo reactivar el horario si GitHub lo desactiva

## 5. Verificación antes de fusionar

- [x] 5.1 Generar la página con la hoja real y comparar todas las filas, textos y enlaces con la publicación
- [x] 5.2 Con JavaScript desactivado, comprobar que el HTML contiene la tabla completa
- [x] 5.3 A 375, 1280 y 1920 px: todas las columnas alcanzables, sin desbordamiento de la página, y la tabla empieza a 220 px o menos del borde superior en móvil
- [x] 5.4 Comprobar contraste de 4,5:1 en todos los estados, recorrido por teclado y ausencia de peticiones a `docs.google.com`
- [x] 5.5 Comprobar que siguen funcionando consentimiento, Telegram, sugerencias y lista de espera

## 6. Publicación

- [ ] 6.1 (Propietario) Cambiar Settings → Pages → Source a «GitHub Actions» justo antes de fusionar y comprobar que la web sigue en línea
- [ ] 6.2 Fusionar y comprobar en la web la tabla, `llms.txt`, `robots.txt`, `sitemap.xml` y las imágenes
- [ ] 6.3 Confirmar que la primera ejecución programada termina bien y actualiza la fecha
- [ ] 6.4 (Propietario) Inspeccionar la URL en Search Console, comprobar que el HTML rastreado incluye productos y pedir la indexación
- [ ] 6.5 (Propietario) Comparar con el punto de partida pasados 28 días y decidir si crear páginas por categoría
