# Plan de medición digital

## Objetivo y activación
Medir adopción de guías, recursos y aprendizaje sin recolectar datos personales en eventos propios. GTM y Clarity tienen IDs públicos proporcionados por el propietario (GTM-M2TN7QJG y zszfhw7ga9); GA4 confirmado por captura del flujo Analytics Desk Web: ID de medición G-YZZS511SCN, ID de flujo 16547887127. Pendiente configurar etiqueta Google en GTM original, validar moneda USD y zona horaria, y verificar recepción real. No utilizar el contenedor alternativo GTM-5G4NTFV7 sin aclarar su origen. `analytics.enabled` permanece en false: no se cargan etiquetas externas, incluso si existían preferencias anteriores. El dashboard real está pendiente. Completar política de privacidad e identidad del responsable antes de habilitar. El mecanismo propio no es una CMP certificada; validar requisitos aplicables y políticas de proveedores. Publicidad permanece denegada. No usar etiquetas de publicidad en este contenedor.

Tras completar la política de privacidad, revisar el contenedor sin etiquetas publicitarias, configurar GA4 y ejecutar QA en un entorno autorizado, habilitar `analytics.enabled` explícitamente. En `src/site.json`, conservar `gtm_id` y `ga4_id` registrados; utilizar GTM como único canal de carga de GA4 y opcionalmente `clarity_id` propios. Si ambos Google IDs están definidos, gana GTM: GA4 debe configurarse dentro del contenedor. No cargar GA4 por duplicado. El build genera `docs/assets/config.js`. GTM se carga tras consentimiento analítico; Clarity se carga solo con consentimiento de UX. Consentimientos rechazados no cargan etiquetas; al retirar, se notifica estado denegado y se recarga la página. Validar comportamiento real, cookies remanentes y mecanismo de borrado conforme al proveedor antes de producción. No guardar API secrets. No introducir datos personales en parámetros URL, títulos ni etiquetas. Configurar redacción de datos, medición mejorada y filtros para evitar duplicados. Desactivar búsqueda automática si puede capturar términos libres; el evento propio solo envía cantidad de resultados.

## Diccionario de eventos
| Evento | Activador | Parámetros | Validación |
|---|---|---|---|
| page_view | Vista de página tras consentimiento; directo manual, GTM configurar | page_location, page_title | Una vez por carga |
| guide_view | Carga de guía con permiso, incluida aceptación durante visita | guide_id, category | Una vez por vista |
| external_link_click | Clic HTTPS externo | link_domain | Dominio sin query |
| template_download | Clic de descarga | file_name | Clic, no prueba de guardado exitoso |
| internal_search | Pausa de 600 ms en búsqueda | result_count | Sin términos libres |
| category_navigation | Clic en categoría o guía de portada | category o category_id | Valores de catálogo |
| reading_depth | Umbral de desplazamiento 25/50/75/90% | percent_scrolled | Una vez por umbral y vista |
| instruction_interaction | Cambio de checkbox de paso | step_id, checked | Acción real |
| checklist_interaction | Cambio de paso o finalización | step_id, checked | Acción real |
| guide_complete | Marcar guía completada | guide_id, category | Puede repetirse si desmarca y vuelve a marcar; no equivale a usuario único |
| Usuarios recurrentes | Métrica integrada GA4, no evento manual | Según GA4 | Segmentar con consentimiento; no inferir identidad |

Crear variables de Data Layer y disparadores de evento personalizado para los eventos propios en GTM; mapear parámetros a etiqueta GA4 y registrar dimensiones personalizadas cuando corresponda. Para `page_view`, elegir una sola estrategia. El modo directo usa `gtag`; GTM usa objetos en dataLayer. Revisar consentimiento predeterminado, actualización y estado de disparo. Clarity se configura en proyecto, con enmascaramiento estricto y ConsentV2. No configurar grabaciones de formularios sensibles.

## KPI y dashboard
- Usuarios/sesiones por guía y categoría, recurrencia, descargas por sesión, búsquedas sin resultados, tasa de finalización por sesión con guía vista, distribución de profundidad, interacción por guía. Para tasas usar poblaciones y periodos equivalentes; denominador cero = N/D. Definir finalización única por sesión/guía con deduplicación en exploración o BigQuery; no dividir eventos repetibles sin ajuste.
- Dashboard local incluido: progreso y simulador de conversión, CPL, CAC y ROAS con datos de ejemplo. No es un informe GA4.
- Dashboard real: conectar GA4 y GSC en Data Studio/Looker Studio, establecer fecha, guías y dispositivo, fuentes y definiciones separadas (clic GSC no equivale a sesión GA4), validación con totales, revisar permisos. No activar exportaciones de pago.

## QA antes de activar
En sesión limpia abrir Network y Tag Assistant: rechazar todo y confirmar ausencia de solicitudes Google y Clarity; aceptar solo analítica y validar GA4, no Clarity; aceptar solo UX y validar Clarity; aceptar ambos; retirar permiso y verificar después de recarga, revisar cookies y no disparo de eventos. Comprobar DebugView con cada evento, ausencia de duplicados, parámetros sin datos personales y exclusiones de tráfico de pruebas. Validar eventos con móvil y escritorio. No considerar completado hasta guardar evidencia real.

## Documentación oficial
https://developers.google.com/tag-platform/security/guides/consent
https://developers.google.com/tag-platform/tag-manager/datalayer
https://learn.microsoft.com/en-us/clarity/setup-and-installation/clarity-consent-api-v2
