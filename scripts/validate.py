from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
import json, re, xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1]; D=R/'docs'; cfg=json.loads((R/'src/site.json').read_text()); base=cfg['base_url'].rstrip('/')+'/'; bp=urlsplit(base).path
class Page(HTMLParser):
 def __init__(self): super().__init__(); self.ids=[]; self.links=[]; self.tags=[]; self.meta={}; self.canonical=[]; self.jsonld=False
 def handle_starttag(self,tag,attrs):
  a=dict(attrs); self.tags.append(tag)
  if 'id' in a:self.ids.append(a['id'])
  for k in ('href','src'):
   if k in a:self.links.append(a[k])
  if tag=='meta' and 'name' in a:self.meta[a['name']]=a.get('content','')
  if tag=='link' and a.get('rel')=='canonical':self.canonical.append(a['href'])
  if tag=='script' and a.get('type')=='application/ld+json':self.jsonld=True
pages={}; issues=[]; external=set(); internal=0
for f in D.rglob('*.html'):
 p=Page(); p.feed(f.read_text()); pages[f.resolve()]=p
 if p.tags.count('h1')!=1 or p.tags.count('title')!=1 or not p.meta.get('description') or len(p.canonical)!=1 or not p.jsonld:issues.append(f'{f}: SEO/H1')
 if len(p.ids)!=len(set(p.ids)):issues.append(f'{f}: IDs duplicados')
for f,p in pages.items():
 for link in p.links:
  u=urlsplit(link)
  if u.scheme or u.netloc:
   if u.scheme=='https' and not link.startswith(base):external.add(link)
   continue
  internal+=1; path=unquote(u.path)
  if path.startswith('/'):
   if not path.startswith(bp):issues.append(f'{f}: ruta fuera del sitio {link}');continue
   target=D/path[len(bp):]
  else: target=f.parent/path if path else f
  if target.is_dir():target=target/'index.html'
  target=target.resolve()
  if not target.is_file():issues.append(f'{f}: enlace roto {link}')
  elif u.fragment and target in pages and u.fragment not in pages[target].ids:issues.append(f'{f}: ancla rota {link}')
xml=ET.parse(D/'sitemap.xml'); locs=[x.text for x in xml.iter() if x.tag.endswith('}loc')]; expected={p.canonical[0] for p in pages.values() if p.meta.get('robots')!='noindex,follow'}
if set(locs)!=expected or len(locs)!=len(expected):issues.append('sitemap inconsistente')
if f'Sitemap: {base}sitemap.xml' not in (D/'robots.txt').read_text():issues.append('robots inconsistente')
for f in D.rglob('*'):
 if f.is_file():
  txt=f.read_text(errors='replace')
  if re.search(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|gh[pousr]_[A-Za-z0-9]{30,}|AKIA[A-Z0-9]{16}|AIza[\w-]{35}',txt):issues.append(f'{f}: posible secreto')
print(f'{len(pages)} HTML; {len(locs)} URLs sitemap; {internal} referencias internas; {len(external)} URLs HTTPS externas únicas (sin prueba HTTP); {len(issues)} incidencias estáticas.');print('\n'.join(issues));assert not issues
