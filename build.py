#!/usr/bin/env python3
"""Genera la web estática de Volta BCN a partir de data/inmuebles.json y data/testimonios.json.

Uso:  python3 build.py   (escribe las páginas en esta misma carpeta)
Para añadir, editar o retirar un inmueble basta con modificar data/inmuebles.json
y poner sus fotos en inmuebles/<carpeta>/01.jpg, 02.jpg…  Después se vuelve a ejecutar.
"""
import json, os, re, html, datetime
import silabas, idiomes
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SITE = 'https://www.voltabcn.com'
TEL = '+34 647 224 442'
TEL_LINK = 'tel:+34647224442'
WA_LINK = 'https://wa.me/34647224442'
EMAIL = 'info@voltabcn.com'

# Google Ads: identificador de la cuenta (AW-…) y etiquetas de cada conversión.
# Mientras GADS['id'] esté vacío no se carga ninguna etiqueta de Google ni se muestra el banner de cookies.
GADS = {'id': 'AW-18582475358', 'labels': {'formulario': 'jeXwCKK2k9IdEN6k6JxF', 'tasador': 'w_zoCNm3k9IdEN6k6JxF', 'whatsapp': 'a6z8CNy3k9IdEN6k6JxF', 'telefono': 'lcuNCN-3k9IdEN6k6JxF'}}
YEAR = datetime.date.today().year

E = lambda s: html.escape(str(s), quote=True)
PROPS = json.load(open(ROOT / 'data/inmuebles.json', encoding='utf-8'))
TESTI = json.load(open(ROOT / 'data/testimonios.json', encoding='utf-8'))
PAGES = []  # para el sitemap
RAW = {}    # HTML en castellano antes de los guiones suaves, para generar /ca/

def url_of(p):
    return f"/{'alquilar' if p['operacion'] == 'alquiler' else 'comprar'}/{p['id']}/"

def foto(p, n=1, thumb=False):
    if p.get('sin_miniaturas'): thumb = False
    return f"/inmuebles/{p['carpeta']}/{'t/' if thumb else ''}{n:02d}.jpg"

# ───────────────────────── plantilla común ─────────────────────────
NAV = [('Comprar', '/comprar/'), ('Alquilar', '/alquilar/')]
OWN = [('Gestión integral de alquileres', 'Nos ocupamos del día a día', '/propietarios/gestion-integral/'),
       ('Alquiler de temporada', 'Gestión adaptada a la Ley 11/2025', '/propietarios/alquiler-temporada/'),
       ('Alquiler corporativo', 'Contratos directos con empresas', '/propietarios/alquiler-corporativo/'),
       ('Vende tu propiedad', 'Comercialización y venta', '/propietarios/vender/'),
       ('Valora tu inmueble', 'Estimación orientativa', '/propietarios/valorar/')]

def header(path, overlay=False):
    def cur(href): return ' aria-current="page"' if path.startswith(href) else ''
    own_cur = ' is-current' if path.startswith('/propietarios/') else ''
    own = ''.join(f'<a href="{h}"><b>{t}</b><small>{s}</small></a>' for t, s, h in OWN)
    links = ''.join(f'<a href="{h}"{cur(h)}>{t}</a>' for t, h in NAV)
    return f'''<a class="skip" href="#main">Saltar al contenido</a>
<header class="site-header{' overlay' if overlay else ''}">
  <div class="wrap bar">
    <a class="logo" href="/" aria-label="Volta, inicio">VOLT<span>A</span></a>
    <nav class="nav" aria-label="Principal">
      {links}
      <div class="dd{own_cur}"><button type="button" aria-expanded="false" aria-haspopup="true">Propietarios <i></i></button>
        <div class="dd-panel">{own}</div></div>
      <a href="/nosotros/"{cur('/nosotros/')}>Nosotros</a>
      <a href="/contacto/"{cur('/contacto/')}>Contacto</a>
    </nav>
    {idiomes.switch(path)}
    <a class="header-cta" href="{TEL_LINK}">{TEL}</a>
    <button class="burger" type="button" aria-label="Abrir menú" aria-expanded="false" aria-controls="mnav"><span></span></button>
  </div>
</header>
<div class="mnav" id="mnav" aria-hidden="true">
  <button class="mnav-close" type="button" aria-label="Cerrar menú">×</button>
  <a href="/">Inicio</a><a href="/comprar/">Comprar</a><a href="/alquilar/">Alquilar</a>
  <div class="sub"><p>Propietarios</p>{''.join(f'<a href="{h}">{t}</a>' for t, s, h in OWN)}</div>
  <a href="/nosotros/">Nosotros</a><a href="/contacto/">Contacto</a>
  {idiomes.switch(path, mobile=True)}
  <div class="contact"><a href="{TEL_LINK}">{TEL}</a><a href="mailto:{EMAIL}">{EMAIL}</a><a href="{WA_LINK}" rel="noopener" target="_blank">WhatsApp</a></div>
</div>'''

def footer():
    return f'''<footer class="site-footer">
  <div class="wrap">
    <div class="foot">
      <div><a class="logo" href="/">VOLT<span style="color:var(--orange)">A</span></a>
        <p>Gestión integral, alquiler y compraventa de viviendas en Barcelona.</p>
        <p><a href="mailto:{EMAIL}">{EMAIL}</a><br><a href="{TEL_LINK}">{TEL}</a></p></div>
      <div><h4>Inmuebles</h4><ul><li><a href="/alquilar/">Alquilar</a></li><li><a href="/comprar/">Comprar</a></li></ul></div>
      <div><h4>Propietarios</h4><ul>{''.join(f'<li><a href="{h}">{t}</a></li>' for t, s, h in OWN)}</ul></div>
      <div><h4>Volta</h4><ul><li><a href="/nosotros/">Nosotros</a></li><li><a href="/opiniones/">Opiniones</a></li><li><a href="/contacto/">Contacto</a></li></ul></div>
    </div>
    <div class="foot-bottom"><span>© {YEAR} Volta BCN · Barcelona</span>
      <nav aria-label="Legal"><a href="/aviso-legal/">Aviso legal</a><a href="/privacidad/">Política de privacidad</a><a href="/cookies/">Política de cookies</a>{'<button type="button" class="linkbtn" data-cookies-open>Configurar cookies</button>' if GADS['id'] else ''}</nav></div>
  </div>
</footer>'''

def ads_head():
    """Consent Mode v2 en modo básico: todo denegado hasta que la persona acepta en el banner.
    La etiqueta de Google (gtag.js) solo se descarga después de aceptar (lo hace volta.js)."""
    if not GADS['id']:
        return ''
    cfg = json.dumps(GADS)
    return (f"\n<script>window.VOLTA_ADS={cfg};window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}"
            "gtag('consent','default',{ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied',analytics_storage:'denied'});"
            "gtag('set','ads_data_redaction',true);</script>")

def cookie_banner():
    if not GADS['id']:
        return ''
    return '''<div class="cookies" id="cookies" role="dialog" aria-live="polite" aria-label="Cookies" hidden>
  <p>Usamos cookies propias para que la web funcione y, solo si lo aceptas, cookies de Google Ads para medir qué anuncios nos traen contactos. <a href="/cookies/">Más información</a></p>
  <div class="cookies-btns"><button type="button" class="btn btn-ghost" data-consent="no">Rechazar</button><button type="button" class="btn btn-primary" data-consent="yes">Aceptar</button></div>
</div>'''

def sin_punto(doc):
    """Quita el punto final de los títulos (h1/h2/h3) de menos de 7 palabras."""
    def fix(m):
        inner = m.group(2)
        txt = re.sub(r'<[^>]+>', '', inner).strip()
        if txt.endswith('.') and not txt.endswith('..') and len(txt.split()) < 7:
            i = inner.rfind('.')
            inner = inner[:i] + inner[i+1:]
        return m.group(1) + inner + m.group(3)
    return re.sub(r'(<h[123][^>]*>)(.*?)(</h[123]>)', fix, doc, flags=re.S)

def page(path, title, desc, body, overlay=False, jsonld=None, image='/assets/img/og-volta.jpg', index=True, extra_head='', lang='es'):
    canonical = SITE + path
    ld = ''.join(f'<script type="application/ld+json">{json.dumps(j, ensure_ascii=False)}</script>' for j in (jsonld or []))
    doc = f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
{'<meta name="robots" content="noindex,follow">' if not index else ''}
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="website"><meta property="og:locale" content="{'en_GB' if lang == 'en' else 'es_ES'}"><meta property="og:site_name" content="Volta BCN">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{canonical}"><meta property="og:image" content="{SITE}{image}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#1a1a1a">
<link rel="icon" href="/assets/img/favicon.svg" type="image/svg+xml">
<link rel="preload" href="/assets/fonts/montserrat.woff" as="font" type="font/woff" crossorigin>
<link rel="stylesheet" href="/assets/css/volta.css?v=1794100000">
{extra_head}{ld}{ads_head()}
</head>
<body>
{header(path, overlay)}
<main id="main">
{body}
</main>
{footer()}
{cookie_banner()}
<script src="https://cdn.jsdelivr.net/npm/@emailjs/browser@3/dist/email.min.js" defer></script>
<script src="/assets/js/volta.js?v=1793300000" defer></script>
</body>
</html>
'''
    doc = re.sub(r'<div class="eyebrow">.*?</div>\s*', '', doc)   # sin mini títulos sobre los apartados
    doc = sin_punto(doc)
    if lang == 'es' and not path.endswith('.html'):
        RAW[path] = (doc, index)
    doc = idiomes.finalize(doc, path, lang, SITE, index)
    if lang == 'es':
        doc = silabas.html(doc)                                       # guiones suaves para el texto justificado
    out = ROOT / path.lstrip('/') / 'index.html' if path.endswith('/') else ROOT / path.lstrip('/')
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(doc, encoding='utf-8')
    if index:
        PAGES.append(path)

def crumbs(*items):
    parts = ['<a href="/">Inicio</a>'] + [f'<a href="{h}">{E(t)}</a>' if h else f'<span aria-current="page" style="margin:0">{E(t)}</span>' for t, h in items]
    return '<nav class="crumbs" aria-label="Migas de pan">' + '<span>/</span>'.join(parts) + '</nav>'

def breadcrumb_ld(*items):
    lst = [('Inicio', '/')] + list(items)
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + h} for i, (n, h) in enumerate(lst)]}

ORG = {"@context": "https://schema.org", "@type": "RealEstateAgent", "@id": SITE + "/#organizacion", "name": "Volta BCN",
       "alternateName": "Volta", "url": SITE + "/", "logo": SITE + "/assets/img/favicon.svg", "image": SITE + "/assets/img/og-volta.jpg",
       "email": EMAIL, "telephone": TEL.replace(' ', ''),
       "areaServed": [{"@type": "City", "name": "Barcelona"}] + [{"@type": "Place", "name": f"{d}, Barcelona"} for d in
                     ('Eixample', 'Gràcia', 'Sarrià-Sant Gervasi', 'Les Corts', 'Sant Martí', 'Sants-Montjuïc', 'Horta-Guinardó', 'Ciutat Vella', 'Sant Andreu', 'Nou Barris')],
       "address": {"@type": "PostalAddress", "addressLocality": "Barcelona", "addressRegion": "Cataluña", "addressCountry": "ES"},
       "memberOf": [{"@type": "Organization", "name": "API – Agents de la Propietat Immobiliària"}, {"@type": "Organization", "name": "AICAT – Agents Immobiliaris de Catalunya"}],
       "knowsAbout": ["Gestión integral de alquileres", "Alquiler de temporada", "Alquiler corporativo", "Property management", "Compraventa de viviendas"],
       "description": "Gestión integral de propiedades, alquiler de temporada y corporativo y compraventa de viviendas en Barcelona.",
       # Cuando tengas el Perfil de Empresa de Google, LinkedIn o Instagram, añade sus URL aquí:
       "sameAs": []}
ORG = {k: v for k, v in ORG.items() if v != []}
WEBSITE = {"@context": "https://schema.org", "@type": "WebSite", "@id": SITE + "/#web", "name": "Volta BCN", "url": SITE + "/",
           "inLanguage": "es-ES", "publisher": {"@id": SITE + "/#organizacion"}}

def faq_ld(qas):
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qas]}


SIMG = {
 'nosotros-equipo': (740, 'Dos personas revisando los planos de una vivienda en la oficina'),
 'temporada-ley': (720, 'Firma de un contrato de alquiler con las llaves sobre la mesa'),
 'temporada-faq': (650, 'Balcón de un piso del Eixample con mesa y sillas'),
 'gestion-faq': (580, 'Salón luminoso con balcón en un piso señorial de Barcelona'),
 'temporada-que-hacemos': (550, 'Entrega de llaves en la puerta de una vivienda'),
 'temporada-dos-modelos': (520, 'Mesa de trabajo con documentación y portátil junto a un balcón'),
 'gestion-socio': (510, 'Propietarios revisando la información de su vivienda en una tableta'),
 'gestion-servicio': (480, 'Dormitorio preparado con toallas y llaves para la llegada del inquilino'),
 'corporativo-empresa': (430, 'Profesional con maleta entrando en un piso amueblado'),
 'corporativo-propietarios-empresas': (430, 'Escritorio de teletrabajo junto a un balcón en Barcelona'),
 'corporativo-faq': (430, 'Dormitorio de un piso amueblado con balcón a la calle'),
 'valorar-decision': (340, 'Fachadas de edificios señoriales en una calle arbolada del Eixample'),
 'comprar-hablemos': (490, 'Portal de madera de una finca señorial de Barcelona'),
 'vender-cuentanos': (490, 'Salón con suelo hidráulico y balcón abierto'),
 'temporada-hablemos': (490, 'Terraza con vistas a la Sagrada Família'),
 'corporativo-hablemos': (490, 'Piso amueblado con zona de trabajo, comedor y salón'),
 'alquilar-encontrarlo': (420, 'Salón de un piso señorial visto desde la puerta de entrada'),
 'inicio-tasador': (400, 'Terraza con vistas a Barcelona y a la Sagrada Família'),
 'valorar-tasador': (400, 'Balcones de hierro forjado en una fachada modernista'),
}

def simg(name):
    if not name: return ''
    h, alt = SIMG[name]
    return f'<figure class="sec-img"><img src="/assets/img/secciones/{name}.webp" alt="{E(alt)}" loading="lazy" decoding="async" width="1050" height="{h}"></figure>'

def faq_block(qas, title='Preguntas <em>frecuentes.</em>', eyebrow='Dudas habituales', img=None):
    items = ''.join(f'<details class="faq-item"><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in qas)
    return f'''<section class="section" aria-labelledby="faq-h"><div class="wrap split">
  <div><div class="eyebrow">{eyebrow}</div><h2 id="faq-h" class="display">{title}</h2>{simg(img)}</div>
  <div class="faq">{items}</div></div></section>'''

# ───────────────────────── componentes ─────────────────────────
def badge(p):
    if p['estado'] == 'vendido': return '<span class="badge sold">Vendido</span>'
    if p['estado'] == 'alquilado': return '<span class="badge sold">Alquilado</span>'
    if p['operacion'] == 'alquiler': return f'<span class="badge rent">{E(p["modalidad"])}</span>'
    return '<span class="badge">En venta</span>'

def meta(p):
    bits = ([f"{p['superficie']} m²"] if p.get('superficie') else []) + [f"{p['habitaciones']} hab."]
    b = str(p.get('banos') or '')
    if b.isdigit(): bits.append(f"{b} {'baño' if b == '1' else 'baños'}")
    elif b: bits.append(re.sub(r'^1\b', '1 baño', b))
    else: bits.append(next((c for c in p['caracteristicas'] if 'suite' in c), ''))
    return ''.join(f'<span>{E(b)}</span>' for b in bits if b)

def card(p, cls='', thumb=True, data=False, n=1):
    attrs = (f' data-item data-barrio="{E(p["distrito"])}" data-hab="{p["habitaciones"]}" data-estado="{p["estado"]}"' if data else '')
    return f'''<a class="prop reveal {cls}" href="{url_of(p)}"{attrs}>
  <div class="media"><img src="{foto(p, n, thumb)}" alt="{E(p['alts'][n-1])} · {E(p['titulo'])}" loading="lazy" width="900" height="675">{badge(p)}</div>
  <div class="info"><div class="zone">{E(p['barrio'])}</div><h3>{E(p['titulo'])}</h3>
    <div class="meta">{meta(p)}</div><span class="more">Ver propiedad</span></div>
</a>'''

def consent(en=False):
    if en:
        return '''<label class="consent"><input type="checkbox" name="privacidad" required> <span>I have read and accept the <a href="/privacidad/">privacy policy</a> and authorise Volta to contact me about this request.</span></label>'''
    return '''<label class="consent"><input type="checkbox" name="privacidad" required> <span>He leído y acepto la <a href="/privacidad/">política de privacidad</a> y autorizo a Volta a contactarme en relación con esta solicitud.</span></label>'''

def contact_form(kind, button='Enviar', interests=None, inmueble=None, message_ph='Cuéntanos qué necesitas', checked=None, en=False):
    L = dict(n='Name', t='Phone', e='Email', m='Message', i='I am interested in') if en else dict(n='Nombre', t='Teléfono', e='Email', m='Mensaje', i='Me interesa')
    ints = ''
    if interests:
        ints = f'<fieldset class="field"><legend>{L["i"]}</legend><div class="choices">' + ''.join(
            f'<label><input type="checkbox" name="interes" value="{E(i)}"{" checked" if i == checked else ""}><span>{E(i)}</span></label>' for i in interests) + '</div></fieldset>'
    hid = f'<input type="hidden" name="inmueble" value="{E(inmueble)}">' if inmueble else ''
    return f'''<form class="form" data-form="{E(kind)}" novalidate>
  {hid}
  <div class="field"><label for="{kind}-n">{L['n']}</label><input id="{kind}-n" type="text" name="nombre" autocomplete="name" required></div>
  <div class="row"><div class="field"><label for="{kind}-t">{L['t']}</label><input id="{kind}-t" type="tel" name="telefono" autocomplete="tel" required></div>
  <div class="field"><label for="{kind}-e">{L['e']}</label><input id="{kind}-e" type="email" name="email" autocomplete="email" required></div></div>
  {ints}
  <div class="field"><label for="{kind}-m">{L['m']}</label><textarea id="{kind}-m" name="mensaje" placeholder="{E(message_ph)}"></textarea></div>
  {consent(en)}
  <button class="btn btn-primary" type="submit" data-label="{E(button)}">{E(button)}</button>
  <p class="form-msg" role="status" hidden></p>
</form>'''

BARRIOS = open(ROOT / 'data/barrios.html', encoding='utf-8').read()

def tasador(heading_tag='h2', img=None):
    return f'''<div class="tasador">
  <div class="reveal">
    <div class="eyebrow">Valora tu inmueble</div>
    <{heading_tag} class="display">Cuánto vale <em>tu piso?</em></{heading_tag}>
    <p class="lead" style="margin-top:1.4rem">Obtén una estimación orientativa del valor de venta y de la renta mensual de tu vivienda, calculada con datos de mercado por barrio. Después lo revisamos contigo, sin compromiso.</p>
    <div class="tas-steps">
      <div><span class="emo" aria-hidden="true">🏙️</span><span class="t"><b>Datos por barrio</b>Precios actualizados zona a zona</span></div>
      <div><span class="emo" aria-hidden="true">⚖️</span><span class="t"><b>Regulación incluida</b>Impacto real de la Ley de Vivienda en Cataluña</span></div>
      <div><span class="emo" aria-hidden="true">📊</span><span class="t"><b>Venta y alquiler</b>Comparativa completa de opciones</span></div>
    </div>
    {simg(img)}
  </div>
  <div class="tas-box reveal">
    <form class="form" data-tasador novalidate>
      <div class="field"><label for="tz-b">Barrio</label><select id="tz-b" name="barrio" required><option value="">Selecciona un barrio</option>{BARRIOS}</select></div>
      <div class="row"><div class="field"><label for="tz-m">Metros cuadrados</label><input id="tz-m" type="number" name="metros" min="20" max="1000" placeholder="Ej. 85" required></div>
      <div class="field"><label for="tz-h">Habitaciones</label><select id="tz-h" name="habitaciones" required><option value="">Selecciona</option><option>1</option><option>2</option><option>3</option><option>4</option><option value="5 o más">5 o más</option></select></div></div>
      <div class="field"><label for="tz-s">Estado</label><select id="tz-s" name="estado" required><option value="">Selecciona</option><option value="reformar">A reformar</option><option value="bueno">Buen estado</option><option value="reformado">Reformado</option><option value="lujo">Lujo / alta calidad</option></select></div>
      <fieldset class="field"><legend>Qué te planteas?</legend><div class="choices">
        <label><input type="radio" name="interes" value="Vender" required><span>Vender</span></label>
        <label><input type="radio" name="interes" value="Alquilar"><span>Alquilar</span></label>
        <label><input type="radio" name="interes" value="Delegar la gestión"><span>Delegar la gestión</span></label>
        <label><input type="radio" name="interes" value="Aún no lo sé"><span>Aún no lo sé</span></label></div></fieldset>
      <div class="field"><label for="tz-n">Nombre</label><input id="tz-n" type="text" name="nombre" autocomplete="name" required></div>
      <div class="row"><div class="field"><label for="tz-t">Teléfono</label><input id="tz-t" type="tel" name="telefono" autocomplete="tel" required></div>
      <div class="field"><label for="tz-e">Email</label><input id="tz-e" type="email" name="email" autocomplete="email" required></div></div>
      {consent()}
      <button class="btn btn-primary" type="submit">Calcular estimación</button>
      <p class="form-msg" role="status" hidden></p>
    </form>
    <div class="result" aria-live="polite">
      <div class="two"><div><small>Valor de venta estimado</small><b data-r="venta">—</b><span class="rg" data-r="venta-rg"></span></div>
      <div><small>Renta mensual estimada</small><b data-r="alq">—</b><span class="rg" data-r="alq-rg"></span></div></div>
      <p class="disc">Estimación orientativa calculada con precios medios por barrio. No es una tasación oficial: cada vivienda requiere una visita para valorarla con precisión.</p>
    </div>
  </div>
</div>'''

def stars(n):
    return '<span class="stars" aria-label="' + f'{n} de 5">' + '★' * n + '<i>' + '★' * (5 - n) + '</i></span>'

AVG = sum(t['valoracion'] for t in TESTI) / len(TESTI)
AVG_S = f'{AVG:.1f}'.replace('.', ',')

def testimonials_block():
    slides = ''.join(f'''<div class="quote-slide{' on' if i == 0 else ''}"><blockquote>{E(t['texto'])}</blockquote>
      <p class="who"><b>{E(t['nombre'])}</b> · {E(t['rol'])} · {E(t['barrio'])} &nbsp; {stars(t['valoracion'])}</p></div>''' for i, t in enumerate(TESTI[:8]))
    return f'''<section class="section" aria-labelledby="t-h"><div class="wrap testi">
  <div class="score reveal"><div class="eyebrow">Opiniones</div><h2 id="t-h" class="sr-only">Opiniones de propietarios</h2>
    <b>{AVG_S}</b>{stars(5)}<p>Valoración media de {len(TESTI)} propietarios que confían en Volta.</p></div>
  <div class="reveal"><div class="quote-slider" data-slider>{slides}</div>
    <div class="slider-nav"><button class="prev" type="button" aria-label="Opinión anterior">←</button><button class="next" type="button" aria-label="Opinión siguiente">→</button><span class="pos"></span><a class="link" href="/opiniones/">Ver las {len(TESTI)} opiniones</a></div></div>
</div></section>'''

CORP = [('amazon','Amazon'),('apple','Apple'),('samsung','Samsung'),('facebook','Facebook'),('netflix','Netflix'),('coca-cola','Coca-Cola'),
        ('tesla','Tesla'),('audi','Audi'),('cupra','Cupra'),('byd','BYD'),('siemens','Siemens'),('lg','LG'),('cisco','Cisco'),('oracle','Oracle'),
        ('accenture','Accenture'),('capgemini','Capgemini'),('deloitte','Deloitte'),('ey','EY'),('kpmg','KPMG'),('pwc','PwC'),
        ('inditex','Inditex'),('mango','Mango'),('desigual','Desigual'),('puig','Puig'),('grifols','Grifols'),('naturgy','Naturgy'),
        ('danone','Danone'),('condis','Condis'),('fc-barcelona','FC Barcelona'),('rcd-espanyol','RCD Espanyol'),('americas-cup',"America's Cup")]
CORP_TEXT = ['Nestlé', 'Glovo']   # sin logo en el material facilitado
TALL = {'apple','audi','cupra','fc-barcelona','rcd-espanyol','americas-cup','condis','cisco'}
def corp_block():
    logos = ''.join(f'<li{" class=\"tall\"" if k in TALL else ""}><img src="/assets/img/empresas/{k}.png" alt="{E(n)}" loading="lazy"></li>' for k, n in CORP)
    logos += ''.join(f'<li class="txt">{E(n)}</li>' for n in CORP_TEXT)
    return f'''<section class="section bg-light" aria-labelledby="c-h"><div class="wrap">
  <div class="corp reveal"><div><div class="eyebrow">Alojamiento corporativo</div><h2 id="c-h" class="display">La confianza de <em>grandes compañías.</em></h2></div>
    <p class="lead">Nos hace mucha ilusión haber trabajado de la mano de estas compañías y haber alojado a sus profesionales en Barcelona. Cada estancia ha sido una oportunidad para demostrar lo que mejor sabemos hacer: ofrecer viviendas de calidad y un servicio cercano, a la altura de empresas nacionales e internacionales tan exigentes.</p></div>
  <ul class="corp-logos reveal" aria-label="Empresas cuyos profesionales hemos alojado">{logos}</ul>
</div></section>'''

STEPS = [('Conocemos tu vivienda', 'Visitamos el inmueble, escuchamos lo que necesitas y te proponemos la estrategia y la modalidad de alquiler que mejor encajan.'),
         ('La preparamos y la comercializamos', 'Coordinamos la puesta a punto y las fotografías, publicamos el anuncio y organizamos las visitas.'),
         ('Elegimos al inquilino contigo', 'Seleccionamos perfiles solventes, formalizamos el contrato y hacemos la entrada en la vivienda.'),
         ('La cuidamos durante toda la estancia', 'Atendemos al inquilino, resolvemos incidencias con nuestro equipo de mantenimiento y te mantenemos informado.')]
def steps_block(dark=False, title='Cómo <em>trabajamos.</em>', orange=False):
    s = ''.join(f'<div class="step reveal"><h3>{t}</h3><p>{d}</p></div>' for t, d in STEPS)
    return f'''<section class="section{' bg-dark' if dark else ''}{' bg-orange' if orange else ''}" aria-labelledby="s-h"><div class="wrap">
  <div class="eyebrow">El proceso</div><h2 id="s-h" class="display">{title}</h2>
  <div class="steps">{s}</div></div></section>'''

PILLARS = [('Un único interlocutor para el inquilino', 'El inquilino se comunica directamente con Volta para resolver consultas, incidencias y cualquier necesidad de la vivienda. Tú no recibes esas llamadas.', ''),
           ('Equipo interno de mantenimiento', 'Contamos con un equipo propio que nos permite coordinar reparaciones, mantenimiento y necesidades operativas con más agilidad y control.', ' key'),
           ('Tranquilidad para el propietario', 'Delegas la gestión diaria en un equipo profesional, mantienes la visibilidad sobre tu inmueble y participas en las decisiones que requieren tu autorización.', '')]
def pillars():
    return '<div class="pillars">' + ''.join(f'<div class="pillar reveal{k}"><span class="n">0{i+1}</span><h3>{t}</h3><p>{d}</p></div>' for i, (t, d, k) in enumerate(PILLARS)) + '</div>'

def compare_img():
    # Hueco reservado bajo "Gestión habitual de un alquiler". Cuando exista assets/img/secciones/comparativa.webp se muestra aquí.
    f = ROOT / 'assets/img/secciones/comparativa.webp'
    if f.exists():
        return '<figure class="compare-img"><img src="/assets/img/secciones/comparativa.webp" alt="" loading="lazy" decoding="async"></figure>'
    return '<div class="compare-img" aria-hidden="true"></div>'

def compare():
    trad = ['Comercialización', 'Visitas', 'Selección de inquilino', 'Formalización del contrato']
    vol = ['Comercialización', 'Selección de inquilinos', 'Formalización del contrato']
    plus = ['Atención al inquilino durante toda la estancia', 'Gestión de incidencias', 'Mantenimiento con equipo propio', 'Limpiezas', 'Check-in y check-out', 'Supervisión de la vivienda', 'Gestión continuada']
    return f'''<div class="compare reveal">
  <div><h3>Gestión habitual de un alquiler</h3><ul>{''.join(f'<li>{x}</li>' for x in trad)}</ul>{compare_img()}</div>
  <div class="vol"><h3>Gestión integral <span>Volta</span></h3><ul>{''.join(f'<li>{x}</li>' for x in vol)}{''.join(f'<li class="plus">{x}</li>' for x in plus)}</ul></div>
</div>
<p class="compare-note">Muchas agencias hacen un trabajo excelente encontrando inquilino. Nuestra propuesta es distinta: seguimos a cargo de la vivienda después de la firma.</p>'''

def cta_band():
    return f'''<section class="section bg-dark" aria-labelledby="cta-h"><div class="wrap cta-band">
  <div class="reveal"><div class="eyebrow">Hablemos</div><h2 id="cta-h" class="display">Cuéntanos qué tienes en mente. <em>Te escuchamos.</em></h2>
    <p class="lead" style="margin-top:1.4rem">Tanto si quieres delegar la gestión de tu vivienda como si buscas piso o estás pensando en vender, una conversación es el mejor punto de partida.</p>
    <div class="actions" style="margin-top:2rem"><a class="btn btn-primary" href="/contacto/">Escríbenos</a></div></div>
  <div class="channels reveal">
    <a href="{TEL_LINK}"><span>{TEL}</span><small>Teléfono</small></a>
    <a href="{WA_LINK}" target="_blank" rel="noopener"><span>Escríbenos por WhatsApp</span><small>WhatsApp</small></a>
    <a href="mailto:{EMAIL}"><span>{EMAIL}</span><small>Email</small></a>
  </div></div></section>'''

# ───────────────────────── páginas ─────────────────────────
def home():
    avail = [p for p in PROPS if p['estado'] == 'disponible']
    big = next((p for p in avail if p['id'] == 'piso-diseno-terraza-passeig-sant-joan'), avail[0])
    rest = [p for p in avail if p['id'] in ('piso-obra-nueva-poblenou-22', 'atico-terraza-eixample')]
    hero_alt = 'Salón con vigas de madera de un apartamento gestionado por Volta en el Gòtic'
    body = f'''
<section class="hero" aria-labelledby="h1">
  <div class="hero-badges wrap"><img src="/assets/img/api-certificado-blanco.png" alt="Miembros de API y AICAT, agentes inmobiliarios certificados" width="1200" height="255"></div>
  <div class="hero-bg" role="img" aria-label="{hero_alt}" style="background-image:url(/assets/img/hero.jpg)"></div>
  <div class="hero-main"><div class="wrap"><div style="max-width:780px">
    <div class="eyebrow">Gestión · Alquiler · Compraventa</div>
    <h1 id="h1"><small class="h1-kw">Gestión de alquileres en Barcelona</small>Tu propiedad, <span>nuestra gestión</span></h1>
    <p class="lead hero-lead">Gestionamos, alquilamos y comercializamos propiedades en Barcelona, ofreciendo un servicio integral y personalizado para que cada propietario disfrute de su inversión sin ocuparse de la gestión diaria.</p>
    <div class="actions"><a class="btn btn-primary" href="/propietarios/gestion-integral/">Descubre nuestra gestión</a><a class="btn btn-ghost" href="#inmuebles">Explora nuestros inmuebles</a></div>
  </div></div></div>
  <nav class="doors" aria-label="Accesos rápidos">
    <a class="door" href="/propietarios/gestion-integral/"><span><small>Soy propietario</small><b>Que Volta gestione mi piso</b></span><span class="arr" aria-hidden="true">→</span></a>
    <a class="door" href="/alquilar/"><span><small>Busco vivienda</small><b>Alquiler temporal y corporativo</b></span><span class="arr" aria-hidden="true">→</span></a>
    <a class="door" href="/comprar/"><span><small>Comprar o vender</small><b>Compraventa en Barcelona</b></span><span class="arr" aria-hidden="true">→</span></a>
  </nav>
</section>

<section class="section" aria-labelledby="i-h"><div class="wrap intro">
  <div class="reveal"><div class="eyebrow">Quiénes somos</div><h2 id="i-h" class="sr-only">Quiénes somos</h2>
    <p class="big">Somos un equipo de Barcelona que <em>cuida</em> viviendas: las alquilamos, las vendemos y, sobre todo, las gestionamos.</p>
    <figure class="intro-photo"><img src="/assets/img/visita.jpg" alt="Agente de Volta enseñando un piso a una pareja interesada en alquilarlo" loading="lazy" width="1400" height="933"></figure></div>
  <div class="reveal"><p class="lead">Una inmobiliaria suele terminar su trabajo cuando se firma el contrato. Nosotros empezamos ahí. Comercializamos tu vivienda y, después, seguimos a cargo de ella durante toda la estancia del inquilino: atendemos sus llamadas, coordinamos el mantenimiento y te mantenemos informado.</p>
    <div class="cols"><div><b>Para propietarios</b>Gestión integral de alquileres, venta y valoración de tu vivienda.</div><div><b>Para quien busca casa</b>Viviendas en alquiler temporal, corporativo y en venta en Barcelona.</div></div>
    <p style="margin-top:1.6rem"><a class="link" href="/nosotros/">Conoce Volta</a></p>
    <div class="api-badge"><img src="/assets/img/api-certificado.png" alt="API – Col·legis i associació d'agents immobiliaris (certificado) y AICAT – Agents immobiliaris de Catalunya" loading="lazy" width="1200" height="255"></div></div>
</div></section>

<section class="section bg-orange" id="valoracion" aria-label="Valoración de inmuebles"><div class="wrap">{tasador(img='inicio-tasador')}</div></section>

<section class="section" aria-labelledby="sv-h"><div class="wrap">
  <div class="eyebrow">Servicios</div><h2 id="sv-h" class="display">Tres formas de trabajar <em>con nosotros.</em></h2>
  <div class="services">
    <article class="svc-main reveal"><div class="ph" style="background-image:url(/inmuebles/eixample/01.jpg)" role="img" aria-label="Salón de un ático gestionado por Volta en el Eixample"></div>
      <div class="bd"><span class="tag">Nuestro servicio principal</span><h3 class="h3">Gestión integral de propiedades</h3>
      <p style="margin-top:.9rem">Nos encargamos de la comercialización y de toda la gestión operativa del inmueble durante la estancia del inquilino: atención, incidencias, mantenimiento, limpiezas, check-in y check-out.</p>
      <a class="link" href="/propietarios/gestion-integral/">Cómo funciona la gestión</a></div></article>
    <div class="svc-side">
      <article class="svc reveal"><span class="num">02</span><h3 class="h3">Alquiler de inmuebles</h3><p>Comercializamos viviendas de <a href="/propietarios/alquiler-temporada/" style="text-decoration:underline">alquiler de temporada</a> y <a href="/propietarios/alquiler-corporativo/" style="text-decoration:underline">alquiler corporativo</a> en Barcelona, preparadas para entrar a vivir.</p><a class="link" href="/alquilar/">Ver viviendas en alquiler</a></article>
      <article class="svc reveal"><span class="num">03</span><h3 class="h3">Compraventa</h3><p>Ayudamos a propietarios a vender su vivienda y a compradores a encontrar la propiedad que buscan.</p><a class="link" href="/propietarios/vender/">Vender con Volta</a></article>
    </div>
  </div>
</div></section>

<section class="section diff-light bg-light" aria-labelledby="d-h"><div class="wrap">
  <div class="eyebrow">Nuestra diferencia</div>
  <div class="diff-top">
    <div>
    <h2 id="d-h" class="diff-quote reveal">Tu inquilino nos llama a nosotros. <em>Tú disfrutas de tu propiedad.</em></h2>
    <p class="lead" style="margin-top:1.8rem">Cuando se estropea el lavavajillas, falla la caldera o surge una duda con los suministros, el inquilino contacta con Volta. Nuestro equipo recibe la consulta, coordina la solución y supervisa que la vivienda funcione. Tú solo intervienes cuando hace falta tu autorización.</p>
    </div>
    <figure class="diff-photo reveal"><img src="/assets/img/mantenimiento.jpg" alt="Técnico de mantenimiento trabajando colgado en la fachada de un edificio" loading="lazy" width="1400" height="1173"></figure>
  </div>
  {pillars()}
  <p style="margin-top:3rem"><a class="link" href="/propietarios/gestion-integral/">Todo lo que incluye la gestión integral</a></p>
</div></section>

<section class="section" id="inmuebles" aria-labelledby="p-h"><div class="wrap">
  <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:flex-end;gap:1.4rem">
    <div><div class="eyebrow">Inmuebles</div><h2 id="p-h" class="display">Viviendas que <em>gestionamos.</em></h2></div>
    <div class="actions"><a class="link" href="/alquilar/">Ver alquileres</a><a class="link" href="/comprar/">Ver viviendas en venta</a></div>
  </div>
  <div class="feat">{card(big, 'big', thumb=False)}<div class="stack">{''.join(card(p, n=7 if p['id'] == 'atico-terraza-eixample' else 1) for p in rest)}</div></div>
</div></section>

{corp_block()}
{steps_block(orange=True)}
{testimonials_block()}
{cta_band()}'''
    page('/', 'Volta BCN | Gestión integral, alquiler y venta de viviendas en Barcelona',
         'Gestionamos, alquilamos y comercializamos viviendas en Barcelona. Atención al inquilino y equipo propio de mantenimiento durante toda la estancia.',
         body, overlay=True, jsonld=[ORG, WEBSITE])

def catalog(op):
    is_rent = op == 'alquiler'
    path = '/alquilar/' if is_rent else '/comprar/'
    items = [p for p in PROPS if p['operacion'] == op]
    items.sort(key=lambda p: p['estado'] != 'disponible')
    distritos = sorted({p['distrito'] for p in items})
    opts = ''.join(f'<option>{E(d)}</option>' for d in distritos)
    estado = '' if is_rent else '<label>Disponibilidad<select data-filter="estado"><option value="">Todas</option><option value="disponible">En venta</option><option value="vendido">Vendidas</option></select></label>'
    title = 'Viviendas en <em>alquiler.</em>' if is_rent else 'Viviendas en <em>venta.</em>'
    lead = ('Pisos amueblados y preparados para entrar a vivir, en alquiler temporal y corporativo. Durante toda la estancia, el inquilino cuenta con Volta como interlocutor para cualquier necesidad.'
            if is_rent else 'Viviendas en venta en Barcelona y algunas de las operaciones que hemos acompañado. Pide información de cualquiera de ellas y te atendemos personalmente.')
    body = f'''<section class="page-head cat-head"><div class="wrap">{crumbs(('Alquilar' if is_rent else 'Comprar', None))}
  <div class="eyebrow">{'Alquilar' if is_rent else 'Comprar'}</div><h1 class="display">{title}</h1><p class="lead">{lead}</p>
  <img class="cat-sellos" src="/assets/img/sellos.png" alt="Miembros de API y AICAT, agentes inmobiliarios certificados" width="1400" height="303"></div></section>
<section class="section tight cat-list"><div class="wrap" data-catalog>
  <div class="catalog-tools" role="search">
    <label>Zona<select data-filter="barrio"><option value="">Toda Barcelona</option>{opts}</select></label>
    <label>Habitaciones<select data-filter="hab"><option value="">Cualquiera</option><option value="1">1 o más</option><option value="2">2 o más</option><option value="3">3 o más</option></select></label>
    {estado}<span class="count" data-count aria-live="polite"></span></div>
  <div class="grid">{''.join(card(p, data=True) for p in items)}</div>
  <p class="empty" data-empty hidden>No hay inmuebles con esos criterios ahora mismo. <a class="link" href="/contacto/">Cuéntanos qué buscas</a></p>
</div></section>
<section class="section bg-light"><div class="wrap split">
  <div><div class="eyebrow">{'Buscas algo concreto?' if is_rent else 'Tienes una vivienda en venta?'}</div><h2 class="display">{'Te ayudamos a <em>encontrarlo.</em>' if is_rent else 'Hablemos de <em>tu venta.</em>'}</h2>
    <p class="lead" style="margin-top:1.4rem">{'No todas nuestras viviendas se publican. Dinos qué necesitas, para cuándo y para cuánto tiempo, y te proponemos opciones.' if is_rent else 'Valoramos tu vivienda, preparamos la comercialización y te acompañamos hasta la firma.'}</p>{simg('alquilar-encontrarlo' if is_rent else 'comprar-hablemos')}</div>
  <div>{contact_form('busqueda-alquiler' if is_rent else 'busqueda-compra', 'Enviar solicitud', message_ph='Zona, fechas, número de personas, presupuesto orientativo…' if is_rent else 'Zona, tipo de vivienda, si buscas comprar o vender…')}</div>
</div></section>'''
    page(path, ('Pisos en alquiler temporal y corporativo en Barcelona' if is_rent else 'Pisos en venta en Barcelona') + ' | Volta BCN',
         ('Viviendas amuebladas en alquiler temporal y corporativo en Barcelona, con atención al inquilino durante toda la estancia.' if is_rent
          else 'Viviendas en venta en Barcelona comercializadas por Volta. Solicita información y visita.'),
         body, jsonld=[ORG, breadcrumb_ld(('Alquilar' if is_rent else 'Comprar', path))])

def ficha(p):
    path = url_of(p)
    is_rent = p['operacion'] == 'alquiler'
    fotos = [foto(p, n) for n in range(1, p['fotos'] + 1)]
    def pick(*keys):
        for k in keys:
            for j, a in enumerate(p['alts']):
                if a.lower().startswith(k):
                    return j
        return None
    idx = []
    for keys in (('salón', 'sala', 'comedor'), ('cocina',), ('dormitorio', 'suite', 'tercer dormitorio', 'segundo dormitorio'), ('baño', 'aseo')):
        j = pick(*keys)
        if j is not None and j not in idx: idx.append(j)
    if p.get('galeria'): idx = list(p['galeria'])
    if len(idx) < 5:
        extra = pick('terraza', 'piscina', 'balcón', 'vistas', 'despacho', 'comedor', 'segundo dormitorio', 'recibidor')
        if extra is not None and extra not in idx: idx.append(extra)
    for j in range(p['fotos']):
        if len(idx) >= 5: break
        if j not in idx: idx.append(j)
    gal = ''.join(f'<button type="button" data-open="{i}" aria-label="Ampliar foto: {E(p["alts"][i])}"><img src="{foto(p, i+1, n > 0)}" alt="{E(p["alts"][i])}" {"" if n == 0 else 'loading="lazy"'}></button>' for n, i in enumerate(idx))
    lat, lon = p['mapa']; d = 0.012
    bbox = f'{lon-d*1.6:.4f}%2C{lat-d:.4f}%2C{lon+d*1.6:.4f}%2C{lat+d:.4f}'
    services = (['Atención directa al inquilino durante toda la estancia', 'Gestión de incidencias', 'Mantenimiento con equipo propio', 'Limpiezas coordinadas', 'Check-in y check-out', 'Supervisión de la vivienda']
                if is_rent else ['Información completa del inmueble', 'Visitas acompañadas', 'Asesoramiento durante la negociación', 'Acompañamiento hasta la firma'])
    planos = ''
    if p.get('planos'):
        planos = '<div class="block"><h2>Planos</h2>' + ''.join(f'<a href="{x}" target="_blank" rel="noopener"><img src="{x}" alt="Plano de {E(p["titulo"])}" loading="lazy" style="border:1px solid var(--line)"></a>' for x in p['planos']) + '</div>'
    sold = p['estado'] in ('vendido', 'alquilado')
    op_label = 'Vendido' if p['estado'] == 'vendido' else ('Alquilado' if p['estado'] == 'alquilado' else (p['modalidad'] if is_rent else 'Venta'))
    banos_fact = f"<div><small>Baños</small><b>{E(p['banos'])}</b></div>" if p.get('banos') else '<div><small>Distribución</small><b>3 suites</b></div>'
    aside_title = 'Buscas algo parecido?' if sold else ('Solicita información' if not is_rent else 'Solicita información o visita')
    aside = f'''<aside class="aside" aria-labelledby="form-h"><h2 id="form-h">{aside_title}</h2>
  <p class="small muted">{'Esta vivienda ya no está disponible, pero podemos ayudarte a encontrar una similar.' if sold else 'Te respondemos personalmente con toda la información y la disponibilidad.'}</p>
  <div class="price-note"><span>Precio</span><b>Solicitar información</b></div>
  {contact_form('ficha', 'Solicitar información' if not sold else 'Enviar', interests=None if sold else ['Más información', 'Solicitar visita'], inmueble=p['titulo'] + ' · ' + p['barrio'], message_ph='Fechas, número de personas, preguntas…' if is_rent else 'Cuéntanos qué te gustaría saber', checked=None if sold else 'Más información')}
  <p class="small muted" style="margin-top:1rem">También por <a class="link" href="{WA_LINK}" target="_blank" rel="noopener">WhatsApp</a> o en el <a href="{TEL_LINK}" style="text-decoration:underline">{TEL}</a>.</p>
</aside>'''
    body = f'''<section class="section tight" style="padding-bottom:0"><div class="wrap">
  {crumbs(('Alquilar' if is_rent else 'Comprar', '/alquilar/' if is_rent else '/comprar/'), (p['titulo'], None))}
  <div class="eyebrow">{E(op_label)} · {E(p['barrio'])}</div>
  <h1 class="display" style="max-width:20ch">{E(p['titulo'])}</h1>
  <div class="gallery">{gal}<button class="all" type="button" data-open="0">Ver las {p['fotos']} fotos</button></div>
  <div class="detail">
    <div>
      <div class="facts">{f"<div><small>Superficie</small><b>{p['superficie']} m²</b></div>" if p.get('superficie') else ''}<div><small>Habitaciones</small><b>{p['habitaciones']}</b></div>{banos_fact}<div><small>Operación</small><b>{E(op_label)}</b></div></div>
      <div class="prose">{''.join(f'<p>{E(x)}</p>' for x in p['descripcion'])}</div>
      <div class="block"><h2>Características</h2><ul class="ticks">{''.join(f'<li>{E(x)}</li>' for x in p['caracteristicas'])}</ul></div>
      {('<div class="block"><h2>Equipamiento</h2><ul class="ticks">' + ''.join(f'<li>{E(x)}</li>' for x in p['equipamiento']) + '</ul></div>') if p.get('equipamiento') else ''}
      <div class="block"><h2>{'Servicios Volta durante la estancia' if is_rent else 'Cómo te acompañamos'}</h2><ul class="ticks">{''.join(f'<li>{E(x)}</li>' for x in services)}</ul></div>
      {planos}
      <div class="block"><h2>Ubicación</h2>
        <iframe class="map" title="Mapa aproximado de {E(p['barrio'])}" loading="lazy" referrerpolicy="no-referrer" src="https://www.openstreetmap.org/export/embed.html?bbox={bbox}&amp;layer=mapnik"></iframe>
        <p class="map-note">Ubicación aproximada: {E(p['barrio'])}, {E(p['distrito'])}. La dirección exacta se facilita al concertar la visita.</p></div>
    </div>
    {aside}
  </div>
</div></section>
<div class="lb" id="lb" role="dialog" aria-modal="true" aria-label="Galería de fotos" hidden>
  <button class="x" type="button" aria-label="Cerrar">×</button><button class="pv" type="button" aria-label="Foto anterior">‹</button>
  <figure><img alt=""><figcaption></figcaption></figure><button class="nx" type="button" aria-label="Foto siguiente">›</button></div>
<script type="application/json" id="gallery-data">{json.dumps({'titulo': p['titulo'], 'fotos': fotos, 'alts': p['alts']}, ensure_ascii=False)}</script>
<section class="section bg-light tight"><div class="wrap" style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:1.4rem">
  <h2 class="h3">{'Más viviendas en alquiler' if is_rent else 'Más viviendas en venta'}</h2><a class="link" href="{'/alquilar/' if is_rent else '/comprar/'}">Ver catálogo completo</a></div></section>'''
    res = {"@context": "https://schema.org", "@type": "Apartment", "name": p['titulo'], "description": p['resumen'], "url": SITE + path,
           "image": [SITE + f for f in fotos[:6]],
           "numberOfRooms": p['habitaciones'],
           **({"floorSize": {"@type": "QuantitativeValue", "value": p['superficie'], "unitCode": "MTK"}} if p.get('superficie') else {}),
           "address": {"@type": "PostalAddress", "addressLocality": "Barcelona", "addressRegion": "Cataluña", "addressCountry": "ES"},
           "containedInPlace": {"@type": "Place", "name": f"{p['barrio']}, {p['distrito']}, Barcelona"}}
    t_seo = f"{p['titulo']} · {p['barrio']} | Volta BCN"
    if len(t_seo) > 65 or p['barrio'].split()[-1].lower() in p['titulo'].lower():
        t_seo = f"{p['titulo']}, Barcelona | Volta BCN"
    page(path, t_seo, f"{p['resumen']} " + (f"{p['superficie']} m², " if p.get('superficie') else '') + f"{p['habitaciones']} hab. Solicita información.",
         body, jsonld=[res, breadcrumb_ld(('Alquilar' if is_rent else 'Comprar', '/alquilar/' if is_rent else '/comprar/'), (p['titulo'], path))],
         image=foto(p, 1))

SERVICES = ['Comercialización de inmuebles', 'Búsqueda y selección de inquilinos', 'Gestión de visitas', 'Formalización de contratos',
            'Atención directa a los inquilinos', 'Gestión de incidencias', 'Equipo interno de mantenimiento y reparaciones', 'Coordinación de limpiezas',
            'Gestión de check-in y check-out', 'Supervisión de viviendas', 'Coordinación de suministros', 'Preparación y puesta a punto de inmuebles',
            'Seguimiento administrativo y operativo']

def gestion():
    path = '/propietarios/gestion-integral/'
    lis = ''.join(f'<li{" class=\"hl\"" if "mantenimiento" in s or "Atención" in s else ""}>{s}</li>' for s in SERVICES)
    body = f'''<section class="page-hero"><div class="txt">{crumbs(('Propietarios', None), ('Gestión integral', None))}
  <div class="eyebrow">Gestión integral de alquileres</div>
  <h1 class="display">Mucho más que alquilar tu propiedad. <em>Nos encargamos de todo.</em></h1>
  <p class="lead" style="margin-top:1.4rem">Encontramos al inquilino adecuado y gestionamos todo lo que viene después. Desde la atención diaria hasta el mantenimiento y la resolución de incidencias, nuestro equipo cuida de tu propiedad durante toda la estancia.</p>
  <div class="actions" style="margin-top:2rem"><a class="btn btn-primary" href="#solicitud">Quiero que gestionéis mi piso</a><a class="link" href="/propietarios/valorar/">Valorar mi vivienda</a></div></div>
  <div class="img" style="background-image:url(/assets/img/gestion.jpg)" role="img" aria-label="Salón luminoso con balcón en un piso del Eixample de Barcelona"></div></section>

<section class="section diff-light bg-light"><div class="wrap">
  <div class="eyebrow">Cómo cambia tu día a día</div>
  <h2 class="diff-quote reveal">Tu inquilino nos llama a nosotros. <em>Tú disfrutas de tu propiedad.</em></h2>
  <div class="split" style="margin-top:2.4rem">
    <p class="lead">En un alquiler convencional, cuando surge una avería en el lavavajillas, un problema con la caldera o una consulta sobre suministros, el inquilino llama al propietario. Y el propietario tiene que atender la llamada, buscar un técnico y coordinar la reparación.</p>
    <p class="lead">Con Volta, el inquilino tiene a nuestro equipo como punto de contacto. Recibimos la consulta, gestionamos la incidencia, coordinamos la solución y comprobamos que todo funciona. Tú sigues informado y decides en lo que requiere tu autorización.</p>
  </div>
  {pillars()}
</div></section>

<section class="section"><div class="wrap">
  <div class="eyebrow">La diferencia</div><h2 class="display">Lo que pasa <em>después de la firma.</em></h2>
  {compare()}
</div></section>

<section class="section bg-orange"><div class="wrap split">
  <div><div class="eyebrow">Qué incluye</div><h2 class="display">Un servicio <em>completo.</em></h2>
    <p class="lead" style="margin-top:1.4rem">Adaptamos la gestión a cada vivienda y a cada propietario: alquiler temporal y corporativo, larga estancia, coliving o edificios completos.</p>
    <p style="margin-top:1.4rem"><a class="link" href="/propietarios/alquiler-temporada/">Alquiler de temporada</a> &nbsp; <a class="link" href="/propietarios/alquiler-corporativo/">Alquiler corporativo</a></p>{simg('gestion-servicio')}</div>
  <ul class="svc-list">{lis}</ul>
</div></section>

{steps_block(dark=False, title='Así trabajamos <em>contigo.</em>')}

<section class="section bg-light"><div class="wrap split">
  <div><div class="eyebrow">Una relación a largo plazo</div><h2 class="display">Tu socio inmobiliario <em>de confianza.</em></h2>
    <p class="lead" style="margin-top:1.4rem">Aunque el inquilino hable con nosotros, la relación con el propietario es la que más cuidamos. Queremos ser el equipo al que llamas para todo lo relacionado con tu vivienda, hoy y dentro de muchos años.</p>{simg('gestion-socio')}</div>
  <div id="solicitud">{contact_form('gestion-integral', 'Solicitar propuesta de gestión', interests=['Alquiler temporal', 'Alquiler corporativo', 'Larga estancia', 'Aún no lo sé'], message_ph='Barrio, metros, situación actual de la vivienda…')}</div>
</div></section>
{faq_block(FAQ_GESTION, img='gestion-faq')}
{testimonials_block()}'''
    page(path, 'Gestión integral de alquileres en Barcelona | Volta BCN',
         'Property management en Barcelona: el inquilino contacta con Volta y nuestro equipo propio de mantenimiento resuelve las incidencias. Tú delegas la gestión diaria.',
         body, jsonld=[ORG, breadcrumb_ld(('Gestión integral de alquileres', path)), faq_ld(FAQ_GESTION)])

def vender():
    path = '/propietarios/vender/'
    sold = [p for p in PROPS if p['operacion'] == 'venta']
    steps = [('Valoración', 'Analizamos tu vivienda y el mercado de la zona para definir un precio de salida realista.'),
             ('Preparación', 'Te aconsejamos sobre la puesta a punto y coordinamos fotografías de calidad.'),
             ('Comercialización y visitas', 'Publicamos el inmueble, filtramos a los interesados y acompañamos cada visita.'),
             ('Hasta la firma', 'Te acompañamos en la negociación, la reserva, las arras y la firma.')]
    body = f'''<section class="page-hero"><div class="txt">{crumbs(('Propietarios', None), ('Vende tu propiedad', None))}
  <div class="eyebrow">Vende tu propiedad</div>
  <h1 class="display">Vender con criterio, <em>de principio a fin.</em></h1>
  <p class="lead" style="margin-top:1.4rem">Te ayudamos a vender tu vivienda en Barcelona con una estrategia clara, una buena presentación del inmueble y un acompañamiento cercano hasta la firma.</p>
  <div class="actions" style="margin-top:2rem"><a class="btn btn-primary" href="#solicitud">Quiero vender</a><a class="link" href="/propietarios/valorar/">Valorar mi vivienda</a></div></div>
  <div class="img" style="background-image:url(/assets/img/vender.jpg)" role="img" aria-label="Salón con balcón abierto y suelo hidráulico en Barcelona"></div></section>
<section class="section"><div class="wrap"><div class="eyebrow">El proceso</div><h2 class="display">Cómo vendemos <em>tu vivienda.</em></h2>
  <div class="steps">{''.join(f'<div class="step reveal"><h3>{t}</h3><p>{d}</p></div>' for t, d in steps)}</div></div></section>
<section class="section bg-light"><div class="wrap"><div class="eyebrow">Operaciones</div><h2 class="display">Viviendas que hemos <em>comercializado.</em></h2>
  <div class="grid" style="margin-top:3rem">{''.join(card(p) for p in sold)}</div></div></section>
<section class="section" id="solicitud"><div class="wrap split">
  <div><div class="eyebrow">Hablemos</div><h2 class="display">Cuéntanos sobre <em>tu vivienda.</em></h2><p class="lead" style="margin-top:1.4rem">Te llamamos, vemos la vivienda contigo y te damos una valoración realista antes de empezar.</p>{simg('vender-cuentanos')}</div>
  <div>{contact_form('vender', 'Solicitar valoración para vender', message_ph='Barrio, metros, estado de la vivienda, plazos…')}</div></div></section>'''
    page(path, 'Vender tu piso en Barcelona | Volta BCN', 'Vende tu vivienda en Barcelona con Volta: valoración, preparación, comercialización, visitas y acompañamiento hasta la firma.',
         body, jsonld=[ORG, breadcrumb_ld(('Vende tu propiedad', path))])

def valorar():
    path = '/propietarios/valorar/'
    body = f'''<section class="page-banner" role="img" aria-label="Vista de Barcelona desde el Park Güell" style="background-image:url(/assets/img/valorar.jpg)"><div class="wrap">{crumbs(('Propietarios', None), ('Valora tu inmueble', None))}</div></section>
<section class="section bg-orange"><div class="wrap">{tasador('h1', img='valorar-tasador')}</div></section>
<section class="section bg-light"><div class="wrap split">
  <div><div class="eyebrow">Vender o alquilar</div><h2 class="display">Una decisión <em>con datos.</em></h2>{simg('valorar-decision')}</div>
  <div class="prose"><p>El valor de una vivienda en Barcelona cambia mucho de un barrio a otro, y la decisión entre vender o alquilar depende de más factores que el precio: el rendimiento neto del alquiler una vez descontados gastos e impuestos, el horizonte temporal del propietario y la situación concreta del inmueble.</p>
  <p>Por eso la estimación es solo el punto de partida. Después revisamos tu caso contigo y te explicamos, sin compromiso, qué opción tiene más sentido: vender, alquilar o delegar la gestión en Volta.</p></div></div></section>'''
    page(path, 'Cuánto vale tu piso en Barcelona? Valoración orientativa | Volta BCN',
         'Calcula una estimación orientativa del valor de venta y de la renta de tu piso en Barcelona por barrio, y habla con Volta sobre vender, alquilar o delegar la gestión.',
         body, jsonld=[ORG, breadcrumb_ld(('Valora tu inmueble', path))])

def nosotros():
    path = '/nosotros/'
    body = f'''<section class="page-hero"><div class="txt">{crumbs(('Nosotros', None))}
  <div class="eyebrow">Nosotros</div><h1 class="display">Cuidamos viviendas <em>en Barcelona.</em></h1>
  <p class="lead" style="margin-top:1.4rem">Volta es una empresa especializada en gestión integral de propiedades, alquiler temporal, alquiler corporativo y comercialización inmobiliaria en Barcelona.</p></div>
  <div class="img" style="background-image:url(/assets/img/nosotros.jpg)" role="img" aria-label="Recinto modernista de Sant Pau y vistas de Barcelona hasta el Tibidabo"></div></section>
<section class="section"><div class="wrap split">
  <div><div class="eyebrow">Nuestro modelo</div><h2 class="display">Dos actividades, <em>un mismo equipo.</em></h2>{simg('nosotros-equipo')}</div>
  <div class="prose">
    <h2 style="margin-top:0">Comercialización inmobiliaria</h2><p>Ayudamos a propietarios a comercializar sus inmuebles y a clientes a encontrar viviendas en alquiler o en compra.</p>
    <h2>Property management</h2><p>Nos encargamos de la gestión continua de las viviendas durante toda la estancia del inquilino, con un servicio personalizado tanto para el propietario como para el arrendatario. Es lo que nos diferencia: en lugar de terminar nuestro trabajo con la firma del contrato, seguimos a cargo de la vivienda.</p>
    <p>Para hacerlo bien contamos con un equipo interno de mantenimiento, que nos permite atender las necesidades de cada vivienda de forma más coordinada, ágil y personal.</p></div></div></section>
<section class="section bg-dark"><div class="wrap split">
  <div><div class="eyebrow">Nuestra filosofía</div><h2 class="display">Que el propietario <em>no tenga que preocuparse.</em></h2></div>
  <div class="prose" style="color:rgba(255,255,255,.78)"><p style="color:inherit">Creemos que tener una vivienda en alquiler no debería ser un segundo trabajo. Nuestro objetivo es que el propietario no tenga que encargarse de la gestión operativa diaria, pero que siga informado y decida en lo importante.</p>
  <p style="color:inherit">Preferimos explicar las cosas con claridad, hablar de números reales y no prometer lo que no podemos cumplir.</p></div></div></section>
<section class="section"><div class="wrap split">
  <div><div class="eyebrow">Nuestro compromiso</div><h2 class="display">Una relación <em>a largo plazo.</em></h2></div>
  <div class="prose"><p>Queremos ser el socio inmobiliario de confianza de cada propietario. Nuestra propuesta no consiste solo en encontrar un inquilino, sino en cuidar, gestionar y supervisar su propiedad de manera continuada.</p>
  <p><a class="link" href="/propietarios/gestion-integral/">Cómo funciona la gestión integral</a></p></div></div></section>
{corp_block()}
{testimonials_block()}
{cta_band()}'''
    page(path, 'Sobre Volta | Gestión integral y comercialización inmobiliaria en Barcelona',
         'Volta combina comercialización inmobiliaria y property management en Barcelona, con equipo propio de mantenimiento y atención al inquilino durante toda la estancia.',
         body, jsonld=[ORG, breadcrumb_ld(('Nosotros', path))])

def contacto():
    path = '/contacto/'
    body = f'''<section class="page-hero"><div class="txt">{crumbs(('Contacto', None))}
  <div class="eyebrow">Contacto</div><h1 class="display">Hablemos de <em>tu vivienda.</em></h1>
  <p class="lead" style="margin-top:1.4rem">Escríbenos, llámanos o mándanos un WhatsApp. Te responde una persona del equipo.</p></div>
  <div class="img" style="background-image:url(/assets/img/contacto.jpg)" role="img" aria-label="Asesora de Volta atendiendo a un propietario"></div></section>
<section class="section"><div class="wrap contact-grid">
  <div class="contact-list">
    <a href="{TEL_LINK}"><small>Teléfono</small><b>{TEL}</b></a>
    <a href="{WA_LINK}" target="_blank" rel="noopener"><small>WhatsApp</small><b>Escríbenos por WhatsApp</b></a>
    <a href="mailto:{EMAIL}"><small>Email</small><b>{EMAIL}</b></a>
    <div><small>Zona de trabajo</small><b>Barcelona</b></div>
  </div>
  <div>{contact_form('contacto', 'Enviar mensaje', interests=['Delegar la gestión', 'Vender', 'Alquilar una vivienda', 'Comprar', 'Otro'])}</div>
</div></section>'''
    page(path, 'Contacto | Volta BCN', 'Contacta con Volta: gestión integral de alquileres, alquiler temporal y corporativo y compraventa de viviendas en Barcelona.',
         body, jsonld=[ORG, breadcrumb_ld(('Contacto', path))])

def opiniones():
    path = '/opiniones/'
    ops = ''.join(f'<article class="op"><p>“{E(t["texto"])}”</p><div class="who"><b>{E(t["nombre"])}</b> · {E(t["rol"])} · {E(t["barrio"])} &nbsp; {stars(t["valoracion"])}</div></article>' for t in TESTI)
    body = f'''<section class="page-head"><div class="wrap">{crumbs(('Opiniones', None))}
  <div class="eyebrow">Opiniones</div><h1 class="display">Lo que dicen <em>nuestros propietarios.</em></h1>
  <p class="lead">Valoración media de <b>{AVG_S}</b> sobre 5, a partir de {len(TESTI)} opiniones.</p></div></section>
<section class="section tight"><div class="wrap"><div class="op-list">{ops}</div></div></section>
{cta_band()}'''
    page(path, 'Opiniones de propietarios | Volta BCN', f'{len(TESTI)} propietarios cuentan su experiencia con la gestión de Volta en Barcelona.', body,
         jsonld=[breadcrumb_ld(('Opiniones', path))])

LEGAL_EMPRESA = {'razon': 'BCN VOLTA MANAGEMENT S.L.U.', 'cif': 'B65694986', 'domicilio': 'Ronda General Mitre 95, 08022 Barcelona'}

def legal_body(slug):
    R, C, D = LEGAL_EMPRESA['razon'], LEGAL_EMPRESA['cif'], LEGAL_EMPRESA['domicilio']
    mail = f'<a href="mailto:{EMAIL}">{EMAIL}</a>'
    if slug == 'aviso-legal':
        return f"""<h2>Titular de la web</h2>
<p>En cumplimiento de la Ley 34/2002, de servicios de la sociedad de la información y de comercio electrónico (LSSI), te informamos de que este sitio web, voltabcn.com, es titularidad de:</p>
<ul><li>Razón social: {R}</li><li>CIF: {C}</li><li>Domicilio: {D}</li><li>Correo electrónico: {mail}</li><li>Teléfono: {TEL}</li><li>Actividad: gestión de inmuebles, intermediación en alquiler y compraventa de viviendas.</li><li>Asociaciones profesionales: API (Agents de la Propietat Immobiliària) y AICAT (Agents Immobiliaris de Catalunya).</li></ul>
<h2>Condiciones de uso</h2>
<p>El acceso a esta web es gratuito e implica la aceptación de estas condiciones. Te comprometes a usarla de forma lícita y a no dañar su funcionamiento ni el de los sistemas de Volta.</p>
<p>La información sobre inmuebles es orientativa y no constituye una oferta vinculante. Las superficies, características y disponibilidad pueden cambiar; confirma siempre los datos con nuestro equipo. Las valoraciones del tasador online son estimaciones aproximadas y no sustituyen a una tasación oficial.</p>
<h2>Propiedad intelectual</h2>
<p>Los textos, fotografías, diseño y logotipos de esta web pertenecen a Volta o se usan con autorización. No se pueden reproducir ni distribuir sin permiso escrito.</p>
<h2>Responsabilidad</h2>
<p>Volta no se hace responsable de las interrupciones técnicas ajenas a su control ni del contenido de las webs externas a las que se enlace desde este sitio.</p>
<h2>Legislación aplicable</h2>
<p>Estas condiciones se rigen por la legislación española. Para cualquier controversia, las partes se someten a los juzgados y tribunales de Barcelona, salvo que la normativa de consumidores establezca otro fuero.</p>"""
    if slug == 'privacidad':
        return f"""<h2>Responsable del tratamiento</h2>
<p>{R}, con CIF {C} y domicilio en {D}. Contacto: {mail}.</p>
<h2>Qué datos tratamos y para qué</h2>
<ul><li>Datos que nos envías en los formularios de contacto, visita, valoración y propietarios: nombre, teléfono, correo electrónico, datos del inmueble y el mensaje.</li><li>Los usamos para responder a tu solicitud, enviarte la información que nos pides, preparar una propuesta y, si llegamos a un acuerdo, gestionar la relación contractual.</li><li>Si aceptas las cookies publicitarias, Google Ads mide de forma agregada qué anuncios generan contactos. Consulta la política de cookies.</li></ul>
<h2>Base legal</h2>
<p>Tratamos tus datos con tu consentimiento, que das al enviar el formulario, y, cuando hay una relación contractual o precontractual, para ejecutar ese contrato. Puedes retirar tu consentimiento en cualquier momento.</p>
<h2>Cuánto tiempo los conservamos</h2>
<p>Mientras sean necesarios para atender tu solicitud y, si no llegamos a un acuerdo, durante un máximo de dos años. Si eres cliente, durante la relación contractual y los plazos legales posteriores.</p>
<h2>Con quién los compartimos</h2>
<p>No vendemos tus datos. Los tratan, solo por cuenta de Volta, los proveedores técnicos que necesitamos: el alojamiento de la web (GitHub), el envío de formularios (EmailJS), el correo electrónico (Google Workspace) y, si das tu consentimiento, la publicidad (Google Ads). Algunos están fuera del Espacio Económico Europeo y se acogen al Marco de Privacidad de Datos UE-EE. UU. o a cláusulas contractuales tipo.</p>
<h2>Tus derechos</h2>
<p>Puedes ejercer tus derechos de acceso, rectificación, supresión, oposición, limitación y portabilidad escribiendo a {mail}. Si consideras que no hemos atendido bien tu solicitud, puedes reclamar ante la Agencia Española de Protección de Datos (aepd.es).</p>"""
    return f"""<h2>Qué son las cookies</h2>
<p>Las cookies y tecnologías similares son pequeños archivos que la web guarda en tu navegador para recordar información de tu visita.</p>
<h2>Qué cookies usamos</h2>
<table class="tbl"><thead><tr><th>Nombre</th><th>Titular</th><th>Finalidad</th><th>Duración</th></tr></thead><tbody>
<tr><td>volta_cookies_v1</td><td>Volta</td><td>Técnica: recordar si has aceptado o rechazado las cookies</td><td>Hasta que la borres</td></tr>
<tr><td>_gcl_au y otras de Google</td><td>Google</td><td>Publicitaria: medir qué anuncios de Google Ads generan contactos. Solo se activan si las aceptas.</td><td>Hasta 90 días</td></tr>
</tbody></table>
<p>No usamos cookies para mostrarte publicidad personalizada en otras webs ni cedemos datos a terceros con ese fin.</p>
<h2>Cómo aceptarlas, rechazarlas o cambiar de opinión</h2>
<p>Al entrar en la web puedes aceptar o rechazar las cookies publicitarias. Rechazarlas no afecta al funcionamiento de la web. Puedes cambiar tu elección en cualquier momento con el enlace «Configurar cookies» del pie de página, o borrarlas desde la configuración de tu navegador.</p>
<h2>Más información</h2>
<p>Para cualquier duda, escríbenos a {mail}. Puedes consultar cómo usa Google los datos en policies.google.com/technologies/partner-sites.</p>"""

def legal(slug, title):
    path = f'/{slug}/'
    body = f'''<section class="page-head"><div class="wrap">{crumbs((title, None))}<h1 class="display">{title}</h1></div></section>
<section class="section tight"><div class="wrap prose legal">
{legal_body(slug)}
<p class="small">Última actualización: diciembre de 2026.</p>
</div></section>'''
    page(path, f'{title} | Volta BCN', f'{title} de Volta BCN.', body, index=False)

def not_found():
    body = '''<section class="section"><div class="wrap"><div class="eyebrow">Error 404</div><h1 class="display">Esta página <em>no existe.</em></h1>
<p class="lead" style="margin-top:1.4rem">Puede que el inmueble ya no esté publicado o que la dirección haya cambiado.</p>
<div class="actions" style="margin-top:2rem"><a class="btn btn-primary" href="/">Volver al inicio</a><a class="link" href="/alquilar/">Ver alquileres</a><a class="link" href="/comprar/">Ver ventas</a></div></div></section>'''
    page('/404.html', 'Página no encontrada | Volta BCN', 'La página que buscas no existe.', body, index=False)


FAQ_GESTION = [
    ('Qué incluye la gestión integral de un alquiler en Barcelona?',
     'Incluye la comercialización de la vivienda, la selección del inquilino, el contrato, la entrada y, sobre todo, la gestión durante toda la estancia: atención al inquilino, incidencias, mantenimiento con equipo propio, limpiezas, check-in y check-out y supervisión de la vivienda.'),
    ('Quién atiende al inquilino cuando hay una avería?',
     'Volta. El inquilino nos contacta directamente y nuestro equipo coordina la solución. El propietario solo interviene cuando una decisión requiere su autorización.'),
    ('Cuánto cuesta la gestión integral?',
     'Depende de la vivienda y de la modalidad de alquiler. Te preparamos una propuesta personalizada después de conocer el inmueble, sin compromiso.'),
    ('Trabajáis en toda Barcelona?',
     'Sí. Gestionamos viviendas en los distintos barrios de Barcelona, como el Eixample, Gràcia, Sant Gervasi, Les Corts, Poblenou o Ciutat Vella.'),
    ('Puedo seguir decidiendo sobre mi vivienda?',
     'Sí. Delegas la gestión diaria, pero sigues informado y decides en todo lo importante: precio, perfil de inquilino, reparaciones relevantes y renovaciones.'),
]

FAQ_TEMPORADA = [
    ('Qué ha cambiado en el alquiler de temporada en Cataluña?',
     'Desde el 1 de enero de 2026 está en vigor la Ley 11/2025. Los alquileres de temporada por trabajo, estudios, atención médica o situaciones provisionales deben justificar su causa, y en las zonas tensionadas quedan sujetos a los mismos límites de renta que la vivienda habitual.'),
    ('Sigue siendo posible alquilar por temporada en Barcelona?',
     'Sí, pero hay que elegir bien la modalidad y documentarla correctamente. La ley excluye los arrendamientos de finalidad exclusivamente recreativa, vacacional o de ocio, que deben indicar esa finalidad y la residencia permanente del inquilino.'),
    ('Volta gestiona pisos turísticos?',
     'No. Trabajamos con alquileres de temporada de más de 31 días y con alquileres corporativos firmados directamente con empresas. No gestionamos viviendas de uso turístico.'),
    ('Qué documentación necesita un contrato de temporada?',
     'El contrato debe recoger la finalidad del alquiler y la residencia permanente del inquilino, y conviene conservar la documentación que lo acredite. Revisamos cada caso contigo y, cuando hace falta, con asesoramiento jurídico especializado.'),
    ('Qué pasa si mi piso ya está alquilado por temporada?',
     'La nueva regulación también afecta a las viviendas que ya estaban en alquiler de temporada. Te ayudamos a revisar tu situación y a decidir si te conviene mantener la temporada, pasar a corporativo, a larga estancia o vender.'),
]

FAQ_CORP = [
    ('Qué es un alquiler corporativo?',
     'Es un contrato que se firma directamente con una empresa, que usa la vivienda para alojar a sus profesionales durante el tiempo que necesite.'),
    ('Qué ventajas tiene para el propietario?',
     'La contraparte es una empresa, la ocupación suele ser estable y los profesionales que se alojan buscan viviendas cuidadas y bien equipadas. Volta se ocupa de la relación con la empresa y de la gestión durante toda la estancia.'),
    ('Qué tipo de vivienda funciona mejor?',
     'Pisos amueblados y equipados, listos para entrar a vivir, bien comunicados y en barrios con demanda profesional como el Eixample, Gràcia, Poblenou o el 22@.'),
    ('Mi empresa necesita alojar a empleados en Barcelona. Podéis ayudarnos?',
     'Sí. Dinos fechas, número de personas, zona y presupuesto orientativo, y te proponemos viviendas preparadas para entrar a vivir, con atención durante toda la estancia.'),
]

def landing(path, crumb, h1, lead, img, img_alt, sections, faq, form_kind, form_interests, title, desc, cta='Quiero una propuesta'):
    body = f'''<section class="page-hero"><div class="txt">{crumbs(('Propietarios', None), (crumb, None))}
  <h1 class="display">{h1}</h1>
  <p class="lead" style="margin-top:1.4rem">{lead}</p>
  <div class="actions" style="margin-top:2rem"><a class="btn btn-primary" href="#solicitud">{cta}</a><a class="link" href="/propietarios/valorar/">Valorar mi vivienda</a></div></div>
  <div class="img" style="background-image:url({img})" role="img" aria-label="{E(img_alt)}"></div></section>
{sections}
{faq_block(faq, img=('temporada' if form_kind == 'alquiler-temporada' else 'corporativo') + '-faq')}
<section class="section bg-light" id="solicitud"><div class="wrap split">
  <div><h2 class="display">Hablemos de <em>tu vivienda.</em></h2>
    <p class="lead" style="margin-top:1.4rem">Cuéntanos dónde está, cómo es y qué situación tiene ahora. Te llamamos y te explicamos qué opción tiene más sentido, sin compromiso.</p>
    <p style="margin-top:1.4rem"><a class="link" href="/propietarios/gestion-integral/">Cómo funciona la gestión integral</a></p>{simg(('temporada' if form_kind == 'alquiler-temporada' else 'corporativo') + '-hablemos')}</div>
  <div>{contact_form(form_kind, 'Solicitar propuesta', interests=form_interests, message_ph='Barrio, metros, situación actual de la vivienda…')}</div>
</div></section>
{testimonials_block()}'''
    page(path, title, desc, body, jsonld=[ORG, breadcrumb_ld((crumb, path)), faq_ld(faq)])

def temporada():
    sections = f'''<section class="section"><div class="wrap split">
  <div><h2 class="display">Qué cambia con la <em>Ley 11/2025.</em></h2>{simg('temporada-ley')}</div>
  <div class="prose">
    <p>Desde el 1 de enero de 2026, Cataluña regula el alquiler de temporada. Los contratos por motivos de trabajo, estudios, atención médica o situaciones provisionales tienen que justificar su causa y, en las zonas de mercado tensionado, como Barcelona, quedan sujetos a los mismos límites de renta que la vivienda habitual.</p>
    <p>La ley deja fuera los arrendamientos de finalidad exclusivamente recreativa, vacacional o de ocio, que deben indicar esa finalidad y la residencia permanente del inquilino. Y no se aplica a las viviendas de uso turístico, que tienen su propia normativa.</p>
    <p>Para el propietario, esto significa que ya no basta con firmar un contrato de once meses: hay que elegir bien la modalidad, redactar el contrato con cuidado y conservar la documentación. Es justo lo que hacemos en Volta.</p>
  </div></div></section>
<section class="section bg-orange"><div class="wrap split">
  <div><h2 class="display">Dos modelos, <em>bien planteados.</em></h2>{simg('temporada-dos-modelos')}</div>
  <div class="prose">
    <h3>Alquiler de temporada de más de 31 días</h3>
    <p>Estancias de media duración para personas que viven en otra ciudad o en otro país y pasan unos meses en Barcelona. Preparamos el contrato con la finalidad y la residencia permanente del inquilino bien recogidas.</p>
    <h3>Alquiler corporativo</h3>
    <p>Contratos firmados directamente con empresas que alojan a sus profesionales en Barcelona. <a href="/propietarios/alquiler-corporativo/" style="text-decoration:underline">Ver cómo funciona el alquiler corporativo</a>.</p>
    <p>No gestionamos pisos turísticos. Si tu vivienda encaja mejor en una larga estancia o en una venta, también te lo diremos.</p>
  </div></div></section>
<section class="section"><div class="wrap split">
  <div><h2 class="display">Qué hacemos <em>por ti.</em></h2>{simg('temporada-que-hacemos')}</div>
  <ul class="svc-list" style="color:inherit">
    <li>Análisis de tu vivienda y de la modalidad que mejor encaja</li>
    <li class="hl">Contratos de temporada redactados con la finalidad y la documentación necesarias</li>
    <li>Preparación, fotografías y comercialización</li>
    <li>Selección de inquilinos con perfil solvente</li>
    <li class="hl">Atención al inquilino durante toda la estancia</li>
    <li>Mantenimiento con equipo propio, limpiezas, check-in y check-out</li>
    <li>Rotación entre estancias para reducir los periodos vacíos</li>
  </ul></div></section>'''
    landing('/propietarios/alquiler-temporada/', 'Alquiler de temporada',
            'Alquiler de temporada en Barcelona, <em>bien gestionado.</em>',
            'Gestionamos pisos en alquiler de temporada de más de 31 días en Barcelona, con contratos adaptados a la Ley 11/2025 y un equipo que atiende al inquilino durante toda la estancia.',
            '/inmuebles/eixample/01.jpg', 'Salón de un ático en alquiler de temporada gestionado por Volta en el Eixample',
            sections, FAQ_TEMPORADA, 'alquiler-temporada', ['Alquiler de temporada', 'Alquiler corporativo', 'Aún no lo sé'],
            'Alquiler de temporada en Barcelona para propietarios | Volta BCN',
            'Gestión de pisos en alquiler de temporada en Barcelona adaptada a la Ley 11/2025: contrato, inquilinos, mantenimiento y atención durante toda la estancia.')

def corporativo():
    sections = f'''<section class="section"><div class="wrap split">
  <div><h2 class="display">Una empresa al otro lado <em>del contrato.</em></h2>{simg('corporativo-empresa')}</div>
  <div class="prose">
    <p>En el alquiler corporativo, el contrato se firma directamente con una empresa, que utiliza la vivienda para alojar a sus profesionales en Barcelona durante el tiempo que lo necesite: un proyecto, una incorporación o un traslado.</p>
    <p>Para el propietario, la contraparte es una compañía y no un particular, y los profesionales que se alojan buscan viviendas cuidadas, bien equipadas y listas para entrar a vivir. Para la empresa, Volta es un único interlocutor que resuelve cualquier necesidad de la vivienda durante toda la estancia.</p>
    <p>Hemos alojado a profesionales de multinacionales tecnológicas, consultoras, empresas de automoción, moda y gran consumo, y entidades deportivas de Barcelona.</p>
  </div></div></section>
<section class="section bg-orange"><div class="wrap split">
  <div><h2 class="display">Para propietarios <em>y para empresas.</em></h2>{simg('corporativo-propietarios-empresas')}</div>
  <div class="prose">
    <h3>Si tienes una vivienda</h3>
    <p>Valoramos si tu piso encaja en el alquiler corporativo, lo preparamos, buscamos la empresa, formalizamos el contrato y gestionamos toda la estancia con nuestro equipo de mantenimiento.</p>
    <h3>Si eres una empresa</h3>
    <p>Dinos fechas, número de personas, zona y presupuesto orientativo. Te proponemos viviendas amuebladas en Barcelona y nos ocupamos de la entrada, la salida y cualquier incidencia. <a href="/alquilar/" style="text-decoration:underline">Ver viviendas en alquiler</a>.</p>
  </div></div></section>'''
    landing('/propietarios/alquiler-corporativo/', 'Alquiler corporativo',
            'Alquiler corporativo en Barcelona: <em>tu piso, para empresas.</em>',
            'Alquilamos y gestionamos viviendas en Barcelona con contratos firmados directamente con empresas que alojan a sus profesionales, con atención y mantenimiento durante toda la estancia.',
            '/assets/img/gestion.jpg', 'Salón luminoso con balcón en un piso del Eixample de Barcelona',
            sections, FAQ_CORP, 'alquiler-corporativo', ['Tengo una vivienda', 'Soy una empresa', 'Otro'],
            'Alquiler corporativo en Barcelona | Pisos para empresas | Volta BCN',
            'Alquiler corporativo en Barcelona: contratos directos con empresas para alojar a sus profesionales, con gestión y mantenimiento durante toda la estancia.',
            cta='Solicitar información')

def english():
    path = '/en/'
    body = f'''<section class="page-hero"><div class="txt"><nav class="crumbs" aria-label="Breadcrumb"><a href="/">Volta (ES)</a><span>/</span><span aria-current="page" style="margin:0">English</span></nav>
  <h1 class="display">Furnished apartments and property management <em>in Barcelona.</em></h1>
  <p class="lead" style="margin-top:1.4rem">Volta rents and manages homes in Barcelona: medium-term furnished apartments, corporate housing for companies, and full property management for owners who live elsewhere.</p>
  <div class="actions" style="margin-top:2rem"><a class="btn btn-primary" href="#contact">Get in touch</a><a class="link" href="/alquilar/">See our rentals</a></div></div>
  <div class="img" style="background-image:url(/inmuebles/eixample/01.jpg)" role="img" aria-label="Living room of a penthouse in the Eixample managed by Volta"></div></section>
<section class="section"><div class="wrap split">
  <div><h2 class="display">Looking for <em>a home?</em></h2></div>
  <div class="prose">
    <h3>Medium-term rentals (over 31 days)</h3>
    <p>Furnished, fully equipped apartments for people spending a few months in Barcelona. Throughout your stay you deal with Volta, not the owner: we answer your calls and our own maintenance team fixes whatever comes up.</p>
    <h3>Corporate housing</h3>
    <p>We sign directly with companies that need to house their staff in Barcelona for a project, an onboarding or a relocation. Tell us your dates, number of people, preferred area and budget, and we will send you options.</p>
    <p>We do not offer tourist or holiday lets.</p>
  </div></div></section>
<section class="section bg-orange"><div class="wrap split">
  <div><h2 class="display">Own a property <em>in Barcelona?</em></h2></div>
  <div class="prose">
    <p>Many of our owners live outside Barcelona or abroad. We market the property, choose the tenant with you, sign the contract and then stay in charge during the whole stay: tenant support, repairs with our in-house maintenance team, cleaning, check-in and check-out.</p>
    <p>Since January 2026, Catalan law (Ley 11/2025) regulates seasonal rentals and applies rent caps in high-demand areas such as Barcelona. We help you choose the rental model that fits your property and set up the contract correctly.</p>
    <p>We also help owners sell. We are members of API and AICAT, the professional real estate agent associations of Catalonia.</p>
  </div></div></section>
<section class="section" id="contact"><div class="wrap split">
  <div><h2 class="display">Let's <em>talk.</em></h2>
    <p class="lead" style="margin-top:1.4rem">We speak English. Call us, send a WhatsApp or write to us and a member of the team will reply.</p>
    <p style="margin-top:1.4rem"><a class="link" href="{TEL_LINK}">{TEL}</a> &nbsp; <a class="link" href="{WA_LINK}" target="_blank" rel="noopener">WhatsApp</a> &nbsp; <a class="link" href="mailto:{EMAIL}">{EMAIL}</a></p></div>
  <div>{contact_form('english', 'Send', interests=['Rent a home', 'Corporate housing', 'Property management', 'Sell'], message_ph='Dates, number of people, area, budget, or details about your property…', en=True)}</div>
</div></section>'''
    page(path, 'Furnished Apartments & Property Management in Barcelona | Volta BCN',
         'Medium-term furnished apartments, corporate housing and full property management in Barcelona. In-house maintenance team and tenant support during the whole stay.',
         body, jsonld=[ORG], lang='en')

def sitemap():
    today = datetime.date.today().isoformat()
    urls = ''.join(f'<url><loc>{SITE}{p}</loc><lastmod>{today}</lastmod></url>' for p in PAGES)
    (ROOT / 'sitemap.xml').write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n', encoding='utf-8')
    (ROOT / 'robots.txt').write_text(f'User-agent: *\nAllow: /\nDisallow: /data/\n\nSitemap: {SITE}/sitemap.xml\n', encoding='utf-8')

if __name__ == '__main__':
    home(); catalog('alquiler'); catalog('venta')
    for p in PROPS: ficha(p)
    gestion(); temporada(); corporativo(); vender(); valorar(); nosotros(); contacto(); opiniones()
    legal('aviso-legal', 'Aviso legal'); legal('privacidad', 'Política de privacidad'); legal('cookies', 'Política de cookies')
    not_found()
    PAGES += idiomes.build_all(RAW, ROOT, SITE)
    sitemap()
    print(f'{len(PAGES)} páginas indexables generadas.')
