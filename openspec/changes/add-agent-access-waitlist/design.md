## Context

La página es un único `index.html` estático en GitHub Pages, publicado como *project site* en `https://dajorz.github.io/tracker-suplementos/`. Los precios viven en un iframe de terceros y la spec prohíbe declarar `Product`/`Offer` por ese motivo. El `Dataset` JSON-LD con licencia CC BY-NC 4.0 ya existe.

El objetivo a medio plazo es monetizar. El valor del proyecto es el histórico de precios, así que no se abre ningún dato nuevo hasta saber si hay demanda.

## Goals / Non-Goals

**Goals:**
- Que un agente que lea la web entienda qué es NutriChollos y dónde están los datos para un humano.
- Medir cuánta gente quiere conectar su agente: clics (GA4, con consentimiento) y altas en el formulario.

**Non-Goals:**
- API, servidor MCP, export CSV o JSON de precios.
- Campo de email dentro de la página o backend propio.
- Prometer que el acceso para agentes llegará.

## Decisions

- **`llms.txt` en la raíz del project site, no en la raíz del dominio.** `dajorz.github.io/llms.txt` pertenece a otro repositorio que no existe. El fichero se sirve en `/tracker-suplementos/llms.txt` y se anuncia con `<link rel="alternate" type="text/markdown" href="llms.txt" title="llms.txt">` en `<head>`. Coste: los agentes que solo miran la raíz del dominio no lo encontrarán. Se acepta: el fichero es barato y su adopción real es baja todavía.
- **Solo descripción, sin datos.** Decisión del propietario: no regalar el CSV antes de validar la demanda.
- **Google Form externo, no un servicio de formularios dentro de la página.** La página sigue sin recoger datos personales y sin cookies nuevas; el formulario es responsable de su propio aviso de privacidad. Es una sección distinta de la CTA "Proponer producto", cuya prohibición de formularios de terceros no cambia.
- **Copia condicional.** Siguiendo el criterio de la Telegram CTA y de la declaración comercial: "te avisamos **si** abrimos acceso", sin fechas ni promesas.
- **Evento `agent_waitlist_click`** con el mismo gate que `join_telegram`. Las altas reales se cuentan en la hoja de respuestas del formulario.

## Risks / Trade-offs

- [Pocas visitas → señal débil] → Se revisan las altas en una fecha fija (tarea 4.2) y se decide entonces si construir la fase siguiente, esperar o descartarla.
- [Spam en el formulario] → Google Forms sin login; se acepta, el volumen esperado es bajo.
- [Copia que suena a promesa] → Revisión explícita en las tareas.

## Open Questions

- URL del Google Form (la aporta el propietario).
