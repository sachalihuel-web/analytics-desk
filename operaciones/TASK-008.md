# TASK-008 · Auditoría de Analytics Desk 2.5.1

**NO-GO para medición real y fusión pendiente de revisión.** Base main 254ed23. Rama feat/task-008-stabilization. Sin cambios en CSS, JavaScript, CNAME ni archivo de Search Console. GTM sin publicar y analytics.enabled=false.

## Cambios y reproducción

Se integró operaciones/TASK-007-DASHBOARD.md desde docs/task-007-dashboard. La regeneración actualizó únicamente las versiones de recursos en 43 HTML. scripts/validate.py separa la verificación de Google del inventario SEO y evita el IndexError ante páginas sin canonical. scripts/browser_test.py reemplaza selectores y expectativas obsoletos. README y CHANGELOG documentan la ejecución. .github/workflows/qa.yml ejecuta validación, regeneración, comprobación de diferencias y Chromium en PR a main, push a main o ejecución manual. Las capturas locales quedan ignoradas en la raíz.

## Resultados locales

- [Validación](evidencias/validacion.txt). 39 guías cotejadas por slug, 44 URL indexables únicas, 404 separada, robots, canonical, título, descripción, presencia de JSON-LD y H1. 1721 referencias internas revisadas incluyendo anclas HTML. 61 URL HTTPS externas inventariadas sin verificar disponibilidad remota.
- [Chromium 156, Python 3.12](evidencias/chromium.txt). Las 44 páginas respondieron 200 localmente. Sin desbordamiento horizontal a 1280 y 390 px. Idioma español, textos de botones y enlaces y atributo alt comprobados. Máximos de loadEventEnd de 70,7 y 51,9 ms en una pasada local. No equivalen a Core Web Vitals de producción. Pendientes contraste, teclado y lector de pantalla.
- Búsqueda, progreso, pasos, tema, plantilla, embudo inválido y exportación CSV correctos. Ambos selectores contienen USD, CLP, ARS, EUR, BRL, MXN, COP, PEN, UYU y GBP. Se exportó desde USD hacia cada destino con tasa sintética 2 y paridad para USD.
- Seguridad preventiva. Sin coincidencias de los patrones de secretos del validador en docs. Sin errores JS ni peticiones externas con la configuración real incluso al aceptar ambas preferencias. No se evaluaron cabeceras del servidor público.
- Con configuración sintética en memoria y red externa bloqueada, se comprobaron denegación inicial, rechazo persistente, aceptación analítica, revocación y Clarity independiente. La traza muestra los nueve eventos y sus parámetros permitidos. No acredita recepción en GA4 ni eliminación de cookies reales.

## Condiciones pendientes

Revisar CI y accesibilidad antes de fusionar. Antes de activar, cerrar la [propuesta de privacidad](PRIVACIDAD-PROPUESTA.md), confirmar responsable y retención, revisar permisos y consentimiento de cada etiqueta, comprobar duplicados, enmascaramiento y retirada en un entorno autorizado. Validar enlaces externos y rendimiento público.

[Escritorio](evidencias/analytics-desk-1280.png) · [Móvil](evidencias/analytics-desk-390.png)

## Seguimiento de consentimiento · 14 de diciembre de 2026

La prueba aislada cubre la persistencia del rechazo, permisos de Google y de Clarity por separado, ambos juntos y su retirada individual o conjunta. Compara las solicitudes intentadas y comprueba que el almacenamiento publicitario se mantiene denegado. Rechazar en una pestaña antes dejaba activa otra pestaña que ya había cargado medición: en Chromium, un paso de guía produjo un evento adicional tras la retirada. El borrador aplica la retirada al recibir el cambio de consentimiento del mismo origen, notifica al proveedor cargado y recarga la pestaña; la prueba de dos pestañas verifica que las interacciones posteriores no generan eventos ni intentos de carga de Google o Clarity.

Las solicitudes a proveedores se bloquean durante estas pruebas. No se validaron cookies reales, envíos en curso, recepción de GA4, enmascaramiento de grabaciones ni usuarios en navegadores distintos. La medición permanece desactivada; no se publicó GTM ni se modificó producción.

## Salida del sitio sin medición · 14 de diciembre de 2026

Se ejecutó un barrido de contraste y reglas A/AA con axe-core en las 44 páginas del sitio más la página 404, en temas claro y oscuro. Se verificaron por teclado el salto al contenido, búsqueda, selección de resultados, controles de una guía y preferencias de medición. Se añadió un mensaje de estado accesible para resultados y se devuelve el foco al botón de preferencias al guardar sin recarga. La comprobación del árbol de accesibilidad de Chromium complementa el teclado; no equivale a una sesión manual con NVDA, VoiceOver o TalkBack.

Esta salida no autoriza medición real, publicación de etiquetas ni cambios de acceso al informe. Se conserva la configuración `enabled: false`; las validaciones con proveedores descritas arriba siguen pendientes.
