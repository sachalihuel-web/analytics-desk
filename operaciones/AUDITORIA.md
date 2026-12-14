# Auditoría técnica — 2026-12-14

Estado: prepublicación. Resultado: 45 HTML, 44 URLs indexables en sitemap, 1.673 referencias internas, 61 enlaces HTTPS externos únicos (no se comprobó respuesta HTTP), 0 incidencias estáticas detectadas por el validador. `node --check docs/assets/app.js` terminó sin errores de sintaxis. El escaneo de patrones comunes de claves no encontró coincidencias en el sitio generado; no es auditoría de seguridad exhaustiva. Los cuatro CSV se conservaron byte a byte. La búsqueda y los controles están implementados, no se garantiza su funcionamiento hasta comprobarlos en navegador. La navegación Chromium al HTTP local fue bloqueada por políticas del entorno (`ERR_BLOCKED_BY_ADMINISTRATOR`), incluso usando localhost; no se obtuvieron resultados de pruebas funcionales, capturas, Lighthouse, CWV o accesibilidad automatizada. No se consultaron todos los enlaces externos. Las instrucciones heredadas se ampliaron con referencias y ejemplos, pero no se verificó de forma individual la actualidad de cada interfaz, costo o enlace. No hay IDs reales de medición ni solicitudes a servicios habilitadas por defecto.

## Repetir pruebas
`python scripts/build.py` ; `python scripts/validate.py` ; `node --check docs/assets/app.js`.
Prueba de navegador opcional local: instalar Playwright Python (`pip install playwright` y `playwright install chromium`), luego `python scripts/browser_test.py`. O usar Chromium existente con variable CHROMIUM_PATH. La prueba sirve una copia con prefijo /analytics-desk/, recorre 44 páginas, comprueba navegación, búsqueda, tema, progreso, descarga, dashboard, rechazo de medición y desbordamiento móvil. No es necesaria para alojar el sitio.

## Checklist de lanzamiento
- [x] Revisar originales, ampliar contenido a 39 guías y conservar CSV.
- [x] Generar sitio, SEO, recursos y datos estructurados.
- [x] Ejecutar auditoría estática de rutas, anclas, sitemap, encabezados, patrones de secretos y sintaxis JS.
- [ ] Aprobar licencia y publicación pública; crear repositorio GitHub y subir código.
- [ ] Ejecutar pruebas reales en navegador, verificar teclado, contraste y accesibilidad, probar 404, 61 enlaces externos, descargas, Lighthouse móvil/escritorio y CWV (campo cuando esté disponible).
- [ ] Habilitar Pages y comprobar URL y respuestas HTTP.
- [ ] Confirmar subdominio/proveedor, verificar DNS y HTTPS, comprobar otros servicios.
- [ ] Configurar Search Console, enviar sitemap, solicitar indexación y verificar estado real.
- [ ] Completar política, configurar IDs, auditar Consent Mode y eventos GA4/GTM/Clarity, conectar dashboard real.

No hubo cambios en GitHub ni DNS, no se contrataron servicios, no se solicitó indexación. No se confirma publicación ni indexación. URL canónica provisional: https://sachalihuel-web.github.io/analytics-desk/.
