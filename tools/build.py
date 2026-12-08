#!/usr/bin/env python3
"""Build the Free Coin Counting Finder into site/. Run: python3 tools/build.py
Data lives in tools/data/institutions.json (facts) and tools/geocode_cache.json (map coordinates)."""
import json,os,re,shutil,sys
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE); sys.path.insert(0,HERE)
from sitelib import Site,esc,ext
BASE='https://free-coin-counting-finder.vercel.app'   # change this one line when the real address is known
SITE_NAME='Free Coin Counting Finder'
CHECKED_ISO='2026-12-03'; CHECKED='3 December 2026'
STATES={'AL':'Alabama','AK':'Alaska','AZ':'Arizona','AR':'Arkansas','CA':'California','CO':'Colorado','CT':'Connecticut','DE':'Delaware','DC':'District of Columbia','FL':'Florida','GA':'Georgia','HI':'Hawaii','ID':'Idaho','IL':'Illinois','IN':'Indiana','IA':'Iowa','KS':'Kansas','KY':'Kentucky','LA':'Louisiana','ME':'Maine','MD':'Maryland','MA':'Massachusetts','MI':'Michigan','MN':'Minnesota','MS':'Mississippi','MO':'Missouri','MT':'Montana','NE':'Nebraska','NV':'Nevada','NH':'New Hampshire','NJ':'New Jersey','NM':'New Mexico','NY':'New York','NC':'North Carolina','ND':'North Dakota','OH':'Ohio','OK':'Oklahoma','OR':'Oregon','PA':'Pennsylvania','RI':'Rhode Island','SC':'South Carolina','SD':'South Dakota','TN':'Tennessee','TX':'Texas','UT':'Utah','VT':'Vermont','VA':'Virginia','WA':'Washington','WV':'West Virginia','WI':'Wisconsin','WY':'Wyoming'}
def slug(code): return STATES[code].lower().replace(' ','-')
ACCESS={'anyone':'Non-members can use it','members':'Members or customers only','not_stated':'Who can use it: not stated on the official page'}
COST={'free':'Free','free_members':'Free for members','nonmember_fee':'Free for members, fee for non-members','fee':'Fee for everyone','not_stated':'Fee: not stated on the official page'}
ACCESS_CLASS={'anyone':'good','members':'','not_stated':'unk'}
COST_CLASS={'free':'good','free_members':'good','nonmember_fee':'fee','fee':'fee','not_stated':'unk'}

INST=json.load(open(os.path.join(HERE,'data','institutions.json'),encoding='utf-8'))
GEO=json.load(open(os.path.join(HERE,'geocode_cache.json'))) if os.path.exists(os.path.join(HERE,'geocode_cache.json')) else {}
from geocode import best,query
for i in INST:
    for b in i['branches']:
        b['geo']=best(b,GEO,fetch_ok=False)
CSS=open(os.path.join(HERE,'style.css')).read()
NAV=[('index.html','Home'),('map/index.html','Map'),('states/index.html','By state'),('coinstar-alternatives/index.html','Coinstar alternatives'),('how-to-roll-coins/index.html','Roll coins'),('check-before-you-drive/index.html','Check before you go'),('about/index.html','About and method')]
FOOT='<p><strong>Free Coin Counting Finder</strong> is unofficial. Always call the branch before you drive. <a href="{r}about/index.html">How this was checked</a> | Map data &copy; <a href="https://www.openstreetmap.org/copyright" rel="noopener">OpenStreetMap</a> contributors.</p>'
site=Site(ROOT,BASE,SITE_NAME,NAV,FOOT.replace('{r}','/'),CSS,CHECKED_ISO,CHECKED,SITE_NAME)
# footer links must work from any depth: use root-absolute path (the site is served from the domain root)

def inst_states(i): return i['states']
def by_state(code): return [i for i in INST if code in i['states']]
def state_branches(i,code): return [b for b in i['branches'] if b['state']==code]
def addr(b): return f"{b['street']}, {b['city']}, {b['state']}"+(f" {b['zip']}" if b['zip'] else '')
def chips(i):
    return f'<ul class="chips"><li class="chip {ACCESS_CLASS[i["access"]]}">{esc(ACCESS[i["access"]])}</li><li class="chip {COST_CLASS[i["cost"]]}">{esc(COST[i["cost"]])}</li></ul>'
def srcs(i):
    return '; '.join(ext(s['url'],s['label']) for s in i['sources'])

def inst_card(i,code,r):
    bs=state_branches(i,code)
    h=f'<article class="card" id="{i["id"]}"><h3>{esc(i["name"])}</h3>{chips(i)}<dl>'
    h+=f'<dt>Type</dt><dd>{esc(i["kind"])}. {esc(i["machine"])}.</dd>'
    h+=f'<dt>Who can use it</dt><dd>{esc(i["who"])}</dd>'
    h+=f'<dt>Fee</dt><dd>{esc(i["fee"])}</dd>'
    h+=f'<dt>Rolled coins</dt><dd>{esc(i["rolled"])}</dd>'
    # where
    if bs:
        items=''.join(f'<li><strong>{esc(b["name"])}</strong>: {esc(addr(b))}'+(f' <span class="src">({esc(b["note"])})</span>' if b['note'] else '')+(' <span class="src">(no map pin yet)</span>' if not b['geo'] else '')+'</li>' for b in bs)
        if len(bs)>8: where=f'<details><summary>{len(bs)} branches listed on the official page</summary><ul class="branches">{items}</ul></details>'
        else: where=f'<ul class="branches">{items}</ul>'
        h+=f'<dt>Where</dt><dd>{where}<p class="src">Find your nearest branch: {ext(i["finder"],"official branch page")}</p></dd>'
    else:
        h+=f'<dt>Where</dt><dd>The official page does not give street addresses for this one, so it is not on the map. Use the institution\'s own branch finder: {ext(i["finder"],"official page")}.</dd>'
    h+=f'<dt>Official sources</dt><dd>{srcs(i)}</dd>'
    h+=f'<dt>Last checked</dt><dd>{CHECKED}</dd></dl>'
    h+=f'<blockquote class="quote">{esc(i["evidence"])}</blockquote>'
    if i['notes']: h+=f'<p>{esc(i["notes"])}</p>'
    h+='</article>'
    return h

# ---------- map data ----------
LOC=[]
for i in INST:
    for b in i['branches']:
        if b['geo']:
            LOC.append(dict(id=i['id'],name=i['name'],branch=b['name'],street=b['street'],city=b['city'],state=b['state'],zip=b['zip'],lat=round(b['geo']['lat'],6),lon=round(b['geo']['lon'],6),access=i['access'],cost=i['cost'],page=f"/states/{slug(b['state'])}/index.html#{i['id']}"))
os.makedirs(os.path.join(site.out,'assets'),exist_ok=True)
open(os.path.join(site.out,'assets','locations.js'),'w').write('window.COIN_LOCATIONS='+json.dumps(LOC,separators=(',',':'))+';')
shutil.copy(os.path.join(HERE,'style.css'),os.path.join(site.out,'assets','style.css'))
shutil.copy(os.path.join(HERE,'map.js'),os.path.join(site.out,'assets','map.js'))
shutil.copytree(os.path.join(HERE,'vendor','leaflet'),os.path.join(site.out,'assets','leaflet'))
LEAF_HEAD=lambda r:f'<link rel="stylesheet" href="{r}assets/leaflet/leaflet.css">'
LEAF_FOOT=lambda r:f'<script src="{r}assets/leaflet/leaflet.js"></script><script src="{r}assets/locations.js"></script><script src="{r}assets/map.js"></script>'

n_inst=len(INST); n_states=len({s for i in INST for s in i['states']}); n_loc=sum(len(i['branches']) for i in INST); n_pins=len(LOC)
free_open=[i for i in INST if i['access']=='anyone' and i['cost']=='free']
nonmember=[i for i in INST if i['access']=='anyone']
CS_US='https://www.coinstar.com/helpcenter/'; CS_CA='https://coinstar.ca/helpcentre'

# ---------- home ----------
state_items=''
for code in sorted(STATES,key=lambda c:STATES[c]):
    n=len(by_state(code))
    cls='' if n else ' class="none"'
    label=f'{n} listed' if n else 'none verified yet'
    state_items+=f'<li{cls}><a href="states/{slug(code)}/index.html"><span>{esc(STATES[code])}</span><span class="count">{label}</span></a></li>'
home=f'''<h1>Where can I turn loose coins into cash without paying Coinstar's fee?</h1>
<p class="checked">Facts last checked on {CHECKED}</p>
<div class="answer"><p><strong>Short answer:</strong> often at a credit union or bank where you already have an account. Many of them have a coin machine that is free for members. A few let anyone use it, and some charge people who are not members a fee.</p>
<p>Coinstar's own help page says its cash fee "may include a service fee of up to 15.9% of the transaction amount plus a transaction fee of up to $0.99", and that the exact fee is shown before you start. It also says most US locations offer eGift card options with a 0% fee. ({ext(CS_US,"Coinstar help center")}, checked {CHECKED}.)</p></div>
<p class="lead">This site lists {n_inst} banks and credit unions in {n_states} states where an official page says there is a coin machine or coin counting service. Each entry shows who can use it, what it costs, whether rolled coins are taken, and a link to the official page that says so.</p>
<h2>Find your state</h2>
<p>Choose a state to see the verified banks and credit unions there.</p>
<div class="js-only"><p><label for="state-q"><strong>Type to narrow the list of states</strong></label><br><input id="state-q" type="search" autocomplete="off"></p><p id="state-q-status" class="src" role="status" aria-live="polite"></p></div>
<ul class="grid" id="state-list">{state_items}</ul>
<h2>Map of verified locations</h2>
<p>The map shows {n_pins} branches that have a street address on an official page. Every pin is also in the state lists, so the map is optional. <a href="map/index.html">Open the full map with filters</a>.</p>
<div class="map-wrap"><div id="map" aria-hidden="false"></div><noscript><p class="card">The map needs JavaScript. The state lists above and the <a href="map/index.html">map page</a> list every location in plain text.</p></noscript></div>
<h2>What the official pages say</h2>
<ul>
<li><strong>Free and open to non-members:</strong> {", ".join(esc(i["name"]) for i in free_open) or "none yet"}.</li>
<li><strong>Open to non-members for a fee:</strong> {len([i for i in nonmember if i['cost']!='free'])} listed (the fee is usually 5% to 10%, but check each entry).</li>
<li><strong>Members or customers only:</strong> {len([i for i in INST if i['access']=='members'])} listed. Ask the credit union what it takes to join.</li>
<li><strong>Not stated on the official page:</strong> {len([i for i in INST if i['access']=='not_stated'])} listed. These have a machine but the page does not say who can use it, so call first.</li>
</ul>
<h2>Before you drive</h2>
<p>Machines get moved, broken, or reserved for members. Read <a href="check-before-you-drive/index.html">how to check before you drive there</a>, or read how <a href="coinstar-alternatives/index.html">other options compare with Coinstar</a>.</p>'''
site.page('index.html','Free Coin Counting Finder: cash in coins without the Coinstar fee',f'Verified banks and credit unions with coin machines in {n_states} states, who can use them, and what they cost. Each entry links to an official page.',home,current='index.html',head_extra=LEAF_HEAD(''),foot_extra=LEAF_FOOT(''))

# ---------- map page ----------
st_opts=''.join(f'<option value="{c}">{esc(STATES[c])}</option>' for c in sorted({b["state"] for i in INST for b in i["branches"] if b["geo"]},key=lambda c:STATES[c]))
rows=''
for i in INST:
    for b in i['branches']:
        if not b['geo']: continue
        rows+=f'<tr data-row data-state="{b["state"]}" data-access="{i["access"]}" data-cost="{i["cost"]}"><td><a href="../states/{slug(b["state"])}/index.html#{i["id"]}">{esc(i["name"])}</a></td><td>{esc(b["name"])}</td><td>{esc(addr(b))}</td><td>{esc(ACCESS[i["access"]])}</td><td>{esc(COST[i["cost"]])}</td><td>{ext(b["url"],"Official page")}</td></tr>'
unmapped=''.join(f'<li><a href="../states/{slug(i["states"][0])}/index.html#{i["id"]}">{esc(i["name"])}</a> ({", ".join(i["states"])}): {esc(i["machine"])}</li>' for i in INST if not any(b['geo'] for b in i['branches']))
mp=f'''<h1>Map of verified coin counting locations</h1>
<p class="checked">Facts last checked on {CHECKED}</p>
<p class="prose">Pins appear only where an official page gives a street address for a branch with a coin machine or coin counting service. The same facts are in the table below the map and on the <a href="../states/index.html">by-state pages</a>, so you do not need the map to use this site. Pin positions come from OpenStreetMap address search and are only close, so use the address, not the pin, for directions.</p>
<form class="filters js-only" onsubmit="return false" aria-label="Map filters">
<label for="f-state">State<select id="f-state"><option value="">All states</option>{st_opts}</select></label>
<label for="f-access">Who can use it<select id="f-access"><option value="">Anyone listed</option><option value="anyone">Non-members can use it</option><option value="members">Members or customers only</option><option value="not_stated">Not stated on the official page</option></select></label>
<label for="f-cost">Cost<select id="f-cost"><option value="">Any</option><option value="free">Free (for whoever may use it)</option><option value="free_members">Free for members</option><option value="nonmember_fee">Free for members, fee for non-members</option><option value="fee">Fee for everyone</option><option value="not_stated">Not stated on the official page</option></select></label>
<button type="button" id="f-reset" class="secondary">Show all</button></form>
<p id="map-status" class="status" role="status" aria-live="polite"></p>
<div class="map-wrap"><div id="map"></div><noscript><p class="card">The interactive map needs JavaScript. The table below and the <a href="../states/index.html">by-state pages</a> have everything the map shows.</p></noscript></div>
<p id="no-match" hidden class="card">No locations match these filters. Choose "Show all" to start again.</p>
<h2>All mapped locations</h2>
<div class="table-wrap"><table><caption>Branches with a verified address ({n_pins} of {n_loc})</caption><thead><tr><th scope="col">Institution</th><th scope="col">Branch</th><th scope="col">Address</th><th scope="col">Who can use it</th><th scope="col">Cost</th><th scope="col">Source</th></tr></thead><tbody>{rows}</tbody></table></div>
<h2>Verified, but not on the map</h2>
<p>These institutions have a coin service on an official page, but the page does not give street addresses for the branches.</p>
<ul>{unmapped}</ul>'''
site.page('map/index.html','Map of free coin counting locations | Free Coin Counting Finder','Interactive map of banks and credit unions with verified coin machines. Filter by state, who can use it, and cost. Works without JavaScript through the table and state pages.',mp,current='map/index.html',head_extra=LEAF_HEAD('../'),foot_extra=LEAF_FOOT('../'))

# ---------- state index + state pages ----------
si=''.join(f'<li{"" if by_state(c) else " class=\"none\""}><a href="{slug(c)}/index.html"><span>{esc(STATES[c])}</span><span class="count">{(str(len(by_state(c)))+" listed") if by_state(c) else "none verified yet"}</span></a></li>' for c in sorted(STATES,key=lambda c:STATES[c]))
site.page('states/index.html','Coin counting by state | Free Coin Counting Finder','Pick a state to see banks and credit unions with a verified coin machine, who can use it, and the fee.',f'<h1>Coin counting by state</h1><p class="checked">Facts last checked on {CHECKED}</p><p class="prose">{n_inst} institutions across {n_states} states have an entry. A state that says "none verified yet" is not proof that no machine exists. It only means no official page was checked there yet. See <a href="../check-before-you-drive/index.html">how to check before you drive</a>.</p><ul class="grid">{si}</ul>',current='states/index.html')
for code in STATES:
    name=STATES[code]; lst=by_state(code)
    if lst:
        cards=''.join(inst_card(i,code,'../../') for i in lst)
        locs=sum(len(state_branches(i,code)) for i in lst)
        intro=f'<p class="prose">{len(lst)} institution{"s" if len(lst)!=1 else ""} with an official page that mentions a coin machine or coin counting service. {locs} branch{"es" if locs!=1 else ""} with a street address.</p>'
        desc=f'Banks and credit unions in {name} with a verified coin machine or coin counting service, who can use it, the fee, and an official source link.'
        body=f'<p class="crumbs"><a href="../index.html">All states</a></p><h1>Free coin counting in {esc(name)}</h1><p class="checked">Facts last checked on {CHECKED}</p>{intro}{cards}<p class="prose">Not on the list? Read <a href="../../check-before-you-drive/index.html">how to check before you drive</a> and <a href="../../how-to-roll-coins/index.html">how to roll coins</a>, which most banks will take at the counter.</p>'
    else:
        desc=f'No verified coin machine entries for {name} yet. Tips for finding one and what to ask before you drive.'
        body=f'<p class="crumbs"><a href="../index.html">All states</a></p><h1>Coin counting in {esc(name)}</h1><p class="checked">Facts last checked on {CHECKED}</p><div class="card"><p><strong>No verified entries for {esc(name)} yet.</strong> No official bank or credit union page in {esc(name)} has been checked and confirmed here. That does not mean there are none.</p></div><h2>How to find one</h2><ol><li>Check your own bank or credit union first. Look at its website for "coin counting", "coin machine" or "coin kiosk", or call a branch.</li><li>Ask about membership. Many credit unions only let members use the machine, and some let anyone use it for a fee.</li><li>Read <a href="../../check-before-you-drive/index.html">how to check before you drive there</a>.</li><li>If you would rather not wait, <a href="../../how-to-roll-coins/index.html">roll the coins yourself</a>. Many branches take rolled coins at the counter for customers.</li><li>Compare with <a href="../../coinstar-alternatives/index.html">Coinstar and its fees</a>.</li></ol><p>If you know an official page that lists a coin machine in {esc(name)}, see <a href="../../about/index.html">how to send a correction</a>.</p>'
    site.page(f'states/{slug(code)}/index.html',f'Free coin counting in {name} | Free Coin Counting Finder',desc,body,current='states/index.html')

# ---------- Coinstar alternatives ----------
alt_free=''.join(f'<li><a href="../states/{slug(i["states"][0])}/index.html#{i["id"]}">{esc(i["name"])}</a> ({", ".join(i["states"])}): {esc(i["fee"])}</li>' for i in free_open)
alt_fee=''.join(f'<li><a href="../states/{slug(i["states"][0])}/index.html#{i["id"]}">{esc(i["name"])}</a> ({", ".join(i["states"])}): {esc(i["fee"])}</li>' for i in nonmember if i['cost']!='free')
alt=f'''<h1>Coinstar alternatives</h1>
<p class="checked">Facts last checked on {CHECKED}</p>
<div class="prose">
<h2>What Coinstar says it costs</h2>
<p>From {ext(CS_US,"Coinstar's US help center")}, read on {CHECKED}:</p>
<blockquote class="quote">"If you decide to turn your coins into cash, applicable fees are displayed before your transaction begins. Fees may vary by location and may include a service fee of up to 15.9% of the transaction amount plus a transaction fee of up to $0.99."</blockquote>
<blockquote class="quote">"Most locations in the United States offer eGift Card options with a 0% fee"</blockquote><p>The page adds that eGift Card fees vary by retailer, brand, and location.</p>
<blockquote class="quote">"You do not pay a fee. However, Coinstar retains a 10% processing fee from your donation amount for national charities and a 7.5% processing fee for regional charities."</blockquote>
<p>For Canada, {ext(CS_CA,"Coinstar Canada's help centre")} says: "there is a 12.90% processing fee. Fees may vary by location." (checked {CHECKED}). This site has not verified any Canadian bank or credit union machines yet.</p>
<p class="src">Coinstar's website blocks some automated page checks. The quotes above were read from the live pages on {CHECKED}. Fees change, so read the screen at the kiosk before you start.</p>
<h2>Other ways to cash in coins</h2>
<h3>1. Use your own bank or credit union</h3>
<p>This is usually the cheapest. Many credit unions give members a free machine (see the <a href="../states/index.html">state pages</a>). A machine that is free for members often still takes non-members for a fee, and the fee on this site's entries ranges from 5% to 10% where the official page states it.</p>
<h3>2. Free and open to anyone</h3>
<p>Only entries where an official page says non-members can use it and there is no fee:</p>
<ul>{alt_free or "<li>None verified yet.</li>"}</ul>
<h3>3. Open to non-members for a fee</h3>
<p>Often cheaper than Coinstar, but you pay something:</p>
<ul>{alt_fee}</ul>
<h3>4. Roll the coins yourself</h3>
<p>Counting and rolling takes time, but it needs no machine. See <a href="../how-to-roll-coins/index.html">how to roll coins</a>. Bank rules on rolled coins differ, especially for non-customers.</p>
<h3>5. Coinstar eGift card or charity</h3>
<p>If you do not need cash, Coinstar's own page says the eGift card route has a 0% fee at most US locations. You get a card for a store, not cash. Donating costs you a 10% or 7.5% processing fee, according to Coinstar.</p>
<h2>A note on credit union kiosks that are Coinstar machines</h2>
<p>Some credit unions put Coinstar-made machines in their branches. They are not the same as the grocery store kiosks. For example, {esc("State Employees' Credit Union (North Carolina)")} says its kiosks are "Free service available to members only", and EdFed in Miami says its kiosks are free to its members. Read the entry for the fee that applies to non-members.</p>
</div>'''
site.page('coinstar-alternatives/index.html','Coinstar alternatives: cash in coins for less | Free Coin Counting Finder','Coinstar fees from its own help pages, and cheaper ways to turn coins into cash: credit union machines, rolled coins, and eGift cards.',alt,current='coinstar-alternatives/index.html')

# ---------- Rolling ----------
MINT='https://kids.usmint.gov/resources/coin-activities/coin-count-n-roll'; FED='https://www.frbservices.org/resources/financial-services/fedcash-services-resources/depositing-ordering/coin-depositing-ordering/'
rolled_rows=''.join(f'<tr><td><a href="../states/{slug(i["states"][0])}/index.html#{i["id"]}">{esc(i["name"])}</a> ({", ".join(i["states"])})</td><td>{esc(i["rolled"])}</td></tr>' for i in INST if not i['rolled'].startswith('Not stated'))
roll=f'''<h1>How to roll coins, and which banks take rolled coins</h1>
<p class="checked">Facts last checked on {CHECKED}</p>
<div class="prose">
<h2>How many coins go in a roll</h2>
<p>The US Mint's classroom page ({ext(MINT,"Coin Count n' Roll")}) lists the standard full rolls:</p>
</div>
<div class="table-wrap"><table><caption>Standard full rolls (US Mint)</caption><thead><tr><th scope="col">Coin</th><th scope="col">Coins per roll</th><th scope="col">Value of a full roll</th><th scope="col">Colour on bank bag tags (Federal Reserve)</th></tr></thead><tbody>
<tr><td>Penny (1 cent)</td><td>50</td><td>$0.50</td><td>Red</td></tr>
<tr><td>Nickel (5 cents)</td><td>40</td><td>$2.00</td><td>Blue</td></tr>
<tr><td>Dime (10 cents)</td><td>50</td><td>$5.00</td><td>Green</td></tr>
<tr><td>Quarter (25 cents)</td><td>40</td><td>$10.00</td><td>Orange</td></tr></tbody></table></div>
<div class="prose">
<p>The colours in the last column are the bag tag colours that the Federal Reserve lists for deposits and orders ({ext(FED,"Federal Reserve FedCash Services, coin depositing and ordering")}). That page is about banks sending coin to the Federal Reserve, not about the paper wrappers you buy. Paper wrappers often use similar colours, but this site has not checked that on an official page. <strong>Go by the coin name and dollar amount printed on the wrapper.</strong> The US Mint page says each wrapper is labeled with the coin and what a full roll is worth.</p>
<h2>Steps</h2>
<ol><li>Get wrappers. The Mint page says you can get them at a local bank or online.</li><li>Sort by coin. Keep half dollars and dollar coins separate. The Mint page says you may not have enough of those to fill a roll.</li><li>Fill each wrapper until it is almost full, leaving a little paper to fold over each end. Close both ends.</li><li>Count only full rolls. Keep partly full rolls until you have more coins.</li><li>Write your name and account number on each roll if the bank asks for it. One bank on this site asks for that (see the table below).</li><li>Take the rolls to the teller. The Mint page says most banks will take coin rolls and exchange them for bills, or you can deposit the money.</li></ol>
<h2>Do not roll these</h2>
<p>Take out dirt, paper clips, screws and foreign coins first. The Federal Reserve page says it accepts only genuine, current US coin and does not accept foreign, bent, partial or contaminated coin. Some machines on this site's pages also refuse Eisenhower dollars (DuPont Community Credit Union says it does not take them, and Coinstar says the same). The Federal Reserve says it does not provide pennies or any coin directly to consumers.</p>
<h2>A note on pennies</h2>
<p>The Federal Reserve page says the US Treasury decided to end production of new pennies, so how easy it is to deposit or order pennies may differ by location. The page does not say banks must refuse your pennies. Ask your branch.</p>
<h2>Which banks and credit unions take rolled coins?</h2>
<p>Rules differ, and most official pages do not say. Where an official page does say, it is in this table:</p>
</div>
<div class="table-wrap"><table><caption>What official pages say about rolled coins</caption><thead><tr><th scope="col">Institution</th><th scope="col">Rolled coin policy</th></tr></thead><tbody>{rolled_rows}</tbody></table></div>
<div class="prose"><p>For every other bank, ask. Rules for non-customers differ, so ask first, and see <a href="../check-before-you-drive/index.html">how to check before you drive there</a>.</p></div>'''
site.page('how-to-roll-coins/index.html','How to roll coins and which banks take them | Free Coin Counting Finder','Coin roll sizes from the US Mint, wrapper colour notes from the Federal Reserve, and what banks and credit unions say about rolled coins.',roll,current='how-to-roll-coins/index.html')

# ---------- Check before you drive ----------
chk=f'''<h1>How to check before you drive there</h1>
<p class="checked">Facts last checked on {CHECKED}</p>
<div class="prose">
<p>Coin machines are easy to find on a website and hard to find working. These checks take five minutes and can save a trip. Each example below comes from an official page on this site.</p>
<h2>1. Call the branch you plan to use</h2>
<p>Ask: "Is the coin machine working today, and until what time?" Machines break and get moved. For example, HFS Federal Credit Union's page said on {CHECKED} that its Hilo machine was "temporarily unavailable".</p>
<h2>2. Ask who can use it</h2>
<ul><li><strong>Members only:</strong> for example Visions Federal Credit Union and DuPont Community Credit Union (DCCU). Ask what it takes to join and whether you can join the same day.</li><li><strong>Anyone:</strong> Wings Credit Union in Colorado says its coin counter is free for members and non-members.</li><li><strong>Anyone for a fee:</strong> many credit unions charge non-members. Fees on this site's entries run from 5% to 10%.</li></ul>
<h2>3. Ask about the fee and any limit</h2>
<ul><li>Austin Federal Credit Union: free if the money goes into your account there, 1% if less than half is deposited.</li><li>Avadian Credit Union in Alabama: no charge on the first $200 each year, then 10% over $200.</li><li>Michigan United Credit Union: up to $50 in coins a month free for members, then 4%.</li><li>Liberty Bank: no fee up to $250, then 1% of the whole amount.</li></ul>
<h2>4. Ask about days and times</h2>
<ul><li>Space Coast Credit Union's Palm Springs branch page says the coin machine is not available on Saturdays.</li><li>Securityplus Federal Credit Union says its coin machine service is unavailable on the first business day of each month and stops an hour before closing.</li><li>Austin Federal Credit Union takes loose coin in the lobby only, not the drive-thru.</li></ul>
<h2>5. Ask what the machine will not take</h2>
<p>Clean, dry, US coin only. Remove paper clips, screws and foreign coins. DuPont Community Credit Union says its machine takes all US coin except Eisenhower dollars. Austin FCU asks for coins in a wide-mouthed plastic container, not a bottle or glass.</p>
<h2>6. Ask how you get paid</h2>
<p>Most machines print a receipt or voucher. You then take it to a teller for cash or a deposit. Some, such as P1FCU, say the slip must be processed at the same branch that printed it. Bring your ID and, if you want a deposit, your account details.</p>
<h2>7. If there is no machine</h2>
<p>Ask whether the teller takes rolled coins and how many rolls. Gold Coast Federal Credit Union, for example, takes up to 15 rolls per member in its lobby. See <a href="../how-to-roll-coins/index.html">how to roll coins</a>.</p>
</div>'''
site.page('check-before-you-drive/index.html','How to check before you drive to a coin machine | Free Coin Counting Finder','A short checklist: call ahead, ask who can use it, ask about fees and limits, days and hours, and what coins are refused. Examples from official bank and credit union pages.',chk,current='check-before-you-drive/index.html')

# ---------- About ----------
about=f'''<h1>About this site and how it was checked</h1>
<p class="checked">Facts last checked on {CHECKED}</p>
<div class="prose">
<p><strong>This site is unofficial.</strong> It is not run by, paid by, or connected to any bank, credit union or Coinstar. <strong>There are no sponsored links, affiliate links or ads on this site.</strong></p>
<h2>Why it exists</h2>
<p>People in city forums keep asking which banks or credit unions still have a free coin machine, and whether you have to be a member. The answers are scattered over many websites. This site collects what the official pages say, in one place, with the page it came from.</p>
<h2>What gets listed</h2>
<p>An institution is listed only if one of its own official pages says it has a coin machine, coin counter, coin kiosk or coin counting service, or gives a fee for one. Blog posts, news stories and forum posts were used to find leads, but not as proof. If an official page does not say who can use it or what it costs, the entry says "not stated on the official page" instead of guessing. A few institutions were looked at and left out. The reasons are in the repository file <code>tools/rejected.md</code>.</p>
<h2>How each fact was checked</h2>
<ul><li>Each entry was read from the institution's own page on {CHECKED}. The entry shows a short quote and the link.</li><li>Some bank sites block automated checks. For those, the text was read by a separate fetch, and the entry says to re-check by hand.</li><li>Branch addresses are copied from official location pages. Map pins come from OpenStreetMap's address search (Nominatim), and a sample was checked against the address. Pins can be a little off. The address is the fact, the pin is a guide.</li><li>Coinstar's fees come from Coinstar's own help pages, read on {CHECKED}.</li><li>Coin roll sizes come from the US Mint. The colour table comes from the Federal Reserve, as described on the <a href="../how-to-roll-coins/index.html">rolling page</a>.</li></ul>
<h2>What this site does not do</h2>
<ul><li>It does not say what is best for you. Fees and rules change often, so call before you go.</li><li>It does not cover every bank. A state with no entries is not proof there is no machine.</li><li>It does not verify Canadian banks yet. It only quotes Coinstar Canada's own fee page.</li></ul>
<h2>Report a mistake</h2>
<p>Corrections are welcome through the project's issues page on its code repository. Use the <a href="https://github.com/Deon-jvn-life/free-coin-counting-finder/issues">issues page on GitHub</a>. Please include the institution, the branch, what is wrong, and a link to the official page that shows the right answer. This site does not publish an email address.</p>
<h2>Accessibility</h2>
<p>The site aims to meet WCAG (Web Content Accessibility Guidelines) 2.2 level AA. Every page works without JavaScript. The map is optional, and the state lists and the table on the map page carry the same facts. If something does not work for you, tell us through the issues page.</p>
<h2>Credits</h2>
<p>Map tiles and address search are from {ext("https://www.openstreetmap.org/copyright","OpenStreetMap")}, &copy; OpenStreetMap contributors, under the Open Database Licence. The map uses {ext("https://leafletjs.com/","Leaflet")} 1.9.4 (BSD 2-Clause licence), hosted on this site.</p>
</div>'''
site.page('about/index.html','About this site and how it was checked | Free Coin Counting Finder','This is an unofficial, independent guide with no sponsored links. How each fact was checked, what is left out, and how to report an error.',about,current='about/index.html')
site.finish()
print('built',len(site.pages),'pages;',n_inst,'institutions;',n_loc,'branches;',n_pins,'pins')
