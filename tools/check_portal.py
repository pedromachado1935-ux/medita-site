from pathlib import Path
from urllib.parse import urlsplit,unquote
from bs4 import BeautifulSoup
import xml.etree.ElementTree as ET
root=Path(__file__).resolve().parent.parent
pages=[p for p in root.glob('*.html') if not p.name.startswith('google')]
parsed={p.name:BeautifulSoup(p.read_text(),'html.parser') for p in pages}
errors=[];links=0;images=0
for name,s in parsed.items():
 if len(s.find_all('h1'))!=1:errors.append((name,'h1 count',len(s.find_all('h1'))))
 if not s.title or not s.find('meta',attrs={'name':'description'}):errors.append((name,'SEO'))
 if not s.html or s.html.get('lang')!='pt-BR':errors.append((name,'lang'))
 ids=[x['id'] for x in s.find_all(id=True)]
 if len(set(ids))!=len(ids):errors.append((name,'duplicate IDs'))
 for el,attr in [(a,'href') for a in s.find_all('a',href=True)]+[(a,'src') for a in s.find_all('img',src=True)]+[(a,'src') for a in s.find_all('script',src=True)]+[(a,'href') for a in s.find_all('link',href=True) if a.get('rel')!=['canonical']]:
  u=urlsplit(el[attr]); links+=1
  if u.scheme or u.netloc:continue
  target=unquote(u.path)
  if not target:target=name
  elif target in ('.','./'):target='index.html'
  if not (root/target).is_file():errors.append((name,'missing asset/link',el[attr]))
  elif u.fragment and target in parsed and not parsed[target].find(id=unquote(u.fragment)):errors.append((name,'missing anchor',el[attr]))
 for im in s.find_all('img'):
  images+=1
  if not im.has_attr('alt'):errors.append((name,'missing alt',im.get('src')))
  if not im.has_attr('width') or not im.has_attr('height'):errors.append((name,'missing dimensions',im.get('src')))
 if not s.find('meta',attrs={'http-equiv':'Content-Security-Policy'}):errors.append((name,'missing CSP'))
sitemap=ET.parse(root/'sitemap.xml').getroot();ns={'s':'http://www.sitemaps.org/schemas/sitemap/0.9'};locs=[x.text for x in sitemap.findall('s:url/s:loc',ns)]
if len(locs)!=len(pages)-1:errors.append(('sitemap','page count',len(locs),len(pages)-1))
print(f'{len(pages)} pages; {links} links/assets; {images} images; {len(locs)} sitemap URLs')
for e in errors:print('ERROR',e)
raise SystemExit(bool(errors))
