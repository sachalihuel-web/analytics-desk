# Manual de administración y despliegue

## Publicar gratuitamente
GitHub Free permite Pages con repositorios públicos. No hay necesidad de contratar un plan. Confirmar que todo el contenido es publicable y que se poseen derechos sobre él. El conector de esta ejecución autenticó `sachalihuel-web`, pero no permite crear repositorios ni administrar Pages; el repositorio solicitado devolvió 404 (inexistente o no accesible).

1. Abrir https://github.com/new y crear `analytics-desk`, público, sin inicializar README, licencia ni gitignore. No modificar otros repositorios.
2. Descomprimir este paquete. Abrir terminal dentro de `analytics-desk`. Si se tiene GitHub CLI, autenticarse mediante `gh auth login --web` en el propio equipo; de lo contrario usar Git Credential Manager o SSH. Nunca compartir tokens por chat.
3. Ejecutar:
```sh
python scripts/build.py
python scripts/validate.py
git init -b main
git add .
git commit -m "feat: publish Analytics Desk v2"
git remote add origin https://github.com/sachalihuel-web/analytics-desk.git
git push -u origin main
```
Si el repositorio ya tiene archivos, clonar primero y copiar los cambios, nunca forzar un push. Alternativa CLI, solo si no se creó aún: después del commit, `gh repo create sachalihuel-web/analytics-desk --public --source=. --remote=origin --push`.
4. Settings → Pages → Deploy from a branch → main → /docs → Save. GitHub inicia el despliegue automáticamente tras cambios. URL esperada (no verificada): https://sachalihuel-web.github.io/analytics-desk/ . Confirmar estado del workflow Pages y abrir el sitio. El robots.txt de un proyecto bajo un prefijo no es el robots.txt de la raíz del host; el sitemap se puede enviar directamente a GSC.

## Dominio personalizado (propuesta, no ejecutada)
Dominio base confirmado: `indicabi.cl`. Destino propuesto: `analytics.indicabi.cl`. La consulta de configuración de Vercel devolvió `jeff.ns.cloudflare.com` y `lauryn.ns.cloudflare.com`, por lo que la zona DNS se administra en Cloudflare. No se ha inspeccionado la zona privada ni modificado registros. Si el dominio elegido es distinto, sustituirlo en todos los pasos. No tocar apex, www, MX, SPF, DKIM, DMARC ni registros que usan otros servicios. Antes de crear registros comprobar la zona DNS y el subdominio; no sobrescribir registros existentes. Determinar proveedor DNS (no necesariamente registrador).

- Verificar dominio en GitHub (Settings de la cuenta → Pages → Add a domain). Copiar exactamente el nombre y valor TXT que GitHub genera. Confirmar la verificación; no inventar valor. Conservar TXT.
- En Settings → Pages del repositorio, establecer custom domain `analytics.indicabi.cl`. Al publicar por rama GitHub crea `docs/CNAME`; sincronizar ese commit antes de hacer cambios. No crear CNAME con un nombre sin confirmar.
- En DNS crear solo si no hay conflicto: tipo CNAME, host `analytics`, destino `sachalihuel-web.github.io` (sin https ni ruta). TTL automático. En Cloudflare iniciar con DNS only (nube gris) y mantener el proxy desactivado para la validación inicial de Pages y HTTPS. Mantener los demás registros intactos.
- Comprobar `nslookup -type=CNAME analytics.indicabi.cl` y registros de verificación. Confirmar que Pages reconoce dominio, activar Enforce HTTPS cuando esté disponible y verificar certificado, redirección y respuestas HTTP.
- Editar `src/site.json`: `base_url` = `https://analytics.indicabi.cl/`. Ejecutar build y validate; revisar diff, incluido 404; commit y push. Comprobar canonical/sitemap, que GitHub redirige desde URL anterior y que apex/www/correo siguen sanos.
- Si se retira el dominio, eliminar el registro DNS que apunta a Pages antes de desvincularlo para reducir riesgo de toma de control.

## Search Console
1. Abrir https://search.google.com/search-console/ y añadir propiedad prefijo URL del sitio final. Si se usa propiedad dominio, Google generará un TXT nuevo; no confundir con el de GitHub. También es posible archivo HTML de verificación, en `docs/` si lo autoriza el propietario. No editar otros TXT.
2. Verificar propiedad; enviar `sitemap.xml` bajo la URL definitiva. Inspeccionar portada, GA4, GTM y Search Console; ejecutar prueba en vivo y solicitar indexación si son elegibles.
3. Revisar Page Indexing y URL Inspection. Enviar sitemap o solicitar indexación NO confirma inclusión. No usar Indexing API para documentación normal.

## Actualizar y revertir
Editar `src/guides.json` o `src/resources.json`; conservar slugs si ya se publicaron, evitar URLs huérfanas. Ejecutar build y validate. Revisar `git diff`, commit descriptivo, push. Para retirar una guía, eliminar también su HTML generado y comprobar referencias. Revisar resultados de Pages. Revertir con `git revert <sha>` (sin reescribir historia). Los estilos y scripts se mantienen en `docs/assets/`. Probar local y en producción después de cada cambio. Los cambios de dominio afectan URLs y el progreso local no migra entre orígenes.

## Referencias oficiales consultadas
- https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site
- https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/verifying-your-custom-domain-for-github-pages
- https://docs.github.com/en/pages/getting-started-with-github-pages/securing-your-github-pages-site-with-https
- https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap
- https://developers.google.com/search/docs/crawling-indexing/ask-google-to-recrawl
