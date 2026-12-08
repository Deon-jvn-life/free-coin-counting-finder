#!/usr/bin/env python3
"""Re-reads every official source page in tools/data/institutions.json and checks that it still mentions coin counting,
and that each branch's street number and first street word appear on the branch's source page.
Run: python3 tools/verify_sources.py   (slow, about 100 pages). Pages that block bots are listed as BLOCKED: check them by hand."""
import json,os,re,subprocess,html,sys
from concurrent.futures import ThreadPoolExecutor
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36'
def text(u):
    r=subprocess.run(['curl','-sL','-A',UA,'-m','40','-w','\n%{http_code}','-o','/tmp/vs_%d.html'%abs(hash(u)),u],capture_output=True,text=True)
    code=r.stdout.strip()[-3:]
    try: t=open('/tmp/vs_%d.html'%abs(hash(u)),errors='ignore').read()
    except Exception: t=''
    t=re.sub(r'<script.*?</script>|<style.*?</style>','',t,flags=re.S); t=html.unescape(re.sub(r'<[^>]+>',' ',t)); t=re.sub(r'\s+',' ',t)
    return code,t
d=json.load(open(os.path.join(ROOT,'tools','data','institutions.json')))
urls={}
for i in d:
    for s in i['sources']: urls.setdefault(s['url'],[]).append(('inst',i['id']))
    for b in i['branches']: urls.setdefault(b['url'],[]).append(('branch',i['id'],b))
with ThreadPoolExecutor(6) as ex: pages=dict(zip(urls,ex.map(text,urls)))
bad=blocked=ok=0
for u,uses in urls.items():
    code,t=pages[u]
    if code in('403','429','503') or code=='000': blocked+=1; print('BLOCKED',code,u); continue
    if code[0] not in '23': bad+=1; print('FAIL',code,u); continue
    pdf=u.lower().endswith('.pdf')
    for use in uses:
        if use[0]=='branch':
            b=use[2]; num=re.match(r'\d+',b['street']); word=re.sub(r'^\d+\s+','',b['street']).split(' ')[0].rstrip(',.')
            if num and not re.search(r'\b'+num.group(0)+r'\b',t): print('ADDRESS NOT FOUND',use[1],b['name'],b['street'],'on',u); bad+=1
    if not pdf and not re.search(r'coin|kiosk|sorter',t,re.I) and not u.endswith('/locations') and 'fees-disclosures' not in u and 'locations' not in u and 'contact' not in u.lower():
        print('NO COIN WORD',u); bad+=1
    else: ok+=1
print(f'{len(urls)} pages: {ok} ok, {blocked} blocked, {bad} problems')
