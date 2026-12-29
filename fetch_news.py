import json,re,html,sys
from pathlib import Path
from datetime import datetime,timedelta,timezone
from email.utils import parsedate_to_datetime
from urllib.request import Request,urlopen
from urllib.parse import urlparse
import xml.etree.ElementTree as ET
P=Path(__file__).parent
ATOM='{http://www.w3.org/2005/Atom}'; MEDIA='{http://search.yahoo.com/mrss/}'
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
 return d.replace(tzinfo=timezone.utc).isoformat() if d.tzinfo is None else d.astimezone(timezone.utc).isoformat()
def img(el):
 for x in el.iter():
  if x.tag in (MEDIA+'thumbnail',MEDIA+'content') and x.attrib.get('url','').startswith('https://'):return x.attrib['url']
  if x.tag=='enclosure' and x.attrib.get('type','').startswith('image/') and x.attrib.get('url','').startswith('https://'):return x.attrib['url']
 return ''
def parse(data):
 root=ET.fromstring(data)
 for e in root.findall('.//item'):
  yield txt(e,'title'),txt(e,'link'),txt(e,'description'),txt(e,'pubDate'),img(e)
 for e in root.findall('.//'+ATOM+'entry'):
  links=e.findall(ATOM+'link');url=next((x.get('href','') for x in links if x.get('rel','alternate')=='alternate'),links[0].get('href','') if links else '')
  yield txt(e,ATOM+'title'),url,txt(e,ATOM+'summary'),txt(e,ATOM+'published') or txt(e,ATOM+'updated'),img(e)
def main():
 existing=json.loads((P/'news.json').read_text());cutoff=datetime.now(timezone.utc)-timedelta(days=14);records={}
 for a in existing.get('articles',[]):
  try:
   if datetime.fromisoformat(a['published'])>=cutoff:records[a['url']]=a
  except Exception:pass
 success=0
 for source in json.loads((P/'sources.json').read_text()):
  try:
   with urlopen(Request(source['url'],headers={'User-Agent':'Mozilla/5.0 (compatible; NewsWatchRSS/1.0)'}),timeout=20) as response:data=response.read(2000000)
   for title,url,description,published,image in parse(data):
    title=clean(title);description=clean(description);published=iso(published)
    if not title or not published or not url.startswith('https://') or datetime.fromisoformat(published)<cutoff:continue
    cat=source['category']
    if cat=='auto':cat=next((k for k,p in patterns.items() if re.search(p,title,re.I)),None)
    if not cat:continue
    if url in records:
     if image and not records[url].get('image'):records[url]['image']=image
    else:records[url]={'title':title,'url':url,'source':source['name'],'category':cat,'published':published,'image':image,'description':description}
   success+=1;print('OK',source['name'])
  except Exception as e:print('WARN',source['name'],e,file=sys.stderr)
 if not success:raise RuntimeError('No feeds succeeded; existing news preserved')
 articles=sorted(records.values(),key=lambda x:x['published'],reverse=True)[:300]
 (P/'news.json').write_text(json.dumps({'updated_at':datetime.now(timezone.utc).isoformat(),'articles':articles},indent=2,ensure_ascii=False)+'\n')
 print('Saved',len(articles),'articles')
if __name__=='__main__':main()
