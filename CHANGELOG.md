# Registro de cambios

## En preparación — rama feat/analytics-desk-event-instrumentation (2026-12-14)
- Eventos de analítica limitados a una lista permitida por nombre; limpieza de parámetros Data Layer para evitar valores residuales.
- Navegación de categorías incluye category y category_id; búsqueda interna conserva solo result_count.
- Especificación GTM/GA4 y monedas ISO 4217 documentadas.
- Espacio de trabajo GTM verificado: 9 activadores de evento personalizado, 9 variables Data Layer v2 y 9 etiquetas GA4 de evento guardadas con los parámetros previstos, incluyendo external_link_click, instruction_interaction y checklist_interaction.
- 30 cambios de espacio pendientes, todos sin publicar; etiquetas GA4 respetan la comprobación integrada analytics_storage. Recopilación web continúa deshabilitada; page_view y activación global pendientes de Tag Assistant/DebugView hasta QA y privacidad.

## 2.0.4 — 2026-12-14
- ID de GA4 G-YZZS511SCN y flujo 16547887127 confirmados por captura del propietario.
- GTM original conservado; activación de medición permanece deshabilitada hasta privacidad, configuración de etiquetas y QA.

## 2.0.3 — 2026-12-14
- Incorporación de IDs públicos de GTM y Clarity aportados por el propietario; GA4 pendiente.
- Interruptor explícito de activación deshabilitado hasta completar privacidad y QA. No se cargan etiquetas externas.

## 2.0.2 — 2026-12-14
- Código completo publicado en main; licencia MIT y manual original conservados.
- Dominio personalizado confirmado en docs/CNAME; TXT verificado en GitHub y CNAME creado en Cloudflare según confirmación del propietario.
- URL base, canonical, Open Graph, datos estructurados, sitemap, robots y rutas absolutas de la página 404 adaptados a analytics.indicabi.cl.
- Pendientes: comprobar disponibilidad pública, HTTPS, auditoría de navegador, configuración de medición e indexación.

## 2.0.1 — 2026-12-14 (prepublicación)
- Licencia MIT incorporada con autorización del propietario.
- Dominio base confirmado: indicabi.cl; destino propuesto analytics.indicabi.cl.
- DNS autoritativo identificado como Cloudflare mediante consulta de configuración Vercel; no se modificaron registros.
- Repositorio remoto todavía inaccesible mediante el conector (404); despliegue pendiente.

## 2.0.0 — 2026-12-14 (prepublicación)
- Migración del HTML de una sola página a 39 guías independientes en siete áreas.
- Conservación de fórmulas, ejemplos técnicos y cuatro CSV originales.
- Búsqueda global, progreso y pasos locales, temas, navegación adaptable y glosario.
- SEO por página, datos estructurados, sitemap, robots, favicon y 404.
- Simulador de KPI, preparación de medición y consentimiento básico opt-in, desactivada por defecto.
- Generador reproducible y validador estático.
- Pendientes: licencia, publicación, dominio, validación de enlaces externos y navegador, medición real e indexación.

## 1.0 — origen suministrado
- Manual HTML monolítico con 24 guías, cinco áreas y cuatro plantillas.
