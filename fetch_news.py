"""News Watch collector: RSS, Atom and USGS GeoJSON. Standard library only."""
import json, re, html, sys
from pathlib import Path
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from urllib.request import Request, urlopen
from urllib.parse import urlparse
import xml.etree.ElementTree as ET
P=Path(__file__).resolve().parent
ATOM='{http://www.w3.org/2005/Atom}';MEDIA='{http://search.yahoo.com/mrss/}'
patterns={
'Israel':r'\b(israel|israeli|jerusalem|gaza|tel aviv|west bank)\b',
'Global Wars & Conflicts':r'\b(war|military|missile|troops|invasion|ceasefire|russia|ukraine|iran|turkey|pakistan|sudan|libya)\b',
'The Beast System':r'\b(biometric|digital identity|digital id|cbdc|cashless|financial surveillance|central bank digital currency)\b',
'Deception':r'\b(misinformation|disinformation|deepfake|propaganda|fact.check|false claim)\b',
'Persecution':r'\b(christian persecution|persecuted christian|religious persecution|church attack|religious freedom)\b',
'Natural Disasters':r'\b(earthquake|tsunami|volcano|eruption|flood|hurricane|tornado|wildfire|famine)\b'}
def txt(el,key):
 x=el.find(key);return ''.join(x.itertext()).strip() if x is not None else ''
def clean(s):return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',s or ''))).strip()[:250]
def iso(s):
 try:d=parsedate_to_datetime(s)
 except Exception:
  try:d=datetime.fromisoformat(s.replace('Z','+00:00'))
  except Exception:return ''
 if d.tzinfo is None:d=d.replace(tzinfo=timezone.utc)
 return d.astimezone(timezone.utc).isoformat()
def image(el):
 for x in el.iter():
  u=x.attrib.get('url','')
  if u.startswith('https://') and (x.tag==MEDIA+'thumbnail' or x.tag==MEDIA+'content' and (x.get('medium')=='image' or x.get('type','').startswith('image/')) or x.tag=='enclosure' and x.get('type','').startswith('image/')):return u
 return ''
def parse_xml(data):
 root=ET.fromstring(data)
 for e in root.findall('.//item'):
  yield txt(e,'title'),txt(e,'link'),txt(e,'description'),txt(e,'pubDate'),image(e)
 for e in root.findall('.//'+ATOM+'entry'):
  links=e.findall(ATOM+'link')
  url=next((x.get('href','') for x in links if x.get('rel','alternate')=='alternate'),links[0].get('href','') if links else '')
  yield txt(e,ATOM+'title'),url,txt(e,ATOM+'summary'),txt(e,ATOM+'published') or txt(e,ATOM+'updated'),image(e)
def parse_geojson(data):
 for e in json.loads(data).get('features',[]):
  p=e.get('properties',{});time=p.get('time');url=p.get('url','')
  if not time or not url:continue
  published=datetime.fromtimestamp(time/1000,timezone.utc).isoformat()
  yield p.get('title',''),url,'USGS earthquake event',published,''
def main():
 old=json.loads((P/'news.json').read_text()) if (P/'news.json').exists() else {'articles':[]}
 cutoff=datetime.now(timezone.utc)-timedelta(days=14);records={}
 for a in old.get('articles',[]):
  try:
   if datetime.fromisoformat(a['published'])>=cutoff and a['url'].startswith('https://'):records[a['url']]=a
  except (KeyError,ValueError,TypeError):pass
 successes=0
 for source in json.loads((P/'sources.json').read_text()):
  try:
   with urlopen(Request(source['url'],headers={'User-Agent':'Mozilla/5.0 (compatible; NewsWatchRSS/1.1)'}),timeout=20) as response:data=response.read(3000000)
   parsed=parse_geojson(data) if source.get('format')=='geojson' else parse_xml(data)
   count=0
   for title,url,desc,published,img in parsed:
    title=clean(title);desc=clean(desc);published=iso(published)
    if not title or not url.startswith('https://') or not published or datetime.fromisoformat(published)<cutoff:continue
    cat=source['category']
    if cat=='auto':cat=next((k for k,p in patterns.items() if re.search(p,title,re.I)),None)
    if not cat:continue
    if url in records:
     if img and not records[url].get('image'):records[url]['image']=img
    else:
     records[url]={'title':title,'url':url,'source':source['name'],'category':cat,'published':published,'image':img,'description':desc};count+=1
   successes+=1;print('OK',source['name'],count)
  except Exception as e:print('WARN',source['name'],e,file=sys.stderr)
 if not successes:raise RuntimeError('No sources succeeded; previous news preserved')
 articles=sorted(records.values(),key=lambda a:a['published'],reverse=True)[:300]
 (P/'news.json').write_text(json.dumps({'updated_at':datetime.now(timezone.utc).isoformat(),'articles':articles},indent=2,ensure_ascii=False)+'\n')
 print('Saved',len(articles),'articles')
if __name__=='__main__':main()
