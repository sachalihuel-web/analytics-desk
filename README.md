# Analytics Desk — Manual profesional del analista web

Portal estático en español, versión 2.5.1, basado en el manual suministrado. 39 guías, siete áreas, 4 plantillas CSV, KPI, glosario, simulador, progreso y búsqueda local. No requiere backend, npm ni suscripción. Python 3.10+ solo para regenerar páginas; el sitio generado funciona sin Python.

## Estructura
- `docs/`: sitio publicado (HTML, CSS, JS, CSV, sitemap, robots y 404).
- `src/guides.json`: contenido estructurado, con referencia al identificador de guía original.
- `src/resources.json`: fórmulas y ejemplos originales.
- `src/site.json`: URL canónica y IDs públicos de medición; medición deshabilitada mediante `analytics.enabled=false`.
- `scripts/build.py`: generación estática sin dependencias externas.
- `scripts/validate.py`: auditoría estática.
- `operaciones/`: despliegue, administración, medición y auditoría.

## Vista local
```sh
python scripts/build.py
python scripts/validate.py
python -m http.server 8000 --directory docs
```
Abrir http://localhost:8000/ en el navegador. En Windows puede usarse `py` en vez de `python`. El servidor Python no reproduce el 404 personalizado de Pages.

## Publicación
Repositorio público: https://github.com/sachalihuel-web/analytics-desk . Publicación desde `main` → `/docs`. Dominio configurado: https://analytics.indicabi.cl/ . El archivo `docs/CNAME` debe conservarse. HTTPS, disponibilidad pública e indexación aún requieren verificación. Consultar `operaciones/ADMINISTRACION.md`.

## Seguridad y licencia
Licencia MIT autorizada por el propietario (véase `LICENSE`), aplicable al código y documentación propia del proyecto; no concede derechos sobre marcas, servicios o recursos de terceros enlazados. No añadir credenciales, informes privados ni archivos de clientes. Los IDs públicos de medición no son contraseñas; nunca guardar API secrets, tokens o claves privadas.

## Control de calidad

Con Python 3.12, desde la raíz del repositorio:

```sh
python -m pip install playwright==1.62.0
python -m playwright install chromium
python scripts/validate.py
python scripts/browser_test.py
```

Para usar Chromium del sistema, define `CHROMIUM_PATH`. La prueba sirve una copia temporal, bloquea tráfico externo y sustituye la configuración solo en memoria para probar el consentimiento. Las capturas se guardan en la raíz. Consulta el [informe TASK-008](operaciones/TASK-008.md) y el [borrador de privacidad](operaciones/PRIVACIDAD-PROPUESTA.md).
