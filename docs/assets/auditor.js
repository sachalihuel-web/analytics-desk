'use strict';
(() => {
  const get = id => document.getElementById(id);
  const form = get('audit-form');
  if (!form) return;
  const fields = { url: get('audit-url'), key: get('audit-key'), device: get('audit-device') };
  const submit = get('audit-submit');
  const importField = get('audit-import');
  const status = get('audit-status');
  const error = get('audit-error');
  const fallback = get('audit-open-google');
  const result = get('audit-result');
  const scores = get('audit-scores');
  const tips = get('audit-tips');
  const categories = {performance: 'Rendimiento', accessibility: 'Accesibilidad', seo: 'SEO técnico'};
  const endpoint = 'https://www.googleapis.com/pagespeedonline/v5/runPagespeed';
  let busy = false;

  function publicUrl(value) {
    const text = value.trim();
    const invalid = 'Ingresá una dirección web pública, como https://www.indicabi.cl/.';
    if (!text || text.length > 2048 || /[\s\\]/u.test(text)) throw new Error(invalid);
    let url;
    try {
      url = new URL(/^[a-z][a-z\d+.-]*:/i.test(text) ? text : 'https://' + text);
    } catch {
      throw new Error(invalid);
    }
    const host = url.hostname.toLowerCase();
    if (!['https:', 'http:'].includes(url.protocol) || url.username || url.password ||
        url.port || !/^[a-z\d.-]+\.[a-z][a-z\d-]*$/i.test(host) ||
        /\.(local|localhost|internal|test|invalid|example|onion|arpa|lan|home)$/i.test(host)) {
      throw new Error(invalid);
    }
    url.search = '';
    url.hash = '';
    return url;
  }

  function showError(message) {
    error.textContent = message;
    error.hidden = false;
    status.textContent = '';
  }

  function reset() {
    result.hidden = true;
    error.hidden = true;
    error.textContent = '';
    status.textContent = '';
    fallback.hidden = true;
    fallback.removeAttribute('href');
  }

  function showReport(payload, device, source) {
    const report = payload?.lighthouseResult ?? payload;
    const reportError = 'El informe no tiene resultados válidos de Lighthouse.';
    if (report?.runtimeError || !report?.categories || !report?.audits) {
      throw new Error(reportError);
    }
    const scored = Object.entries(categories)
      .map(([id, title]) => ({ title, ...report.categories[id] }))
      .filter(x => typeof x.score === 'number' && x.score >= 0 && x.score <= 1);
    if (!scored.length) throw new Error(reportError);
    scores.replaceChildren();
    for (const [id, title] of Object.entries(categories)) {
      const dt = document.createElement('dt');
      const dd = document.createElement('dd');
      const score = report.categories[id]?.score;
      dt.textContent = title;
      dd.textContent = typeof score === 'number' && score >= 0 && score <= 1
        ? Math.round(score * 100) + ' de 100'
        : 'No disponible';
      scores.append(dt, dd);
    }

    const ranked = new Map();
    for (const [categoryId, categoryName] of Object.entries(categories)) {
      const refs = report.categories[categoryId]?.auditRefs;
      if (!Array.isArray(refs)) continue;
      for (const ref of refs) {
        if (!ref || typeof ref.id !== 'string' || !Number.isFinite(ref.weight) || ref.weight <= 0) continue;
        const finding = report.audits[ref.id];
        if (typeof finding?.title !== 'string' || typeof finding.score !== 'number' ||
            finding.score < 0 || finding.score >= 1) continue;
        const impact = (1 - finding.score) * ref.weight;
        if (!ranked.has(ref.id) || ranked.get(ref.id).impact < impact) {
          ranked.set(ref.id, {finding, impact, categoryName});
        }
      }
    }
    tips.replaceChildren();
    const top = [...ranked.values()].sort((a, b) => b.impact - a.impact).slice(0, 3);
    for (const {finding, categoryName} of top) {
      const li = document.createElement('li');
      const strong = document.createElement('strong');
      strong.textContent = categoryName + ': ' + finding.title;
      li.append(strong);
      if (typeof finding.displayValue === 'string') {
        li.append(document.createTextNode(' (' + finding.displayValue + ')'));
      }
      tips.append(li);
    }
    get('audit-no-tips').hidden = top.length > 0;
    let url = 'Página no indicada en el informe';
    try { url = publicUrl(report.finalDisplayedUrl || report.finalUrl || report.requestedUrl || '').href; } catch {}
    const platform = device ?? report.configSettings?.formFactor;
    const label = platform === 'mobile' ? 'Móvil' : platform === 'desktop' ? 'Escritorio' : 'Dispositivo no indicado';
    get('audit-scope').textContent = url + ' · ' + label + ' · ' + source;
    result.hidden = false;
    status.textContent = '';
    get('audit-result-title').focus();
  }

  form.addEventListener('submit', async event => {
    event.preventDefault();
    if (busy) return;
    reset();
    let inputUrl;
    try { inputUrl = publicUrl(fields.url.value); }
    catch (err) { showError(err.message); fields.url.focus(); return; }
    const device = fields.device.value === 'desktop' ? 'desktop' : 'mobile';
    const key = fields.key.value.trim();
    fields.key.value = '';
    const reportUrl = new URL(endpoint);
    reportUrl.searchParams.set('url', inputUrl.href);
    reportUrl.searchParams.set('strategy', device);
    reportUrl.searchParams.set('locale', 'es');
    for (const id of Object.keys(categories)) reportUrl.searchParams.append('category', id);
    if (key) reportUrl.searchParams.set('key', key);
    const external = new URL('https://pagespeed.web.dev/analysis');
    external.searchParams.set('url', inputUrl.href);
    fallback.href = external.href;
    busy = submit.disabled = importField.disabled = true;
    status.textContent = 'Analizando la página con PageSpeed Insights…';
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 60000);
    try {
      const response = await fetch(reportUrl, {signal: controller.signal, credentials: 'omit',
        redirect: 'error', referrerPolicy: 'no-referrer', cache: 'no-store'});
      if (response.status === 429) {
        showError('Google alcanzó el cupo de consultas. Probá más tarde, usá tu clave de PageSpeed o importá un informe de Lighthouse.');
        fallback.hidden = false;
        return;
      }
      if (!response.ok) {
        showError(response.status === 403
          ? 'Google rechazó la consulta. Revisá los permisos o restricciones de tu clave, o abrí PageSpeed por separado.'
          : 'Google no pudo analizar esta URL. Comprobá que sea pública o probá en PageSpeed Insights.');
        fallback.hidden = false;
        return;
      }
      showReport(await response.json(), device, 'Google PageSpeed Insights / Lighthouse');
    } catch {
      showError(controller.signal.aborted
        ? 'La consulta tardó demasiado. Reintentá o abrí PageSpeed Insights.'
        : 'No se pudo obtener un informe válido. Probá en PageSpeed Insights o importá un archivo Lighthouse.');
      fallback.hidden = false;
    } finally {
      clearTimeout(timeout);
      busy = submit.disabled = importField.disabled = false;
    }
  });

  importField.addEventListener('change', async () => {
    const file = importField.files?.[0];
    if (busy || !file) return;
    reset();
    if (file.size > 15 * 1024 * 1024) {
      showError('Elegí un informe JSON de Lighthouse de hasta 15 MB.');
      importField.value = '';
      return;
    }
    busy = submit.disabled = importField.disabled = true;
    try { showReport(JSON.parse(await file.text()), null, 'JSON de Lighthouse importado'); }
    catch { showError('No se pudo leer un informe JSON válido de Lighthouse.'); }
    finally {
      importField.value = '';
      busy = submit.disabled = importField.disabled = false;
    }
  });
})();
