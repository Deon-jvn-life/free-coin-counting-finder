#!/usr/bin/env python3
"""Geocode branch addresses with OpenStreetMap Nominatim. Polite: 1 request per second, identifying User-Agent,
results cached in tools/geocode_cache.json. Run: python3 tools/geocode.py
Rule: a pin is drawn only when Nominatim returns a building, shop, bank or house-level result whose name contains
the street number. Street-only or city-only matches are NOT used, and nothing is guessed."""
import json,os,re,time,urllib.parse,urllib.request
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE=os.path.join(ROOT,'tools','geocode_cache.json')
UA='free-coin-counting-finder/1.0 (hobby directory; data checks; contact via the project repository issues page)'
ABBR=[(r'\bRd\b\.?','Road'),(r'\bSt\b\.?','Street'),(r'\bAve\b\.?','Avenue'),(r'\bBlvd\b\.?','Boulevard'),(r'\bDr\b\.?','Drive'),(r'\bHwy\b\.?','Highway'),(r'\bPkwy\b\.?','Parkway'),(r'\bLn\b\.?','Lane'),(r'\bRte\b\.?','Route'),(r'\bS\.H\.','State Highway'),(r'\bN\.','North'),(r'\bS\.','South'),(r'\bW\.','West'),(r'\bE\.','East'),(r'\bTerr\b\.?','Terrace')]
def clean_street(s):
    s=re.sub(r',?\s*(Suite|Ste\.?|Room|Unit|Building)\s*#?[\w-]+.*$','',s,flags=re.I)
    s=re.sub(r'\s+(Suite|Ste)\s*#?\w+\.?$','',s,flags=re.I)
    return s.strip(' ,')
def expand(s):
    for a,b in ABBR: s=re.sub(a,b,s)
    return s
def query(b): return f"{clean_street(b['street'])}, {b['city']}, {b['state']} {b['zip']}".strip().replace(' ,',',')
def variants(b):
    st=clean_street(b['street']); ex=expand(st)
    out=[query(b),f"{st}, {b['city']}, {b['state']}"]
    if ex!=st: out+= [f"{ex}, {b['city']}, {b['state']} {b['zip']}".strip(),f"{ex}, {b['city']}, {b['state']}"]
    return list(dict.fromkeys(out))
def num(b):
    m=re.match(r'\d+',b['street']); return m.group(0) if m else None
def is_good(g,b):
    if not g or g.get('none'): return False
    if g.get('cls') in('highway','boundary','place') and g.get('type') not in('house',): return False
    n=num(b)
    return bool(n) and re.search(r'(^|[\s,])'+n+r'([\s,]|$)',g['osm']) is not None
def fetch(q,cache):
    key='q|'+q
    if key in cache: return cache[key]
    url='https://nominatim.openstreetmap.org/search?'+urllib.parse.urlencode({'q':q,'format':'jsonv2','limit':5,'countrycodes':'us'})
    time.sleep(1.1)
    try: r=json.load(urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':UA}),timeout=30))
    except Exception as e: print('ERR',q,e); return []
    cache[key]=[{'lat':float(x['lat']),'lon':float(x['lon']),'osm':x['display_name'],'type':x.get('type'),'cls':x.get('category')} for x in r]
    json.dump(cache,open(CACHE,'w'),indent=0,sort_keys=True)
    return cache[key]
def best(b,cache,fetch_ok=True):
    """Return the best acceptable result for a branch, or None."""
    for q in variants(b):
        key='q|'+q
        if key not in cache and not fetch_ok: continue
        for g in (fetch(q,cache) if fetch_ok else cache.get(key,[])):
            if is_good(g,b): return dict(g,query=q)
    return None
def main():
    cache=json.load(open(CACHE)) if os.path.exists(CACHE) else {}
    d=json.load(open(os.path.join(ROOT,'tools','data','institutions.json')))
    n=miss=0
    for i in d:
        for b in i['branches']:
            n+=1
            if not best(b,cache): miss+=1; print('NO PIN:',i['id'],b['name'],query(b))
    print('done',n,'branches;',miss,'without a safe match (no pin)')
if __name__=='__main__': main()
