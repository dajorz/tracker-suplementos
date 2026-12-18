## 1. Prerrequisitos del propietario

- [ ] 1.1 Crear el Google Form: email obligatorio, una pregunta opcional ("¿Qué agente o asistente usas?"), y un texto que diga para qué se usa el email y que se puede pedir la baja
- [ ] 1.2 Aportar la URL pública del formulario

## 2. llms.txt

- [x] 2.1 Crear `llms.txt` en la raíz con H1, resumen, cobertura, procedencia, licencia CC BY-NC 4.0, enlace a la web y cuentas oficiales
- [x] 2.2 Añadir `<link rel="alternate" type="text/markdown" href="llms.txt">` en `<head>`
- [x] 2.3 Confirmar que no contiene URLs de `docs.google.com` ni cifras que cambien con el tiempo, y que sus cuentas coinciden con `sameAs`

## 3. Sección de lista de espera

- [x] 3.1 Añadir la sección bajo "¿Echas en falta algún producto?" con copia condicional y el botón al formulario (`target="_blank"`, `rel="noopener noreferrer"`)
- [x] 3.2 Emitir `agent_waitlist_click` reutilizando el gate de consentimiento de `join_telegram`
- [x] 3.3 Verificar en el navegador: sin consentimiento no hay petición a GA, con consentimiento hay un evento, el botón mide al menos 44 px y el contraste llega a 4.5:1
- [x] 3.4 Releer la copia y confirmar que no promete fecha, precio ni acceso

## 4. Publicación y medida

- [ ] 4.1 Tras publicar, comprobar que `/tracker-suplementos/llms.txt` devuelve 200 con Markdown
- [ ] 4.2 Revisar el 2027-02-18 las altas del formulario y los eventos `agent_waitlist_click`, y decidir: construir la fase de API/MCP limitada, esperar o descartarla
