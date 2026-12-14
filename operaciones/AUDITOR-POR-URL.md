# Auditor por URL de Analytics Desk

Ruta `/auditoria/`. En la portada se agrega un acceso sin quitar las guías ni el simulador. La página envía solo al endpoint oficial de Google la URL pública, el dispositivo y las categorías solicitadas. Omite credenciales en URL, parámetros y fragmentos; no guarda historial ni clave. La clave opcional solo se usa para la consulta. No es un escáner de vulnerabilidades ni un lector de tráfico real.

Presenta los puntajes de Lighthouse disponibles y hasta tres hallazgos ponderados. Una categoría no disponible no equivale a cero. Permite importar JSON de Lighthouse localmente sin realizar consultas. No integra cookies, GA4, GTM ni Clarity ni modifica la configuración de medición.

## Verificación y dependencia real

- El 14 de diciembre de 2026, una consulta sin clave a la API oficial para `https://www.indicabi.cl/` devolvió HTTP 429 (`RESOURCE_EXHAUSTED`). No se dispone todavía de una corrida exitosa en esa API con cuota autorizada.
- Chromium/CI usa respuestas controladas para probar entrada pública, exclusión de parámetros privados, puntajes disponibles, error de cuota, importación local y tratamiento de texto externo sin interpretarlo como HTML. No se usan valores de prueba como resultados para clientes.
- Para la prueba final, utilizar una clave de PageSpeed Insights con restricciones de API y origen en el campo opcional, o consultar una URL pública con cuota anónima disponible. No pegar una clave en GitHub ni entregarla por chat. La alternativa es correr Lighthouse desde Chrome y cargar el JSON.
- [Documentación oficial de PageSpeed Insights API](https://developers.google.com/speed/docs/insights/v5/get-started)

## Revisión automática sin clave

`scripts/audit_owner_sites.py` revisa un inventario fijo de páginas públicas de Indica BI. No acepta URLs arbitrarias en la tarea recurrente. Comprueba HTTPS y SEO básico, ejecuta Lighthouse en un perfil nuevo y bloquea los destinos conocidos de medición. Los informes se guardan con permiso local de propietario fuera del repositorio. Pueden importarse al auditor, pero no se publican ni permiten inferir datos de visitantes.

Ejemplo con Chrome y Lighthouse instalados:

```bash
CHROME_PATH=/ruta/a/chrome LIGHTHOUSE_BIN=/ruta/a/lighthouse \
  python3 scripts/audit_owner_sites.py --site analytics-desk --output "$HOME/analitica-privada"
```

Usar `--http-only` para comprobar disponibilidad y metadatos sin ejecutar Lighthouse. Los puntajes de laboratorio varían con navegador, red y emulación; registrar una medición como no disponible cuando falle y no sustituirla por cero.
