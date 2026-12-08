#!/usr/bin/env python3
"""Checks the built site: internal links and fragments, HTML basics, and (unless --no-external) every external link.
Run: python3 tools/verify.py [--no-external]. 403 from a site that blocks bots is reported as 'blocked', not as a failure."""
import os,re,sys,subprocess,html
from html.parser import HTMLParser
from concurrent.futures import ThreadPoolExecutor
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SITE=os.path.join(ROOT,'site')
VOID={'meta','link','br','hr','img','input','source','area','base','col','embed','track','wbr'}
class P(HTMLParser):
    def __init__(s): super().__init__(); s.stack=[];s.ids=[];s.links=[];s.errors=[];s.h1=0;s.title='';s.meta={};s.canon=None;s.labels=set();s.fields=[];s.in_title=False;s.imgs_no_alt=0;s.lang=None
    def handle_starttag(s,t,a):
        d=dict(a)
        if t=='html': s.lang=d.get('lang')
        if t not in VOID: s.stack.append(t)
        if 'id' in d: s.ids.append(d['id'])
        if t=='h1': s.h1+=1
        if t=='title': s.in_title=True
        if t=='meta' and d.get('name'): s.meta[d['name']]=d.get('content','')
        if t=='meta' and d.get('property'): s.meta[d['property']]=d.get('content','')
        if t=='link' and d.get('rel')=='canonical': s.canon=d.get('href')
        if t=='a' and d.get('href'): s.links.append(d['href'])
        if t in('link','script') and (d.get('href') or d.get('src')): s.links.append(d.get('href') or d.get('src'))
        if t=='label' and d.get('for'): s.labels.add(d['for'])
        if t in('select','input','textarea') and d.get('type')!='hidden': s.fields.append((t,d.get('id'),d.get('aria-label')))
        if t=='img' and 'alt' not in d: s.imgs_no_alt+=1
    def handle_endtag(s,t):
        if t in VOID: return
        if t=='title': s.in_title=False
        if not s.stack or s.stack[-1]!=t: s.errors.append(f'unexpected </{t}> (open: {s.stack[-3:]})'); 
        if t in s.stack:
            while s.stack and s.stack.pop()!=t: pass
    def handle_data(s,d):
        if s.in_title: s.title+=d
problems=[];pages={};ext={}
for dp,_,fs in os.walk(SITE):
    for f in fs:
        if f.endswith('.html'):
            path=os.path.join(dp,f); rel=os.path.relpath(path,SITE); src=open(path,encoding='utf-8').read()
            p=P(); p.feed(src); pages[rel]=(p,src)
            if p.stack: p.errors.append('unclosed: '+str(p.stack))
            for e in p.errors: problems.append(f'{rel}: {e}')
            if not p.title.strip(): problems.append(f'{rel}: no title')
            if not p.meta.get('description'): problems.append(f'{rel}: no meta description')
            if not p.canon: problems.append(f'{rel}: no canonical')
            if not p.meta.get('og:title'): problems.append(f'{rel}: no og:title')
            if p.lang!='en-US': problems.append(f'{rel}: lang is {p.lang}')
            if p.h1!=1: problems.append(f'{rel}: {p.h1} h1 elements')
            if len(p.ids)!=len(set(p.ids)): problems.append(f'{rel}: duplicate ids')
            if p.imgs_no_alt: problems.append(f'{rel}: img without alt')
            for t,i,al in p.fields:
                if not (i in p.labels or al): problems.append(f'{rel}: form field {t} id={i} has no label')
            if re.search('[\u2013\u2014]',src): problems.append(f'{rel}: dash character found')
            if 'On this page' in src: problems.append(f'{rel}: has an On this page box')
            for l in p.links:
                if re.match(r'https?://',l): ext.setdefault(l,[]).append(rel)
                elif l.startswith(('mailto:','tel:','javascript:')): pass
                else: pass
# internal links
def resolve(rel,l):
    l=l.split('?')[0]; frag=None
    if '#' in l: l,frag=l.split('#',1)
    if l=='' : tgt=rel
    elif l.startswith('/'): tgt=l.lstrip('/')
    else: tgt=os.path.normpath(os.path.join(os.path.dirname(rel),l))
    if tgt.endswith('/') or tgt=='': tgt=tgt+'index.html'
    return tgt,frag
n_int=0
for rel,(p,src) in pages.items():
    for l in p.links:
        if re.match(r'https?://|mailto:|tel:|javascript:',l): continue
        n_int+=1; tgt,frag=resolve(rel,l)
        full=os.path.join(SITE,tgt)
        if not os.path.exists(full): problems.append(f'{rel}: broken internal link {l} -> {tgt}'); continue
        if frag and tgt.endswith('.html'):
            ids=pages[tgt][0].ids if tgt in pages else []
            if frag not in ids: problems.append(f'{rel}: missing fragment #{frag} in {tgt}')
print(f'{len(pages)} pages, {n_int} internal links checked')
# every sitemap URL exists
sm=open(os.path.join(SITE,'sitemap.xml')).read()
for loc in re.findall(r'<loc>https?://[^/]+/(.*?)</loc>',sm):
    t=(loc+'index.html') if (loc=='' or loc.endswith('/')) else loc
    if not os.path.exists(os.path.join(SITE,t)): problems.append(f'sitemap: {loc} missing')
if '--no-external' not in sys.argv:
    UA='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36'
    def chk(u):
        u2=html.unescape(u)
        r=subprocess.run(['curl','-sL','-A',UA,'-m','30','-o','/dev/null','-w','%{http_code}',u2],capture_output=True,text=True)
        code=r.stdout.strip()[-3:]
        if code in('000',''):
            r=subprocess.run(['curl','-sL','-A',UA,'-m','30','--http1.1','-o','/dev/null','-w','%{http_code}',u2],capture_output=True,text=True); code=r.stdout.strip()[-3:]
        return u,code
    # the site's own canonical/Open Graph URLs use the placeholder BASE and are not live before deployment
    own=[u for u in ext if 'free-coin-counting-finder.vercel.app' in u]
    with ThreadPoolExecutor(8) as ex: res=list(ex.map(chk,sorted(u for u in ext if u not in own)))
    ok=[];blocked=[];bad=[]
    for u,c in res:
        (ok if c[0] in '23' else blocked if c in('403','429','503') else bad).append((u,c))
    print(f'external links: {len(res)} unique, {len(ok)} ok (2xx/3xx), {len(blocked)} blocked by bot protection (403/429/503), {len(bad)} failed')
    for u,c in blocked: print('  blocked',c,u)
    for u,c in bad: print('  FAILED',c,u); problems.append(f'external {c}: {u} (on {ext[u][0]})')
if problems:
    print('PROBLEMS:'); [print(' -',x) for x in problems]; sys.exit(1)
print('OK: no problems')
