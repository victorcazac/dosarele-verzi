#!/usr/bin/env python3
"""Generează site-ul din date/ și sabloane/. Se oprește dacă o afirmație nu are dovadă.

  pip install jinja2 pyyaml
  python genereaza.py            paginile HTML, CSV, JSON + verificările
  python genereaza.py --imagini  și imaginile de distribuire (cere playwright)
"""
import csv, datetime as dt, json, pathlib, re, sys
import yaml
from jinja2 import Environment, FileSystemLoader, StrictUndefined, ChainableUndefined

R = pathlib.Path(__file__).resolve().parent
SITE = 'https://victorcazac.github.io/dosarele-verzi/'
DATA_SITE = '18.12.2026'
erori = []
zi = lambda s: dt.datetime.strptime(s, '%d.%m.%Y').date()
scrie = lambda z: z.strftime('%d.%m.%Y')
lei = lambda n: f'{n:,.0f}'.replace(',', '.')

ETICHETE = [
    ('Confirmat', 'Act oficial, registru public sau declarație ANI, cu pagina exactă.'),
    ('Declarat', 'Spus public de persoană. E atribuit ei, nu verificat independent.'),
    ('Calculul redacției', 'Rezultat obținut de noi din sume declarate, cu formula la vedere.'),
    ('Infirmat', 'O afirmație deja publicată, contrazisă de un document. O căutare fără rezultat nu e de ajuns.'),
]
PUBLICE = {e for e, _ in ETICHETE}

d = yaml.safe_load((R / 'date/exemplu.yaml').read_text('utf8'))
org = yaml.safe_load((R / 'date/organigrama.yaml').read_text('utf8'))

# --- cifre calculate, niciodată scrise de mână
an = next(a for a in d['ani'] if a['an'] == d['avere']['an'])
dif = an['bunuri'] - an['venituri'] - an['credite']
rest = dif - d['avere']['donatie']
actualizat = max(zi(x['data']) for x in d['istoric'])
c = dict(dif=dif, rest=rest, bunuri=an['bunuri'], credite=an['credite'], actualizat=scrie(actualizat),
         intrebari=len(d['intrebari']), raspunsuri=sum('raspuns' in q for q in d['intrebari']),
         prom_ok=sum(p['stare'] == 'Îndeplinită' for p in d['promisiuni']),
         corectii=sum(x['tip'] == 'Corecție' for x in d['istoric']))
for a in d['afirmatii']: a['text'] = a['text'].replace('{dif}', lei(dif))
d['schimba'] = [[a, b.replace('{rest}', lei(rest))] for a, b in d['schimba']]
for x in d['cereri']:
    t = zi(x['inregistrata']) + dt.timedelta(days=10)
    if 'prelungita' in x:
        if zi(x['prelungita']) > t: erori.append(f"cererea {x['nr']}: prelungire anunțată după termen")
        t += dt.timedelta(days=7)
    x['termen'] = scrie(t)
    x['stare'] = (('Răspuns în termen' if zi(x['raspuns']) <= t else 'Răspuns după termen') if 'raspuns' in x
                  else 'Termen depășit' if actualizat > t else 'În termen')

# --- verificarea datelor
if sum(v for _, v in d['avere']['componente_venit']) != an['venituri']: erori.append('veniturile nu se adună')
if sum(v for _, v in d['avere']['componente_bunuri']) != an['bunuri']: erori.append('bunurile nu se adună')
randuri = []
def verifica(sectiune, x, text):
    if not x.get('dovezi'): erori.append(f'{sectiune}: fără dovadă - {text}')
    e = x.get('eticheta')
    if e and e not in PUBLICE: erori.append(f'{sectiune}: eticheta „{e}” nu e publică - {text}')
    for v in x.get('dovezi') or []:
        s, _, loc = v.partition(' | ')
        if s not in d['surse'] or not loc: erori.append(f'{sectiune}: dovadă greșită „{v}”'); continue
        randuri.append(dict(sectiune=sectiune, afirmatie=text, eticheta=e or x.get('stare') or '', sursa=d['surse'][s]['titlu'],
                            emitent=d['surse'][s]['emitent'], data_sursei=d['surse'][s]['data'], locul=loc))
for sect, camp in [('afirmatii', 'text'), ('media', 'text'), ('promisiuni', 'citat'), ('cronologie', 'titlu'), ('competente', 'text'),
                   ('interese', 'rol'), ('acte', 'ce'), ('bunuri', 'ce'), ('achizitii', 'ce'), ('partide', 'ce'),
                   ('proceduri', 'ce'), ('cereri', 'ce'), ('infirmate', 'titlu')]:
    for x in d[sect]: verifica(sect, x, x[camp])

# --- schema de legături: legăturile din date + actele semnate, numărate pe firme
centru = next(i for i, n in d['noduri'].items() if n['fel'] == 'centru')
legaturi = list(d['legaturi'])
for f in dict.fromkeys(a['firma'] for a in d['acte']):
    ale = [a for a in d['acte'] if a['firma'] == f]
    d['noduri'].setdefault(f, dict(nume=d['firme'][f]['nume'], rol='firmă', fel='firma'))
    n = len(ale)
    legaturi.append(dict(de=centru, la=f, tip='Acte', eticheta='Confirmat', dovezi=[v for a in ale for v in a['dovezi'][:1]],
                         text=f"A semnat {'un act' if n == 1 else f'{n} acte'} despre firmă: " + ', '.join(f"{a['act']} ({a['data']})" for a in ale) + '.'))
for x in legaturi:
    verifica('legaturi', x, x['text'])
    for k in ('de', 'la'):
        if x[k] not in d['noduri']: erori.append(f"legătură către un nod lipsă: {x[k]}")
tipuri = list(dict.fromkeys(x['tip'] for x in legaturi))
for x in d['media']:
    if not x.get('vizati'): erori.append(f"media: fără vizați - {x['text']}")
    if 'promisiune' in x and x['promisiune'] not in {p['id'] for p in d['promisiuni']}: erori.append(f"media: promisiune lipsă {x['promisiune']}")

# --- apariții în media, pe ani și luni (cele mai noi sus)
# Anul cel mai nou e deschis. În fiecare an, dacă sunt cel mult 6 apariții, toate lunile sunt deschise; altfel doar ultima lună.
LUNI = 'Ianuarie Februarie Martie Aprilie Mai Iunie Iulie August Septembrie Octombrie Noiembrie Decembrie'.split()
media = []
for x in sorted(d['media'], key=lambda x: zi(x['data']), reverse=True):
    z = zi(x['data'])
    if not media or media[-1]['an'] != z.year: media.append(dict(an=z.year, n=0, luni=[]))
    a = media[-1]; a['n'] += 1
    if not a['luni'] or a['luni'][-1]['id'] != f'{z:%Y-%m}': a['luni'].append(dict(id=f'{z:%Y-%m}', nume=LUNI[z.month - 1], randuri=[]))
    a['luni'][-1]['randuri'].append(x)
for a in media:
    for i, l in enumerate(a['luni']): l['deschis'] = a['n'] <= 6 or i == 0

# --- cât a mai rămas până la termen. Browserul recalculează cu data zilei (site.js); aici e varianta fără JavaScript.
FINALE = {'Îndeplinită', 'Parțial'}
zile = lambda n: f"{n} {'zi' if n == 1 else 'de zile' if n % 100 > 19 or n % 100 == 0 else 'zile'}"
azi = zi(DATA_SITE)
termene = []
for p in d['promisiuni']:
    a, b, r = zi(p['spus']), zi(p['pana']) if 'pana' in p else None, zi(p['realizat']) if 'realizat' in p else None
    if b and b < a: erori.append(f"promisiunea {p['id']}: termenul e înaintea declarației")
    if p['stare'] == 'Îndeplinită' and not r: erori.append(f"promisiunea {p['id']}: îndeplinită, fără data realizării")
    if p['stare'] in ('Neîndeplinită', 'În termen') and not b: erori.append(f"promisiunea {p['id']}: „{p['stare']}” cere un termen")
    if p['stare'] == 'Neîndeplinită' and b and b >= azi: erori.append(f"promisiunea {p['id']}: „Neîndeplinită” înainte de termen")
    if r:
        n = (b - r).days if b else None
        x = dict(cls='ok', pct=100 if not b or n <= 0 else round((r - a).days / (b - a).days * 100, 1),
                 rest=f'îndeplinită la {scrie(r)}' + ('' if n is None else f', cu {zile(n)} înainte' if n > 0 else f', cu {zile(-n)} întârziere' if n < 0 else ', la termen'))
    elif not b: x = dict(cls='ft', pct=100, rest=f"fără termen final, {p['stare'].lower()}" if p['stare'] in FINALE else f'fără termen, au trecut {zile((azi - a).days)}')
    elif b < azi: x = dict(cls='dep', pct=100, rest=f'termen trecut de {zile((azi - b).days)}')
    else: x = dict(cls='', pct=max(1, round((azi - a).days / max(1, (b - a).days) * 100, 1)), rest='termenul e azi' if b == azi else f"{'a rămas' if (b - azi).days == 1 else 'au rămas'} {zile((b - azi).days)}")
    termene.append(dict(p, **x, iso_a=a.isoformat(), iso_b=b.isoformat() if b else '', final=bool(r) or p['stare'] in FINALE))
termene.sort(key=lambda p: ({'': 0, 'dep': 1, 'ft': 2, 'ok': 3}[p['cls']], p['iso_b']))

# --- paginile
def sursa(v):
    s, _, loc = v.partition(' | ')
    return dict(d['surse'][s], id=s, loc=loc)
env = Environment(loader=FileSystemLoader(R / 'sabloane'), autoescape=True, undefined=ChainableUndefined, trim_blocks=True)
env.filters['lei'] = lei
env.globals.update(termene=termene, media=media, legaturi=legaturi, tipuri=tipuri, sursa=sursa, d=d, c=c, org=org, etichete=ETICHETE, site=SITE, data_site=DATA_SITE)

act = next(a for a in d['acte'] if a['id'] == 'a990')
traseu = sorted(d['act_pagina']['traseu'] + [['12.03.2024', 'Controlul inspecției', 'Depozitul declarat nu e găsit. Data la care actul de control a ajuns la agenție: necunoscută.', ['control | p. 3, pct. 4']]],
                key=lambda t: zi(t[0]) if t[0][0] != '[' else zi('30.04.2024'))
acte_f = sorted((a for a in d['acte'] if a['firma'] == 'verdeciclu'), key=lambda a: zi(a['data']), reverse=True)
DEMNITAR = dict(loc='Ministerul Mediului › Conducere', functie='Ministru al Mediului, din [data], numit prin [act]', alt=('profil-inspector.html', 'inspector'),
    regula=('Profil de conducător', 'Conține și ce a făcut bine, și ce ridică întrebări. Legăturile fără document nu se publică, nici ca întrebare.'),
    sectiuni=[('pe-scurt', 'Pe scurt', 'Trei-cinci afirmații pe fiecare parte, cu etichetă și document.', [('Ce a făcut bine', '[decizie sau rezultat, din act]'), ('Ce ridică întrebări', '[fapt documentat, fără concluzie]')]),
     ('media', 'Apariții și declarații în media', 'Presă, TV, emisiuni, pagini oficiale de social media.', [('[data] · [canal]', '[a declarat sau e vizat] · [rezumat] · [cei vizați] · [link original]')]),
     ('promisiuni', 'Promisiuni publice', 'Citat exact, cu minutul și termenul.', [('[data] · [emisiunea]', '„[citatul]” · minutul [mm:ss] · termen [data] · [verificarea]')]),
     ('competente', 'Ce poate decide', 'Din regulament, ordine și delegări.', [('Semnează', '[tipuri de acte]'), ('Comisii', '[comisia, din data]'), ('Abțineri', '[declarația sau răspunsul instituției]')]),
     ('avere', 'Venituri și avere', 'Din declarațiile ANI, an cu an.', [('[an]', 'venituri [suma] · credite [suma] · bunuri [suma]'), ('Credite', '[banca, suma, sursa declarată a rambursării]'), ('Bunuri vândute sau primite', '[bunul, prețul, de la cine, dacă e declarat]')]),
     ('acte', 'Acte semnate', 'Cu rolul persoanei: semnatar, executor, membru în comisie.', [('[data] · [actul nr.]', '[ce s-a decis], [firma], [pagina]')]),
     ('legaturi', 'Legături', 'Doar confirmate prin document sau declarate de persoană.', [('[funcționar sau firmă]', '[legătura], [documentul]')]),
     ('intrebari', 'Întrebări și răspunsuri', 'Răspunsul apare integral.', [('[data]', '[întrebarea] · [răspunsul sau „nu am primit un răspuns până la…”]')]),
     ('istoric', 'Istoric și surse', '', [('[data]', '[ce s-a adăugat sau corectat]')])])
INSPECTOR = dict(loc='Inspectoratul pentru Protecția Mediului › Inspectori', functie='Inspector principal, [direcția], din [an]', alt=('profil-ministru.html', 'demnitar'),
    regula=('Reguli mai stricte pentru funcționarii care nu conduc', 'Apar doar funcția, actele și controalele în care figurează numele și declarațiile ANI. Nimic din viața privată.'),
    sectiuni=[('controale', 'Controale, pe firme', 'Doar între firme cu activitate și risc asemănătoare.', [('[firma A]', '[n] controale · [n] încălcări · [amenzi] · [actul, pagina]'), ('[firma B]', '[n] controale · [n] încălcări · [amenzi] · [actul, pagina]')]),
     ('acte', 'Acte semnate', 'Cu rolul: inspector, conducătorul echipei, agent constatator.', [('[data] · [actul nr.]', '[ce s-a constatat], [firma], [pagina]')]),
     ('contestate', 'Amenzi contestate', 'Din hotărârile instanțelor.', [('[dosarul]', '[menținută sau anulată], [motivul din hotărâre]')]),
     ('avere', 'Declarații de avere', 'Aceeași formulă pentru toți.', [('[an]', 'venituri [suma] · credite [suma] · bunuri [suma]')]),
     ('raspuns', 'Răspunsul persoanei', 'Integral, cu data primirii.', [('[data]', '„[textul]”')])])
exemplu_l = [('Bunuri peste venituri și credite, 2024', lei(dif) + ' lei'), ('Promisiuni publice îndeplinite', f"{c['prom_ok']} din {len(d['promisiuni'])}"), ('Întrebări cu răspuns', f"{c['raspunsuri']} din {c['intrebari']}")]
J = 'victorcazac.github.io/dosarele-verzi'
PAGINI = [
    dict(pagina='index.html', titlu='Cine protejează mediul, ce au promis și ce au făcut', descriere='Declarații, promisiuni, acte și averi ale oamenilor care semnează și controlează în domeniul mediului. Prototip, cu sursa lângă fiecare afirmație.', imagine='acasa'),
    dict(pagina='dosar-exemplu.html', titlu='Corneliu Brumaru, dosar fictiv', descriere='Exemplu cu persoană și firme inventate: ce a făcut bine, ce ridică întrebări și documentul din spatele fiecărei afirmații.', imagine='dosar-exemplu', fictiv=True),
    dict(pagina='act-14-990.html', titlu='Scrisoarea nr. 14/990, act fictiv', descriere='Ce s-a semnat, ce dovedește actul și ce mai trebuie obținut. Exemplu cu date inventate.', imagine='act-14-990', fictiv=True, meniu='dosar-exemplu.html', act=act, traseu=traseu),
    dict(pagina='firma-verdeciclu.html', titlu='VerdeCiclu SRL, firmă fictivă', descriere='Actele, controlul și legăturile unei firme inventate, din aceleași date ca dosarul exemplu.', imagine='firma-verdeciclu', fictiv=True, meniu='dosar-exemplu.html', acte_f=acte_f),
    dict(pagina='organigrama.html', titlu='Cine decide, cine autorizează, cine controlează', descriere='Structura Ministerului Mediului, a Agenției de Mediu și a Inspectoratului pentru Protecția Mediului, din acte publice.', imagine='acasa'),
    dict(pagina='profil-ministru.html', sablon='_sablon', titlu='Șablon de profil: demnitar', descriere='Ce va conține profilul unui conducător. Șablon gol, fără date reale.', imagine='acasa', sab=DEMNITAR),
    dict(pagina='profil-inspector.html', sablon='_sablon', titlu='Șablon de profil: inspector', descriere='Ce va conține profilul unui inspector, cu reguli mai stricte. Șablon gol.', imagine='acasa', meniu='profil-ministru.html', sab=INSPECTOR),
    dict(pagina='cum-lucram.html', titlu='Cum lucrăm', descriere='Etichete, dovezi, termene, calcule, recuzare, corecții și date personale. Proiect de reguli.', imagine='acasa'),
    dict(pagina='trimite.html', titlu='Contribuțiile nu sunt deschise încă', descriere='De ce începem cu surse publice și cum vor fi tratate contribuțiile mai târziu.', imagine='acasa'),
]
FISE = {
    'acasa': dict(h='Cine protejează mediul, ce au promis și ce au făcut', p='Declarații, promisiuni, acte și averi, cu sursa lângă fiecare afirmație.', j=J),
    'dosar-exemplu': dict(fictiv=True, h=d['persoana']['nume'], p='Director general al unei agenții inventate', l=exemplu_l, j=f"Actualizat la {c['actualizat']}. Nu e o acuzație. Sursele și răspunsul persoanei: {J}"),
    'act-14-990': dict(fictiv=True, h='Scrisoarea nr. 14/990', p='Raport aprobat la trei luni după un control care nu găsise depozitul declarat. Ce dovedește actul și ce nu?', j=J),
    'firma-verdeciclu': dict(fictiv=True, h='VerdeCiclu SRL', p='Firmă inventată: actele, controlul și legăturile ei.', j=J),
}
iesiri = {}
for p in PAGINI:
    t = env.get_template((p.get('sablon') or p['pagina'][:-5]) + '.html.j2')
    p.setdefault('meniu', p['pagina'])
    v = dict(p, baza='' if p['pagina'] == 'dosar-exemplu.html' else 'dosar-exemplu.html')
    h = t.render(**v, cuprins=[])
    if 'class="cup"' in h:   # cuprinsul se citește din titlurile paginii
        v['cuprins'] = re.findall(r'<section id="([^"]+)"><div class="cap"><h2>(.*?)</h2>', h)
        h = t.render(**v)
    iesiri[p['pagina']] = re.sub(r'\n\s*\n+', '\n', h)

# --- verificarea paginilor
iduri = {p: re.findall(r'\bid="([^"]+)"', h) for p, h in iesiri.items()}
for p, h in iesiri.items():
    dubl = {i for i in iduri[p] if iduri[p].count(i) > 1}
    if dubl: erori.append(f'{p}: id dublat {dubl}')
    for l in re.findall(r'href="([^"]+)"', h):
        if l.startswith('http'): continue
        f, _, a = l.partition('#'); f = f or p
        if l == '#' or (f in iesiri and a and a not in iduri[f]): erori.append(f'{p}: link fără țintă {l}')
        if f not in iesiri and not f.startswith(('img/', 'fonturi/', 'site.', 'date/')): erori.append(f'{p}: pagină lipsă {l}')
    if re.search(r'data-(de|la|nod)=""|<(b|h3)>\s*</\2>', h): erori.append(f'{p}: câmp gol')
    text = re.sub(r'<[^>]+>', ' ', h)
    for nume, tipar in [('posibil IDNP', r'(?<!\d)[02](?:[ .]?\d){12}(?!\d)'), ('telefon', r'(?:\+373|\b0)[ ]?[67]\d(?:[ ]?\d){6}\b'),
                        ('email', r'[\w.]+@[\w-]+\.\w+'), ('linie lungă', '—')]:
        if re.search(tipar, text): erori.append(f'{p}: {nume}')
if erori:
    print('NU S-A GENERAT NIMIC:\n- ' + '\n- '.join(erori)); sys.exit(1)

for p, h in iesiri.items(): (R / p).write_text(h, 'utf8')
(R / 'date/exemplu-dovezi.json').write_text(json.dumps(dict(nota='Date fictive', afirmatii=randuri), ensure_ascii=False, indent=1), 'utf8')
with open(R / 'date/exemplu-dovezi.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, randuri[0]); w.writeheader(); w.writerows(randuri)
print(f'{len(iesiri)} pagini, {len(randuri)} legături afirmație-dovadă, 0 erori')

if '--imagini' in sys.argv:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b = pw.chromium.launch(); tmp = R / '_fisa.html'
        for n, f in FISE.items():
            for fel, w, h in [('link', 1200, 630), ('feed', 1080, 1350)]:
                tmp.write_text(env.get_template('_fisa.html.j2').render(f=f, w=w, h=h), 'utf8')
                g = b.new_page(viewport=dict(width=w, height=h)); g.goto(tmp.as_uri()); g.evaluate('document.fonts.ready')
                g.screenshot(path=str(R / f'img/{n}-{fel}.png')); g.close()
        tmp.unlink(); b.close()
