# Manual de administración y despliegue

## Publicación y dominio personalizado

Repositorio público: https://github.com/sachalihuel-web/analytics-desk ; rama main; fuente Pages /docs (activación confirmada por el propietario). URL final: https://analytics.indicabi.cl/ . La disponibilidad externa y la emisión del certificado todavía requieren comprobación.

- GitHub verificó la propiedad de indicabi.cl (captura del propietario).
- El archivo docs/CNAME contiene analytics.indicabi.cl (verificado en main).
- Cloudflare: nameservers jeff.ns.cloudflare.com y lauryn.ns.cloudflare.com. Según confirmación del administrador de la zona, se añadió TXT _github-pages-challenge-sachalihuel-web y CNAME analytics → sachalihuel-web.github.io, DNS only, TTL Auto. Conservar el TXT y el CNAME; apex y www siguen en Vercel, sin modificaciones. No tocar otros servicios.
- Comprobar con nslookup -type=CNAME analytics.indicabi.cl, revisar DNS check en Settings → Pages, activar Enforce HTTPS cuando esté disponible y comprobar TLS, redirecciones y HTTP.
- src/site.json utiliza la URL HTTPS final. Ejecutar build y validate antes de cada publicación; conservar docs/CNAME y las rutas de 404. No forzar push.
- Si se retira el dominio, eliminar el CNAME DNS antes de desvincularlo para reducir riesgo de toma de control.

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
