#!/usr/bin/env python3
"""Fetch Dokk1 event detail pages and generate KWGT-friendly text/JSON.
Requires: requests, beautifulsoup4. Intended for scheduled execution.
"""
import datetime as dt, json, re, sys
from pathlib import Path
from urllib.parse import urljoin, urlparse, urlencode
from zoneinfo import ZoneInfo
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from bs4 import BeautifulSoup

BASE='https://www.aakb.dk'
TZ=ZoneInfo('Europe/Copenhagen')
SESSION=requests.Session()
SESSION.headers.update({'User-Agent':'Mozilla/5.0 (compatible; Dokk1DailyWidget/1.0)'})
SESSION.mount('https://', HTTPAdapter(max_retries=Retry(total=2, backoff_factor=1, status_forcelist=[429,500,502,503,504])))
MONTHS=['januar','februar','marts','april','maj','juni','juli','august','september','oktober','november','december']

def get(url):
 r=SESSION.get(url,timeout=25);r.raise_for_status();return BeautifulSoup(r.text,'html.parser')

def event_links(soup):
 found=[]
 for a in soup.select('a[href]'):
  href=urljoin(BASE,a['href']).split('#')[0]
  if urlparse(href).netloc!='www.aakb.dk' or '/arrangementer/' not in href:continue
  if '/hovedbiblioteket/' not in href:continue
  if href not in found:found.append(href)
 return found

def detail(url,day):
 soup=get(url)
 main=soup.select_one('main') or soup
 text=main.get_text('\n',strip=True)
 title=(main.find('h1') or soup.find('h1'))
 if not title:return None
 title=title.get_text(' ',strip=True)
 date_str=f'{day.day}. {MONTHS[day.month-1]} {day.year}'
 # Date ranges must include the day. For ranges spanning months, verify manually.
 if date_str not in text and not re.search(rf'\b{day.day}\.\s*(?:-|–)\s*\d+\.\s*{MONTHS[day.month-1]}\s*{day.year}',text,re.I):
  # Recurring date pages may encode the day in the URL.
  if day.isoformat() not in url:return None
 lines=[x.strip() for x in text.splitlines() if x.strip()]
 try:
  start=lines.index('Tid');tim=lines[start+1]
 except (ValueError,IndexError):return None
 all_day='Hele dagen' in tim
 match=re.search(r'(\d{1,2})[:.](\d\d)\s*[-–]\s*(\d{1,2})[:.](\d\d)',tim)
 if not all_day and not match:return None
 place=''
 try:
  k=lines.index('Sted')
  stop=next((i for i in range(k+1,len(lines)) if lines[i] in ('Tags','Målgruppe','Bibliotek','I samarbejde med')),len(lines))
  block=lines[k+1:min(k+9,stop)]
  # Address is followed by venue, not the generic Hovedbiblioteket/address lines.
  for i,x in enumerate(block):
   if re.search(r'8000\s+Aarhus\s+C',x,re.I) and i+1<len(block):place=block[i+1];break
 except ValueError:pass
 if not place:place='Lokale ikke oplyst'
 if all_day:return dict(title=title,place=place,all_day=True,url=url)
 sh,sm,eh,em=map(int,match.groups())
 end=dt.datetime.combine(day,dt.time(eh,em),TZ)
 if (eh,em)<(sh,sm):end+=dt.timedelta(days=1)
 return dict(title=title,place=place,all_day=False,start=f'{sh:02}:{sm:02}',end=f'{eh:02}:{em:02}',end_iso=end.isoformat(),url=url)

def main():
 now=dt.datetime.now(TZ);day=now.date()
 # Site's date filters can be changed here if necessary.
 url=BASE+'/arrangementer?'+urlencode({'f[0]':'filial:18','date_from':day.isoformat(),'date_to':day.isoformat()})
 links=[]
 for page in range(0,5):
  page_url=url+('&page='+str(page) if page else '')
  try:
   soup=get(page_url)
  except requests.RequestException as exc:
   if page == 0:
    raise RuntimeError(f'Kan ikke hente arrangementsoversigten: {exc}') from exc
   print(f'Advarsel: Side {page+1} kunne ikke hentes: {exc}', file=sys.stderr)
   break
  fresh=[u for u in event_links(soup) if u not in links]
  links.extend(fresh)
  if not fresh:break
 results=[]
 for link in links:
  try:
   ev=detail(link,day)
   if ev and (ev['all_day'] or dt.datetime.fromisoformat(ev['end_iso'])+dt.timedelta(minutes=30)>now):results.append(ev)
  except (requests.RequestException,ValueError) as exc:print(f'Warning: {link}: {exc}',file=sys.stderr)
 results.sort(key=lambda e:(e['all_day'],e.get('start','99:99'),e['title']))
 lines=[]
 for e in results:
  time='HELE DAGEN' if e['all_day'] else e['start']+'–'+e['end']
  lines.append(f"{time}  {e['title']}\n{e['place']}")
 if not lines:lines=['Ingen kommende arrangementer fundet.']
 output={'updated':now.isoformat(),'date':day.isoformat(),'count':len(results),'events':results,'display':'\n\n'.join(lines)}
 Path('dokk1.json').write_text(json.dumps(output,ensure_ascii=False,indent=2),encoding='utf-8')
 Path('dokk1.txt').write_text(output['display'],encoding='utf-8')
 print('Saved',len(results),'events')

if __name__=='__main__':main()
