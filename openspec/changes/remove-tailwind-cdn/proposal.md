# Proposal

## Why

La página descarga unos 400 KB de JavaScript sin comprimir desde `cdn.tailwindcss.com` solo para generar estilos, y no se pinta hasta que termina. Además, esa petición expone la IP del visitante a un tercero antes de que decida sobre las cookies, aunque la política dice que sin aceptar «no se envía ningún dato a terceros».

## What Changes

- Los estilos se sirven desde `tailwind.css`, un fichero propio de unos 11 KB con solo las clases que usa la página.
- La página deja de cargar scripts externos antes del consentimiento.
- La comprobación de los pull requests falla si `tailwind.css` no está al día.
- El aspecto de la página no cambia.

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

- `pricing-tracker-landing-page`: cambia el requisito «Static single-file landing page».

## Impact

- `index.html`, `tailwind.css`, `tailwind.config.js`, `scripts/build_site.py`, sus pruebas, `.github/workflows/test.yml` y `README.md`.
- Node.js pasa a ser necesario para cambiar las clases, no para publicar.
- Este change modifica un requisito que también modifica `render-price-table-as-html`: hay que archivar aquel primero.
