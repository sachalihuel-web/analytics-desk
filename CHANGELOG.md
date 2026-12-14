# Registro de cambios

## Sin publicar — TASK-008
- Integración de TASK-007 y sincronización de versiones de recursos en el HTML generado.
- Verificación independiente de Search Console, inventario, sitemap y medición desactivada.
- Pruebas Chromium, exportación en diez monedas, consentimiento y eventos aislados en CI.
- Informe técnico y propuesta de privacidad.

## 2.5.1 — 2026-12-14
- Retirada de la imagen de fondo de portada y dashboard por preferencia visual del propietario; restauración de degradado corporativo azul con arcos finos, líneas diagonales, puntos y reflejo de borde discretos en CSS.
- Conservada la textura de puntos general en ambos temas. Sin cambios de analítica ni contenido. Validación visual pendiente.

## 2.5.0 — 2026-12-14
- Fondo premium generado para Analytics Desk, optimizado en WebP (480 × 270, 3.5 KB) y alojado localmente. Capas de contraste en portada y cabecera del dashboard, textura discreta en áreas de contenido.
- Adaptación móvil y de impresión; sin cambios en medición. Validación visual en producción pendiente.

## 2.4.1 — 2026-12-14
- Integración selectiva del contrato de nueve eventos personalizados desde la rama de instrumentación; lista permitida y limpieza de valores Data Layer, categorías completas.
- Conservado el diseño v2.4.0 y la barrera analytics.enabled=false. El informe de GTM indica 30 cambios en borrador; publicación, privacidad y QA pendientes.

## 2.4.0 — 2026-12-14
- Identidad Analytics Desk by Indica BI, favicon vectorial, iconos de navegación, menú plegable persistente, sección activa y Ctrl/Cmd+K para búsqueda.
- Monogramas visuales de herramientas (no logotipos oficiales), animaciones locales con reducción de movimiento y gráfico circular SVG reactivo en dashboard.
- Sin CDN, dependencias nuevas ni cambios en medición; Tailwind, Motion, Chart.js e Inter alojada aún no instalados. Pruebas de navegador pendientes.

## 2.3.1 — 2026-12-14
- Corrección de la portada a partir de captura real: SVG ajustado al contenedor, panel visual compacto y navegación lateral más eficiente.
- Versión de CSS en URL de portada y generador para evitar estilos antiguos en caché. Sin cambios en analítica ni datos.

## 2.3.0 — 2026-12-14
- Ilustración vectorial SVG local en portada, iconografía de las siete especialidades y microinteracciones CSS con adaptación móvil y reducción de movimiento.
- Sin nuevas dependencias, sin cambios de medición ni de URLs. Validación visual de navegador pendiente.

## 2.2.0 — 2026-12-14
- Dashboard multidivisa de simulación con 10 monedas ISO, tasa manual y fecha, métricas, embudo, comparación de ingresos y publicidad, exportación CSV.
- Datos originales y moneda de informe separados; controles de denominador cero y embudo coherente. Sin tasas inventadas ni conexión a datos reales.
- Generador conserva plantilla src/dashboard.html; JS local sin dependencias. Recopilación externa sigue deshabilitada. Pruebas de navegador pendientes.

## 2.1.0 — 2026-12-14
- Rediseño visual global responsive: navegación, tarjetas, guías, recursos, dashboard y modos claro/oscuro.
- Portada editorial con identidad Indica BI, ruta visual, acceso al dashboard y conteo por categoría; generador actualizado.
- Sin librerías externas ni cambios en SEO, identificadores de medición o interruptor de privacidad. Revisión de navegador pendiente.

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
