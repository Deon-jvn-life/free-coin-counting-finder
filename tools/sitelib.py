"""Small helpers: page shell, robots.txt, sitemap.xml. Self-contained, no dependencies."""
import os,html as H,shutil,re
def esc(s): return H.escape(str(s),quote=True)
def ext(url,text=None): return f'<a href="{esc(url)}" rel="noopener">{esc(text or url)}</a>'
class Site:
    def __init__(s,root,base,brand,nav,footer_html,css,checked_iso,checked_human,site_name):
        s.root=root; s.out=os.path.join(root,'site'); s.base=base.rstrip('/'); s.brand=brand; s.nav=nav; s.footer=footer_html
        s.css=css; s.pages=[]; s.checked_iso=checked_iso; s.checked_human=checked_human; s.site_name=site_name
        if os.path.exists(s.out): shutil.rmtree(s.out)
        os.makedirs(s.out)
    def page(s,path,title,desc,body,current=None,head_extra='',foot_extra='',main_class=''):
        depth=path.count('/'); r='../'*depth
        nav=''.join(f'<li><a href="{r}{p}"{" aria-current=\"page\"" if (current==p) else ""}>{esc(t)}</a></li>' for p,t in s.nav)
        canon=s.base+'/'+path.replace('index.html','')
        og=f'<meta property="og:type" content="website"><meta property="og:site_name" content="{esc(s.site_name)}"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{canon}"><meta name="twitter:card" content="summary">'
        h=f'''<!doctype html>
<html lang="en-US"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)}</title><meta name="description" content="{esc(desc)}"><link rel="canonical" href="{canon}">{og}<link rel="stylesheet" href="{r}assets/style.css">{head_extra}</head><body>
<a class="skip" href="#main">Skip to main content</a>
<header class="site-header"><div class="frame header-inner"><a class="brand" href="{r}index.html">{esc(s.brand)}</a><nav aria-label="Main"><ul>{nav}</ul></nav></div></header>
<div class="notice"><div class="frame">Unofficial, independent guide. Not run by any bank or credit union. No sponsored links.</div></div>
<main id="main" class="frame {main_class}" tabindex="-1">
{body}
</main>
<footer class="site-footer"><div class="frame">{s.footer}<p>Facts last checked on {s.checked_human}.</p></div></footer>{foot_extra}
</body></html>'''
        for bad in ('\u2014','\u2013','&mdash;','&ndash;'): assert bad not in h,(path,bad)
        p=os.path.join(s.out,path); os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'w',encoding='utf-8').write(h); s.pages.append(path)
    def finish(s):
        open(os.path.join(s.out,'robots.txt'),'w').write('User-agent: *\nAllow: /\n\nSitemap: '+s.base+'/sitemap.xml\n')
        open(os.path.join(s.out,'sitemap.xml'),'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{s.base}/{p.replace("index.html","")}</loc><lastmod>{s.checked_iso}</lastmod></url>\n' for p in sorted(s.pages))+'</urlset>\n')
