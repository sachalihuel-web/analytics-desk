# Plan de medición digital

## Objetivo y activación
Medir adopción de guías, recursos y aprendizaje sin recolectar datos personales en eventos propios. GTM y Clarity tienen IDs públicos proporcionados por el propietario (GTM-M2TN7QJG y zszfhw7ga9); GA4 confirmado por captura del flujo Analytics Desk Web: ID de medición G-YZZS511SCN, ID de flujo 16547887127. En la sesión autorizada se verificó la etiqueta Google «GA4 - Analytics Desk» en el espacio GTM-M2TN7QJG con ID G-YZZS511SCN, activador «Initialization - All Pages» y consentimiento adicional analytics_storage. En este espacio de trabajo se verifican 9 activadores de evento personalizado, 9 variables Data Layer v2 y las 9 etiquetas GA4 de evento guardadas, cada una vinculada a su activador y con parámetros específicos. Las etiquetas son guide_view, guide_complete, template_download, internal_search, category_navigation, reading_depth, external_link_click, instruction_interaction y checklist_interaction. El espacio muestra 30 cambios pendientes; no se publicó. GA4 abre la propiedad interna 569628940, pero el Administrador devuelve un error interno repetido; moneda USD, zona horaria Santiago, dimensiones personalizadas, Google Signals y vínculos de publicidad quedan sin verificación. No publicar. El código web continúa en enabled=false. No utilizar el contenedor alternativo GTM-5G4NTFV7 sin aclarar su origen. `analytics.enabled` permanece en false: no se cargan etiquetas externas, incluso si existían preferencias anteriores. El dashboard real está pendiente. Completar política de privacidad e identidad del responsable antes de habilitar. El mecanismo propio no es una CMP certificada; validar requisitos aplicables y políticas de proveedores. Publicidad permanece denegada. No usar etiquetas de publicidad en este contenedor.

Tras completar la política de privacidad, revisar el contenedor sin etiquetas publicitarias, configurar GA4 y ejecutar QA en un entorno autorizado, habilitar `analytics.enabled` explícitamente. En `src/site.json`, conservar `gtm_id` y `ga4_id` registrados; utilizar GTM como único canal de carga de GA4 y opcionalmente `clarity_id` propios. Si ambos Google IDs están definidos, gana GTM: GA4 debe configurarse dentro del contenedor. No cargar GA4 por duplicado. El build genera `docs/assets/config.js`. GTM se carga tras consentimiento analítico; Clarity se carga solo con consentimiento de UX. Consentimientos rechazados no cargan etiquetas; al retirar, se notifica estado denegado y se recarga la página. Validar comportamiento real, cookies remanentes y mecanismo de borrado conforme al proveedor antes de producción. No guardar API secrets. No introducir datos personales en parámetros URL, títulos ni etiquetas. Configurar redacción de datos, medición mejorada y filtros para evitar duplicados. Desactivar búsqueda automática si puede capturar términos libres; el evento propio solo envía cantidad de resultados.

## Diccionario y configuración de eventos
El código del sitio dispara estos eventos solo con consentimiento analítico y cuando la configuración está habilitada. Para GTM, se verificaron nueve activadores de evento personalizado con el nombre exacto y una variable Data Layer v2 por parámetro. Según informe de la sesión autorizada, las nueve etiquetas GA4 de evento están guardadas como borradores con sus parámetros y activadores exactos; el espacio no se publicó. La plantilla GA4 declara analytics_storage entre sus comprobaciones integradas; esto no garantiza por sí solo que no se envíen solicitudes sin consentimiento. El sitio tiene una barrera de carga y se debe exigir también consentimiento adicional analytics_storage en las nueve etiquetas, verificar configuración y probar el rechazo antes de publicar. La base conserva además su requisito adicional analytics_storage. Aplicar a cada etiqueta solo sus parámetros listados; no adjuntar parámetros globales a todos los eventos. Estado verificado en el espacio de trabajo GTM el 14-12-2026: los nueve activadores, nueve variables y nueve etiquetas de las filas están guardados. Todo sigue como borrador no publicado; hay 30 cambios pendientes en el espacio.

| Evento | Activador personalizado | Parámetros permitidos | Variables Data Layer | Estado GTM |
|---|---|---|---|---|
| guide_view | guide_view | guide_id, category | DLV - guide_id; DLV - category | creada en borrador |
| guide_complete | guide_complete | guide_id, category | DLV - guide_id; DLV - category | creada en borrador |
| template_download | template_download | file_name | DLV - file_name | creada en borrador |
| internal_search | internal_search | result_count | DLV - result_count | creada en borrador |
| category_navigation | category_navigation | category, category_id | DLV - category; DLV - category_id | creada en borrador |
| reading_depth | reading_depth | percent_scrolled | DLV - percent_scrolled | creada en borrador |
| external_link_click | external_link_click | link_domain | DLV - link_domain | creada en borrador |
| instruction_interaction | instruction_interaction | step_id, checked | DLV - step_id; DLV - checked | creada en borrador |
| checklist_interaction | checklist_interaction | step_id, checked | DLV - step_id; DLV - checked | creada en borrador |

Reglas verificadas contra docs/assets/app.js:
- guide_id es el slug de guía; category usa el nombre de categoría del catálogo.
- category_navigation envía ambos campos; category_id usa el identificador del ancla cat-N.
- template_download informa el nombre de archivo enlazado, no confirma que se guardó.
- internal_search solo informa result_count; nunca envía el texto de búsqueda.
- reading_depth informa umbrales 25, 50, 75 y 90.
- step_id es el índice de paso como texto; checked es booleano. La finalización utiliza step_id=complete y puede volver a emitirse si se desmarca y se vuelve a marcar.
- external_link_click envía solo hostname HTTPS.
- Antes de cada evento a GTM, el código limpia con null todos los parámetros conocidos y luego envía el evento con su lista permitida. Así los valores de un evento previo no contaminan variables persistentes de la Data Layer. En GTM, no mapear parámetros no listados para ese evento.
- Google Ads, conversion linker, remarketing, Floodlight y otras etiquetas publicitarias deben quedar ausentes.

### Dimensiones y métricas personalizadas GA4
Cuando el Administrador esté disponible, registrar dimensiones de evento para guide_id, category, file_name, category_id, link_domain, step_id y checked (comprobar representación de booleanos en GA4). Registrar result_count y percent_scrolled como métricas personalizadas de evento si el reporte requiere agregarlas numéricamente. Los parámetros recomendados de GA4, currency y value, no requieren una dimensión personalizada. Verificar nombres y ámbitos antes de guardar y no duplicar definiciones.

### Moneda y geografía
La moneda principal solicitada es USD y la zona horaria es America/Santiago (Santiago de Chile). La vista del Administrador de GA4 presentó error interno; ambas opciones están pendientes de verificación, no se consideran confirmadas. La moneda de informes estándar de GA4 es una configuración de propiedad; no sustituirla por CLP para transacciones individuales.

Monedas admitidas para transacciones reales: USD, CLP, ARS, EUR, BRL, MXN, COP, PEN, UYU y GBP, códigos ISO 4217. Enviar currency como código ISO y value como número en la moneda original del importe, en el mismo evento de transacción. Mantener también el importe y la moneda originales en la fuente transaccional. Para un futuro dashboard multidivisa, conservar fecha/hora de transacción, país, currency y value originales, y una tabla de conversión versionada con fecha efectiva, tasa, fuente y convención de conversión. Calcular USD normalizado sin sobrescribir los importes originales; documentar ajustes históricos y redondeo. No generar ni enviar transacciones ficticias en producción. El sitio actual no implementa eventos de compra ni transmite valores monetarios.

Los análisis por país, región, idioma, dispositivo, canal y fuente se basan en dimensiones estándar de GA4; validar disponibilidad y consentimiento antes de habilitar recolección. No enviar país, región ni idioma como datos personales adicionales si GA4 ya los determina del contexto y no son necesarios.

## page_view y duplicación
El sitio utiliza GTM como canal único para cargar GA4 cuando se habilite; el código no ejecuta una configuración directa de GA4 mientras GTM sea válido. Conservar una única etiqueta Google de base y confirmar en Vista previa que la carga produce exactamente un page_view por navegación. Confirmar que la opción automática de page_view de la etiqueta base no se combina con un envío manual. No publicar hasta demostrarlo en Tag Assistant.

## KPI y dashboard
- Usuarios/sesiones por guía y categoría, recurrencia, descargas por sesión, búsquedas sin resultados, tasa de finalización por sesión con guía vista, distribución de profundidad, interacción por guía. Para tasas usar poblaciones y periodos equivalentes; denominador cero = N/D. Definir finalización única por sesión/guía con deduplicación en exploración o BigQuery; no dividir eventos repetibles sin ajuste.
- Dashboard local incluido: simulación multidivisa de diez monedas, ocho KPI, tipo de cambio manual fechado, gráficos y CSV; no transmite valores monetarios. No es un informe GA4.
- Dashboard real: conectar GA4 y GSC en Data Studio/Looker Studio, establecer fecha, guías y dispositivo, fuentes y definiciones separadas (clic GSC no equivale a sesión GA4), validación con totales, revisar permisos. No activar exportaciones de pago.

## QA antes de activar
En sesión limpia abrir Network y Tag Assistant: rechazar todo y confirmar ausencia de solicitudes Google y Clarity; aceptar solo analítica y validar GA4, no Clarity; aceptar solo UX y validar Clarity; aceptar ambos; retirar permiso y verificar después de recarga, revisar cookies y no disparo de eventos. Comprobar DebugView con cada evento, ausencia de duplicados, parámetros sin datos personales y exclusiones de tráfico de pruebas. Validar eventos con móvil y escritorio. No considerar completado hasta guardar evidencia real.

## Documentación oficial
https://developers.google.com/tag-platform/security/guides/consent
https://developers.google.com/tag-platform/tag-manager/datalayer
https://learn.microsoft.com/en-us/clarity/setup-and-installation/clarity-consent-api-v2

## Integración con main — 14-12-2026
Se trasladó selectivamente el contrato de eventos y la navegación de categorías, preservando el rediseño v2.4.0. No se publicó GTM ni se habilitó el seguimiento. No se comprobó la sesión administrativa GA4/GTM desde esta integración.
