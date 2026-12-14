# Analytics Desk — Manual profesional del analista web

Portal estático en español, versión 2.0, basado en el manual suministrado. 39 guías, siete áreas, 4 plantillas CSV, KPI, glosario, simulador, progreso y búsqueda local. No requiere backend, npm ni suscripción. Python 3.10+ solo para regenerar páginas; el sitio generado funciona sin Python.

## Estructura
- `docs/`: sitio publicado (HTML, CSS, JS, CSV, sitemap, robots y 404).
- `src/guides.json`: contenido estructurado, con referencia al identificador de guía original.
- `src/resources.json`: fórmulas y ejemplos originales.
- `src/site.json`: URL canónica y IDs públicos de medición; vacíos por defecto.
- `scripts/build.py`: generación estática sin dependencias externas.
- `scripts/validate.py`: auditoría estática.
- `operaciones/`: despliegue, administración, medición y auditoría.

## Vista local
```sh
python scripts/build.py
python scripts/validate.py
python -m http.server 8000 --directory docs
```
Abrir http://localhost:8000/ en el navegador. En Windows puede usarse `py` en vez de `python`. Para probar la página 404 bajo el prefijo GitHub Pages, servir una copia de `docs` en `/analytics-desk/` o cambiar `base_url` a la URL HTTPS final antes de construir. El servidor Python no reproduce el 404 personalizado de Pages.

## Publicación
Crear un repositorio público `analytics-desk` bajo la cuenta propia y subir el proyecto completo a `main`. Settings → Pages → Deploy from a branch → `main` → `/docs`. No se necesita workflow adicional. Confirmar URL y HTTPS después del despliegue. Consultar `operaciones/ADMINISTRACION.md`.

## Seguridad y licencia
Licencia MIT autorizada por el propietario (véase `LICENSE`), aplicable al código y documentación propia del proyecto; no concede derechos sobre marcas, servicios o recursos de terceros enlazados. No añadir credenciales, informes privados ni archivos de clientes. Los IDs públicos de medición no son contraseñas; nunca guardar API secrets, tokens o claves privadas.
