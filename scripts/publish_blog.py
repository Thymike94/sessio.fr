"""Depuis la racine, lancer python3 scripts/publish_blog.py avec Pandoc installé.
Le site déployé est autonome. Modifier blog/articles/*.md et manifest.json,
puis régénérer les pages, le plan du site et le flux avant le commit."""
import datetime as dt
import json
import math
import re
import subprocess
from email.utils import format_datetime
from html import escape as esc
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = 'https://sessio.fr'
DIR = ROOT / 'blog' / 'articles'
POSTS = json.loads((DIR/'manifest.json').read_text(encoding='utf-8'))['articles']
EDITION = '2027-01-01'
BASE = (ROOT/'index.html').read_text(encoding='utf-8')
HEADER = re.search(r'<body>.*?</header>',BASE,re.S)[0].replace(' data-header','').replace('href="/#telecharger"','href="/app/"')
FOOTER = BASE[BASE.index('  <footer class="footer">'):]
DATES = {url:EDITION for url in ('/', '/app/', '/contact/', '/confidentialite/', '/suppression-compte/')}
MONTHS = 'janvier février mars avril mai juin juillet août septembre octobre novembre décembre'.split()
IMAGES = {'accueil-cream':'Le tableau de bord en thème Cream', 'accueil-black':'Le tableau de bord en thème Black',
          'seance':'Les séries cochées dans une séance', 'planning':'La semaine dans le planning',
          'bilan':'Le bilan de séance et sa carte musculaire MAX', 'historique':'Les entraînements du mois dans l’historique',
          'nutrition':'Le journal nutrition de Sessio MAX'}
TITLES = {
    'carnet-musculation':'Carnet de musculation, quelles données noter en séance ?',
    'suivre-progression-musculation':'Suivre sa progression en musculation sur quatre semaines',
    'temps-repos-musculation':'Chronométrer ses temps de repos en musculation',
    'biset-triset':'Biset et triset, comment noter ses séries et ses pauses ?',
    'poids-du-corps-lest':'Tractions lestées ou assistées, quelle charge noter ?',
    'planifier-semaine-musculation':'Planifier sa semaine de musculation en horaires décalés',
    'calculer-allure-course':'Calculer son allure de course en min/km et en km/h',
    'carnet-course-a-pied':'Carnet de course à pied, que noter après sa sortie ?',
    'musculation-et-course':'Planifier musculation et course à pied la même semaine',
    'journal-nutrition':'Journal nutritionnel, calculer les portions d’une recette',
    'preparer-repas-semaine':'Préparer ses repas de la semaine avec deux recettes'
}

def save(path, contents):
    dest = ROOT / path.lstrip('/')
    if path.endswith('/'):
        dest /= 'index.html'
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(contents.rstrip()+'\n',encoding='utf-8',newline='\n')

def date_fr(s):
    d=dt.date.fromisoformat(s)
    return f'<time datetime="{s}">{d.day} {MONTHS[d.month-1]} {d.year}</time>'

def breadcrumb(parts):
    return {'@type':'BreadcrumbList','itemListElement':[
        {'@type':'ListItem','position':i,'name':name,'item':ORIGIN+url}
        for i,(name,url) in enumerate([('Sessio','/')]+parts,1)]}

def page(url,title,desc,contents,graph=None,extra='',indexed=True,article=None,updated=EDITION):
    if indexed:
        DATES[url] = updated
    data = graph or [{'@type':'WebPage','name':title,'description':desc,'url':ORIGIN+url,'inLanguage':'fr-FR'}]
    schema = json.dumps({'@context':'https://schema.org','@graph':data},ensure_ascii=False,indent=2).replace('<',r'\u003c')
    kind = 'website'
    if article:
        kind='article'
        extra+=f'''<meta property="article:published_time" content="{article['date']}">
  <meta property="article:modified_time" content="{article['updated']}">
  <meta property="article:section" content="{article['category']}">'''
    robots = 'index,follow,max-image-preview:large' if indexed else 'noindex,follow'
    arrow='<svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 13 13 3M5 3h8v8"/></svg>'
    contents=contents.replace('↗',arrow).replace('← Retour au blog','Retour au blog').replace('Lire depuis le début →','Lire depuis le début')
    header=HEADER
    for target in ('/blog/','/outils/'):
        if url==target:
            header=header.replace('href="'+target+'"','aria-current="page" href="'+target+'"')
    save(url, f'''<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(desc)}">
  <meta name="robots" content="{robots}">
  <link rel="canonical" href="{ORIGIN}{url}">
  <meta name="theme-color" content="#101211">
  <meta name="referrer" content="no-referrer">
  <link rel="icon" type="image/png" href="/assets/v2/logo.png">
  <link rel="alternate" type="application/rss+xml" href="/blog/feed.xml" title="Le carnet de Sessio">
  <link rel="stylesheet" href="/assets/v2/site.css">
  <link rel="stylesheet" href="/assets/v2/carnet.css">
  <script defer src="/assets/v2/site.js"></script>
  <script defer src="/assets/v2/carnet.js"></script>
  <meta property="og:type" content="{kind}">
  <meta property="og:locale" content="fr_FR">
  <meta property="og:site_name" content="Sessio">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(desc)}">
  <meta property="og:url" content="{ORIGIN}{url}">
  <meta property="og:image" content="{ORIGIN}/assets/v2/partage.png">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta name="twitter:card" content="summary_large_image">
  {extra}
  <script type="application/ld+json">{schema}</script>
</head>
{header}
  <main id="main">
{contents}
  </main>
{FOOTER}''')

def post_link(a):
    return '/blog/'+a['slug']+'/'

def short(a):
    return esc(a['title'].split(' — ',1)[-1])

def chapter(a):
    return a['slug'].split('-')[1] if a['category']=='Coulisses' else None

def photo(name):
    return f'<img src="/assets/v2/{name}.webp" width="780" height="1532" alt="{IMAGES[name]}">'

def more(label,href,headline):
    return f'<a href="{href}"><small>{label}</small>{headline}</a>'

def post_page(a,body):
    url=post_link(a)
    slug=a['slug']
    ch=chapter(a)
    n=int(ch) if ch else 0
    category='Coulisses · Chapitre '+ch if ch else a['category']
    toc=''.join(f'<li><a href="#{ref}">{title}</a></li>' for ref,title in re.findall(r'<h2 id="([^"]+)">(.*?)</h2>',body))
    desc=a['excerpt']
    by='Tymike94' if ch else 'Sessio'
    date=date_fr(a['date'])
    if a['updated']!=a['date']:
        date+=' · Mis à jour le '+date_fr(a['updated'])
    author_url='/blog/auteur/' if ch else '/blog/auteur/#guides'
    note=''
    if ch and n<=9:
        note=f'''<aside class="notice">Ce chapitre raconte les débuts de Sessio en mai 2026. Pour découvrir la version actuelle et le passage de Pro à MAX, lis le <a href="{post_link(CHAPTERS[13])}">chapitre 13</a>.</aside>'''
    jumps=''
    if ch:
        for i,label in ((n+1,'Chapitre suivant'),(n-1,'Chapitre précédent')):
            if i in CHAPTERS:
                jumps+=more(label,post_link(CHAPTERS[i]),short(CHAPTERS[i]))
    else:
        if a['category']=='Course':
            jumps+=more('Calculateur gratuit','/outils/allure/','Convertir une allure en temps de course')
        if a['category']=='Musculation':
            jumps+=more('Calculateur gratuit','/outils/volume/','Additionner le volume de mes séries')
        related=sorted([p for p in GUIDES if p!=a],key=lambda p:(p['category']!=a['category'],post_link(p) in body))
        for p in related[:2]:
            jumps+=more(p['category'],post_link(p),short(p))
    jumps+=more('Le carnet','/blog/#journal' if ch else '/blog/#guides','Tous les chapitres' if ch else 'Tous les guides')
    cta = {'Course':'Garde une trace de ta prochaine sortie.', 'Nutrition':'Découvre le journal nutrition de MAX.', 'Organisation':'Prépare ta prochaine semaine.', 'Coulisses':'À toi de prendre le carnet.'}.get(a['category'],'Note ta prochaine séance.')
    cta_url='/#max' if a['category']=='Nutrition' else '/app/'
    contents=f'''
    <article>
      <div class="paper-top"><div class="shell spread">
        <div><p class="kicker"><a href="/blog/">Le carnet</a> / {category}</p>
          <h1>{short(a)}</h1>
          <p class="lead">{esc(desc)}</p>
          <p class="by"><a href="{author_url}">{by}</a> · {date} · {a['readingTime']}</p>
        </div>
        <div class="slice">{photo(a['image'])}</div>
      </div></div>
      <div class="shell reading-grid">
        <aside class="contents"><nav aria-label="Sommaire"><p class="kicker">Dans cet article</p>
          <ol>{toc}</ol><a class="quiet" href="/blog/">← Retour au blog</a></nav></aside>
        <div class="article prose">
          {note}
          {body}
          <aside class="after"><p>{cta}</p><a class="button" href="{cta_url}">{'Comparer les offres' if a['category']=='Nutrition' else 'Ouvrir Sessio'} ↗</a></aside>
          <nav aria-label="Autres articles" class="reading-list">{jumps}</nav>
        </div>
      </div>
    </article>'''
    schema={'@type':'BlogPosting','headline':a['title'],'description':desc,'inLanguage':'fr-FR',
            'datePublished':a['date'],'dateModified':a['updated'],'articleSection':a['category'],
            'mainEntityOfPage':ORIGIN+url,'url':ORIGIN+url,'image':[ORIGIN+'/assets/v2/'+a['image']+'.webp',ORIGIN+'/assets/v2/partage.png'],
            'author':{'@type':'Person' if ch else 'Organization','name':by,'url':ORIGIN+author_url},
            'publisher':{'@type':'Organization','name':'Sessio','url':ORIGIN+'/','logo':{'@type':'ImageObject','url':ORIGIN+'/assets/v2/logo.png'}}}
    title=TITLES.get(slug,a['title'].split(' — ',1)[-1])+' · Sessio'
    page(url,title,desc,contents,[schema,breadcrumb([('Blog','/blog/'),(a['title'],url)])],article=a,updated=a['updated'])

GUIDES=[a for a in POSTS if not chapter(a)]
CHAPTERS={int(chapter(a)):a for a in POSTS if chapter(a)}
BODIES={}
for a in POSTS:
    slug=a['slug']
    assert re.fullmatch('[a-z0-9-]+',slug) and a['file']==slug+'.md' and slug not in BODIES
    raw=(DIR/a['file']).read_text(encoding='utf-8').strip().removesuffix('**Tymike94**').strip()
    title,raw=raw.split('\n',1)
    assert title=='# '+a['title'],(slug,title)
    body=subprocess.run(['pandoc','-f','gfm-raw_html','-t','html5','--wrap=none'],input=raw,encoding='utf-8',stdout=subprocess.PIPE,check=True).stdout
    assert '<h2 id=' in body and '<h1' not in body
    a['readingTime']=str(max(1,math.ceil(len(raw.split())/210)))+' min de lecture'
    BODIES[slug]=body
    post_page(a,body)


def entry(a):
    ch=chapter(a)
    label='Chapitre '+ch if ch else a['category']
    first=f'<span class="entry-no">{ch}</span>' if ch else ''
    date=date_fr(a['date'])+' · ' if ch else ''
    words=re.findall(r"\w+",re.sub('<[^>]+>',' ',BODIES[a['slug']]).lower())
    keywords=' '.join(sorted(set(w for w in words if len(w)>=4 or w.isdigit() or w in ('km','kg','min','rep','max'))))
    excerpt='' if ch else f'<p>{esc(a["excerpt"])}</p>'
    return f'''<a data-entry="{a['category']}" data-keywords="{esc(keywords)}" href="{post_link(a)}">
    {first}<div><small>{label} · {date}{a['readingTime']}</small>
    <h3>{short(a)}</h3>{excerpt}</div><span class="jump" aria-hidden="true">↗</span></a>'''

buttons=''.join(f'<button type="button" value="{c}" aria-pressed="false">{c or "Tout"}</button>'
                for c in ['',*dict.fromkeys(a['category'] for a in POSTS)])
JOURNAL=list(CHAPTERS.values())
blog_title='Blog Sessio · Musculation, course à pied et nutrition'
blog_desc='Des exemples de séances, des calculs d’allure, des repas à préparer et les coulisses de la création de Sessio, racontées par Tymike94.'
wear=f'''<section class="cover">
  <div class="shell spread">
    <div><p class="kicker">Blog · Musculation, course et nutrition</p>
      <h1>Le carnet<br>de <em>Sessio.</em></h1>
      <p class="lead">Comment comparer deux séances quand tu as gagné une répétition mais soulevé moins de kilos ?</p>
      <a class="button" href="/blog/suivre-progression-musculation/">Lire le guide ↗</a>
    </div>
    <div class="chart" aria-label="Deux séances de développé couché à 60 kg">
      <div class="chartline"><strong>Développé couché</strong><span>60 kg</span></div>
      <div class="reps" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i></div>
      <div class="chartline"><strong>Première série</strong><span>+1 rep</span></div>
      <p>Et sur l’ensemble de la séance ?</p>
    </div>
  </div>
</section>
<div class="shell archive">
  <div data-filters hidden>
    <label>Rechercher dans le carnet<input type="search" placeholder="Ex. tractions, 5 km, recettes…" autocomplete="off"></label>
    <div class="choices">{buttons}</div>
    <p role="status"></p>
  </div>
  <section id="guides" data-section><h2>Les guides pratiques</h2>
    <div class="list-guides">{''.join(entry(a) for a in GUIDES)}</div>
  </section>
  <section id="journal" data-section>
    <h2>Le journal de bord</h2>
    <p class="lead">Les coulisses de l’application, racontées par <a href="/blog/auteur/">Tymike94</a>. <a href="{post_link(CHAPTERS[1])}">Lire depuis le début →</a></p>
    <div class="list-journal">{''.join(entry(a) for a in JOURNAL)}</div>
  </section>
  <aside class="after"><p>Un calcul avant de partir ?</p><a class="button" href="/outils/">Allure et volume ↗</a></aside>
  <a class="quiet" href="/blog/feed.xml">Suivre les publications par RSS</a>
</div>'''
page('/blog/',blog_title,blog_desc,wear,[{'@type':'Blog','url':ORIGIN+'/blog/','description':blog_desc,'name':'Le carnet de Sessio','inLanguage':'fr-FR',
      'blogPost':[{'@type':'BlogPosting','url':ORIGIN+post_link(a),'headline':a['title']} for a in POSTS]},breadcrumb([('Blog','/blog/')])])

author='''<div class="article">
<p class="kicker"><a href="/blog/">Le carnet</a> / Auteur</p>
<h1>Tymike94, derrière Sessio</h1>
<p class="lead">Moi, c’est Thomas. Quand je code une fonction le soir, j’ai souvent envie de voir ce qu’elle donne le lendemain à la salle.</p>
<p>Une machine prise, une série cochée trop vite, un téléphone qu’on range entre deux exercices. C’est souvent là que je vois ce qui manque dans mon carnet ou ce qui prend trop de place à l’écran.</p>
<p>Dans le <a href="/blog/#journal">journal de bord</a>, je raconte ces essais, les bugs qui m’ont fait recommencer et les choix derrière la version gratuite et Sessio MAX. Les premiers chapitres gardent leur point de vue de mai 2026.</p>
<h2 id="guides">Comment lire les guides Sessio</h2>
<p>Les <a href="/blog/#guides">guides pratiques</a> prennent des exemples fictifs de séries, de sorties et de repas pour expliquer les calculs et montrer comment tenir un carnet. Adapte les exemples à ton programme. Les captures illustrent la V2 et les menus peuvent varier selon ta version.</p>
<p>Tu as remarqué une erreur dans un calcul ou un intitulé ? <a href="/contact/">Écris-moi en précisant l’article concerné</a>.</p>
<a class="button" href="/blog/chapitre-01-pourquoi-j-ai-commence-sessio/">Lire le premier chapitre ↗</a></div>'''
page('/blog/auteur/','Tymike94, créateur de Sessio et auteur du journal de bord','Découvre comment Thomas teste Sessio à la salle, raconte ses choix et construit les exemples des guides pratiques.',author,
     [{'@type':'ProfilePage','mainEntity':{'@type':'Person','name':'Tymike94','url':ORIGIN+'/blog/auteur/'}},breadcrumb([('Blog','/blog/'),('Tymike94','/blog/auteur/')])])

legacy='''<div class="article"><p class="kicker">Le carnet de Sessio</p><h1>Retrouve ton article</h1>
<p>Le carnet a changé d’adresse. Choisis un chapitre ou <a href="/blog/">parcours le blog</a>.</p>
<div class="reading-list">'''+''.join(more('Chapitre '+chapter(a),post_link(a),short(a)) for a in JOURNAL)+'''</div></div>'''
redirect='''<script>
  const slug=new URLSearchParams(location.search).get('slug');
  if ('''+json.dumps([a['slug'] for a in POSTS])+'''.includes(slug)) location.replace('/blog/'+slug+'/');
  </script>'''
page('/blog/article.html','Archives du blog · Sessio','Retrouve tous les anciens chapitres du carnet de Sessio.',legacy,extra=redirect,indexed=False)
page('/404.html','Page introuvable · Sessio','Retourne au carnet de musculation Sessio et à ses guides.', '''<div class="article"><p class="kicker">Erreur 404</p><h1>Ce lien ne mène plus à une page.</h1><p>Tu cherchais un article ? <a href="/blog/">Ouvre le carnet</a> ou <a href="/outils/">retrouve les calculateurs</a>.</p><a href="/" class="button">Retour à l’accueil</a></div>''',indexed=False)

def tool_page(url,heading,title,desc,content):
    parts=[('Outils','/outils/')]
    tag='<a href="/outils/">Outils gratuits</a>' if url!='/outils/' else 'Outils gratuits'
    if url!='/outils/':
        parts.append((heading,url))
    page(url,title+' · Sessio',desc,f'''<div class="shell tool">
      <div class="tool-head"><p class="kicker">{tag} / Sans compte</p><h1>{heading}</h1>
        <p class="lead">{desc}</p></div>
      {content}
    </div>''',[{'@type':'WebPage','name':heading,'url':ORIGIN+url,'description':desc,'inLanguage':'fr-FR'},breadcrumb(parts)])

tool_page('/outils/','Les calculateurs de Sessio','Calculateurs gratuits de course et de musculation',
          'Retrouve ton allure par kilomètre ou additionne les kilos de tes séries. Les calculs restent dans ton navigateur, sans inscription.',
          '''<div class="tool-links">
          <a href="/outils/allure/"><span>Course à pied</span><strong>5:30 <small>min/km</small></strong>Calculer une allure ou un chrono ↗</a>
          <a href="/outils/volume/"><span>Musculation</span><strong>1 755 <small>kg</small></strong>Calculer le volume d’une séance ↗</a></div>
          <div class="article"><h2>Comprendre le résultat</h2><p>Lis <a href="/blog/calculer-allure-course/">la méthode pour passer des min/km aux km/h</a> ou <a href="/blog/suivre-progression-musculation/">compare quatre séances de développé couché</a>.</p>
          <a class="button" href="/app/">Retrouver mon carnet ↗</a></div>''')

def field(name,label,value,decimal=False):
    mode='decimal' if decimal else 'numeric'
    return f'<label>{label}<input type="text" inputmode="{mode}" name="{name}" value="{value}" maxlength="12" autocomplete="off"></label>'

def result(labels):
    return '<span class="metrics">'+''.join(f'<span><b data-num></b>{label}</span>' for label in labels)+'</span>'

reset='<button type="reset" class="quiet">Reprendre l’exemple</button>'
local='<p class="privacy">Tes chiffres restent sur cette page. Ils ne sont ni enregistrés ni envoyés à Sessio.</p><noscript>Active JavaScript pour faire le calcul avec tes valeurs.</noscript>'
distances=[('1','1 km'),('5','5 km'),('10','10 km'),('21.0975','Semi-marathon'),('42.195','Marathon')]
presets=''.join(f'<button type="button" data-km="{d}">{t}</button>' for d,t in distances[1:])
splits=''.join(f'<span>{t}<b data-pass="{d}"></b></span>' for d,t in distances)
pace=f'''<form data-tool="pace" hidden>
      <div class="inputs">
        <label>Je connais<select name="mode"><option value="time">Ma durée totale</option><option value="pace">Mon allure par kilomètre</option></select></label>
        {field("km","Distance en km",5,True)}
        <div class="choices">{presets}</div>
        <div class="duration" data-for="time">{field("hours","Heures",0)}{field("minutes","Minutes",27)}{field("seconds","Secondes",30)}</div>
        <div class="duration" data-for="pace" hidden>{field("paceMin","Minutes / km",5)}{field("paceSec","Secondes",30)}</div>
        {reset}
      </div>
      <div class="result"><p role="status"></p><output>
        {result(["min/km","km/h","durée totale"])}
        <strong>Temps à allure constante</strong><span class="splits">{splits}</span>
      </output></div></form>{local}
      <div class="article">
        <h2>5 km en 27 min 30 s, quelle allure ?</h2>
        <p>Convertis le temps en secondes. Ici, 27 × 60 + 30 donne 1 650 secondes. Divise par les 5 kilomètres pour obtenir 330 secondes par kilomètre, soit <strong>5 min 30 s/km</strong>. Pour la vitesse, divise 3 600 par 330. Tu obtiens environ 10,91 km/h.</p>
        <p>À cette allure, 10 km prennent 55 minutes. Ce calcul suppose un rythme régulier. Le dénivelé, les arrêts et la fatigue peuvent changer ton temps réel.</p>
        <p>Pour viser un chrono, entre la distance puis la durée souhaitée. Pour faire l’inverse, choisis « Mon allure par kilomètre ». Le semi-marathon mesure 21,0975 km et le marathon 42,195 km.</p>
        <p><a href="/blog/calculer-allure-course/">Comprendre les conversions et les arrondis</a> · <a href="/blog/carnet-course-a-pied/">Remplir un carnet de course</a></p>
        <a class="button" href="/app/">Noter ma sortie dans Sessio ↗</a>
      </div>'''
tool_page('/outils/allure/','Calculateur d’allure de course','Calculateur d’allure de course en min/km, km/h et temps','Entre ta distance et ton temps pour connaître ton allure. Ou choisis un rythme pour estimer ton chrono sur 5 km, 10 km, semi ou marathon.',pace)
rows=''.join(f'''<div class="serie"><span>{i}</span>
      <input type="text" inputmode="decimal" name="weight" value="65" maxlength="10" aria-label="Charge en kg, série {i}" autocomplete="off">
      <input type="text" inputmode="numeric" name="reps" value="{r}" maxlength="5" aria-label="Répétitions, série {i}" autocomplete="off">
      <button type="button" aria-label="Retirer la série {i}">×</button></div>''' for i,r in enumerate([10,9,8],1))
volume=f'''<form data-tool="volume" hidden>
    <div class="inputs">
      <div class="serie row-labels"><span>N°</span><span>Kg</span><span>Reps</span></div>
      <div class="series">{rows}</div>
      <button type="button" class="button" data-add-row>+ Ajouter une série</button>
      {reset}
    </div>
    <div class="result"><p role="status"></p><output>
      <strong>Volume total</strong>{result(["kg soulevés","répétitions","séries"])}
      <span>Charge × répétitions, additionnées sur toutes les séries.</span>
    </output></div></form>{local}
    <div class="article">
      <h2>Comment calculer le volume en musculation ?</h2>
      <p>Avec 10, 9 puis 8 répétitions à 65 kg, tu cumules 27 répétitions. Le volume de charge est de <strong>65 × 27 = 1 755 kg</strong>. Si tu changes de charge, multiplie chaque poids par les répétitions réellement effectuées, puis fais la somme.</p>
      <p>Avec deux haltères de 12 kg levés ensemble, saisis 24 kg. Si tu travailles un côté à la fois, compte chaque côté une seule fois. Au poids du corps, une charge externe de 0 kg donne un tonnage de 0 même si les répétitions demandent un effort. <a href="/blog/poids-du-corps-lest/">Comment noter le lest et l’assistance ?</a></p>
      <p>Tu peux saisir jusqu’à 30 séries. Pour comparer deux dates, garde les mêmes conventions. <a href="/blog/suivre-progression-musculation/">Un tonnage plus élevé suffit-il à prouver que tu progresses ?</a></p>
      <a class="button" href="/app/">Garder mes séries dans Sessio ↗</a>
    </div>'''
tool_page('/outils/volume/','Calculateur de volume en musculation','Calculateur de volume en musculation par série','Entre la charge et les répétitions de chaque série pour connaître le tonnage total, même si tu changes de poids en cours de séance.',volume)

def rss_item(a):
    link=ORIGIN+post_link(a)
    date=format_datetime(dt.datetime.fromisoformat(a['date']).replace(tzinfo=dt.timezone.utc),usegmt=True)
    return f'''<item><title>{esc(a['title'])}</title><link>{link}</link><guid>{link}</guid>
    <pubDate>{date}</pubDate><category>{a["category"]}</category>
    <description>{esc(a['excerpt'])}</description></item>'''

save('/blog/feed.xml','''<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel>
  <title>Le carnet de Sessio</title><link>https://sessio.fr/blog/</link><language>fr-FR</language>
  <atom:link href="https://sessio.fr/blog/feed.xml" rel="self" type="application/rss+xml"/>
  <description>Les guides pratiques de Sessio et le journal de Tymike94.</description>
  '''+'\n  '.join(rss_item(a) for a in sorted(JOURNAL+GUIDES,key=lambda x:x['date'],reverse=True))+'\n</channel></rss>')
save('/sitemap.xml','''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
''' + ''.join(f'  <url><loc>{ORIGIN}{url}</loc><lastmod>{date}</lastmod></url>\n' for url,date in sorted(DATES.items()))+'</urlset>')
print(len(DATES),'pages indexables,',len(POSTS),'articles, flux RSS et plan du site.')

