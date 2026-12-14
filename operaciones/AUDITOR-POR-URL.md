# Auditor por URL de Analytics Desk

Ruta `/auditoria/`. En la portada se agrega un acceso sin quitar las guías ni el simulador. La página envía solo al endpoint oficial de Google la URL pública, el dispositivo y las categorías solicitadas. Omite credenciales en URL, parámetros y fragmentos; no guarda historial ni clave. La clave opcional solo se usa para la consulta. No es un escáner de vulnerabilidades ni un lector de tráfico real.

Presenta los puntajes de Lighthouse disponibles y hasta tres hallazgos ponderados. Una categoría no disponible no equivale a cero. Permite importar JSON de Lighthouse localmente sin realizar consultas. No integra cookies, GA4, GTM ni Clarity ni modifica la configuración de medición.

## Verificación y dependencia real

- El 14 de diciembre de 2026, una consulta sin clave a la API oficial para `https://www.indicabi.cl/` devolvió HTTP 429 (`RESOURCE_EXHAUSTED`). No se dispone todavía de una corrida exitosa en esa API con cuota autorizada.
- Chromium/CI usa respuestas controladas para probar entrada pública, exclusión de parámetros privados, puntajes disponibles, error de cuota, importación local y tratamiento de texto externo sin interpretarlo como HTML. No se usan valores de prueba como resultados para clientes.
- Para la prueba final, utilizar una clave de PageSpeed Insights con restricciones de API y origen en el campo opcional, o consultar una URL pública con cuota anónima disponible. No pegar una clave en GitHub ni entregarla por chat. La alternativa es correr Lighthouse desde Chrome y cargar el JSON.
- [Documentación oficial de PageSpeed Insights API](https://developers.google.com/speed/docs/insights/v5/get-started)
