# Analytics Desk — Manual profesional del analista web

Portal estático en español, versión 2.0.1, basado en el manual suministrado. 39 guías, siete áreas, 4 plantillas CSV, KPI, glosario, simulador, progreso y búsqueda local. No requiere backend, npm ni suscripción. Python 3.10+ solo para regenerar páginas; el sitio generado funciona sin Python.

**Estado:** repositorio inicializado. El paquete completo y el despliegue en GitHub Pages están pendientes de transferencia y verificación.

## Estructura prevista
- `docs/`: sitio publicado (HTML, CSS, JS, CSV, sitemap, robots y 404).
- `src/guides.json`: contenido estructurado, con referencia al identificador de guía original.
- `src/resources.json`: fórmulas y ejemplos originales.
- `src/site.json`: URL canónica y IDs públicos de medición; vacíos por defecto.
- `scripts/build.py`: generación estática sin dependencias externas.
- `scripts/validate.py`: auditoría estática.
- `operaciones/`: despliegue, administración, medición y auditoría.

## Vista local (después de transferir el paquete)
```sh
python scripts/build.py
python scripts/validate.py
python -m http.server 8000 --directory docs
```

## Publicación
Settings → Pages → Deploy from a branch → main → /docs. Confirmar URL y HTTPS después del despliegue. Dominio propuesto: analytics.indicabi.cl; DNS Cloudflare, sin cambios hasta verificar propiedad y vinculación.

## Seguridad y licencia
MIT (véase LICENSE). No añadir credenciales, informes privados ni archivos de clientes. Nunca guardar API secrets, tokens o claves privadas.
