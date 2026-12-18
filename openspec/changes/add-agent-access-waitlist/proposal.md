## Why

Cada vez más gente pregunta a un asistente de IA dónde comprar proteína o creatina más barata. Hoy un agente que visita esta página no encuentra los precios: están dentro de un iframe de `docs.google.com`. Tampoco sabemos si algún visitante quiere conectar su agente a estos datos. Antes de construir una API o un servidor MCP, este change hace dos cosas baratas: describe el proyecto en un formato pensado para LLMs y mide la demanda con una lista de espera.

## What Changes

- Nuevo fichero estático `llms.txt` en la raíz servida: describe en Markdown qué es NutriChollos, qué cubre, de dónde salen los datos, la licencia CC BY-NC 4.0 y las cuentas oficiales. **No** enlaza ni expone los datos en crudo (ni el export CSV de la hoja publicada).
- `index.html` declara ese fichero en `<head>` para que los agentes lo descubran.
- Nueva sección bajo la CTA de sugerencias: invita a apuntarse a la lista de espera de acceso para agentes con un enlace a un Google Form del propietario. La página no tiene campo de email; el formulario vive fuera.
- El clic en ese enlace se mide como evento GA4 `agent_waitlist_click`, solo con consentimiento aceptado, igual que `join_telegram`.

## Capabilities

### New Capabilities
<!-- none -->

### Modified Capabilities
- `pricing-tracker-landing-page`: se añaden los requisitos "Agent-readable project summary" y "Agent access waitlist".

## Impact

- `index.html`: un `<link>` en `<head>`, una sección nueva y un listener de clic que reutiliza el gate de consentimiento.
- Nuevo `llms.txt` en la raíz.
- Fuera del repo: el propietario crea el Google Form (email obligatorio, aviso de uso del dato) y aporta su URL.
- Sin build, sin dependencias nuevas, sin cookies nuevas.
