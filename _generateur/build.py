# -*- coding: utf-8 -*-
"""Génère le site statique L'Artisan Plombier Finistérien.
Usage : python3 _generateur/build.py  (depuis la racine du dépôt)"""
import os, json, html, hashlib, math
from contenu import SITE, SERVICES, CHANTIERS, ZONES, FAQ_HOME, FAQ_CATS, URGENCES, ASSURANCES, VILLES as _V
VILLES = [dict(slug=v[0], nom=v[1], cp=v[2], secteur=v[3], lat=v[4], lon=v[5], local=v[6], lieux=v[7]) for v in _V]
VIL = {v["slug"]: v for v in VILLES}
ZON = {z["slug"]: z for z in ZONES}
def vurl(v): return f"/plombier-{v['slug']}/"
def curl(svc, v): return f"/{svc}-{v['slug']}/"
def a_la(nom): return ("au " + nom[3:]) if nom.startswith("Le ") else ("à " + nom)


ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
S = SITE
TEL, TELI, URL, NOM = S["tel"], S["tel_intl"], S["url"], S["nom"]
SVC = {s["slug"]: s for s in SERVICES}
CH = {c[0]: c for c in CHANTIERS}

def esc(t): return html.escape(t, quote=True)
def strip(t):
    import re
    return re.sub(r"<[^>]+>", "", t)

# ------------------------------------------------------------------ ICÔNES
P = {
 "phone": '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/>',
 "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
 "check": '<path d="M20 6 9 17l-5-5"/>',
 "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/>',
 "clock": '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
 "euro": '<path d="M4 10h12M4 14h9"/><path d="M19 6a7.7 7.7 0 0 0-5.2-2A7.9 7.9 0 0 0 6 12c0 4.4 3.5 8 7.8 8 2 0 3.8-.8 5.2-2"/>',
 "doc": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M8 13h8M8 17h5"/>',
 "pin": '<path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0z"/><circle cx="12" cy="10" r="3"/>',
 "users": '<path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.9M16 3.1a4 4 0 0 1 0 7.8"/>',
 "drop": '<path d="M12 2.7s-6.5 7-6.5 11.8a6.5 6.5 0 0 0 13 0C18.5 9.7 12 2.7 12 2.7z"/>',
 "wrench": '<path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.8-3.8a6 6 0 0 1-7.9 7.9l-6.9 6.9a2.1 2.1 0 0 1-3-3l6.9-6.9a6 6 0 0 1 7.9-7.9l-3.8 3.8z"/>',
 "mail": '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 6-10 7L2 6"/>',
 "menu": '<path d="M3 6h18M3 12h18M3 18h18"/>',
 "x": '<path d="M18 6 6 18M6 6l12 12"/>',
 "chev": '<path d="m6 9 6 6 6-6"/>',
 "alert": '<path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/><path d="M12 9v4M12 17h.01"/>',
 "home": '<path d="m3 9 9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><path d="M9 22V12h6v10"/>',
 "broom": '<path d="m15 4 5 5M4 20l7.5-7.5M9 11l4 4-5 5H3v-5z"/>',
 "flame": '<path d="M8.5 14.5A2.5 2.5 0 0 0 11 12c0-1.4-.5-2-1-3-1.1-2.1-.2-4 2-6 .5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 1 1-14 0c0-1.2.4-2.3 1-3.3.6 1.3 1.6 2.3 2.5 2.8z"/>',
 "bath": '<path d="M9 6 6.5 3.5a1.5 1.5 0 0 0-1-.5C4.7 3 4 3.7 4 4.5V17a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-5H2M7 19v2M17 19v2"/>',
 "search": '<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>',
 "waves": '<path d="M2 6c.6.5 1.2 1 2.5 1C7 7 7 5 9.5 5c2.6 0 2.4 2 5 2 2.5 0 2.5-2 5-2 1.3 0 1.9.5 2.5 1M2 12c.6.5 1.2 1 2.5 1 2.5 0 2.5-2 5-2 2.6 0 2.4 2 5 2 2.5 0 2.5-2 5-2 1.3 0 1.9.5 2.5 1M2 18c.6.5 1.2 1 2.5 1 2.5 0 2.5-2 5-2 2.6 0 2.4 2 5 2 2.5 0 2.5-2 5-2 1.3 0 1.9.5 2.5 1"/>',
 "plus": '<path d="M12 5v14M5 12h14"/>',
}
SVC_ICON = {"recherche-de-fuite": "search", "debouchage-canalisation": "waves", "chauffe-eau": "flame",
            "installation-sanitaire": "wrench", "degat-des-eaux": "drop", "renovation-salle-de-bain": "bath"}

def ic(name, size=20, cls=""):
    c = f' class="{cls}"' if cls else ""
    return (f'<svg{c} width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{P[name]}</svg>')

def asset_v(name):
    p = os.path.join(ROOT, "assets", name)
    return hashlib.md5(open(p, "rb").read()).hexdigest()[:10] if os.path.exists(p) else "1"

# ------------------------------------------------------------------ GABARIT
def head(path, title, desc, schemas=(), img="plombier-devis-client.jpg", noindex=False):
    canon = URL + path
    sch = "".join(f'<script type="application/ld+json">\n{json.dumps(s, ensure_ascii=False, indent=1)}\n</script>\n' for s in schemas)
    robots = "noindex, follow" if noindex else "index, follow, max-image-preview:large"
    return f'''<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<!-- Consentement Google (Consent Mode v2) : tout refusé par défaut jusqu'au choix de l'internaute -->
<script>
window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}
gtag('consent','default',{{ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied',analytics_storage:'denied',functionality_storage:'granted',security_storage:'granted',wait_for_update:500}});
</script>
<!-- Google Tag Manager / Google Ads / GA4 : à ajouter avec les identifiants propres à ce site. -->
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="{robots}">
<meta name="geo.region" content="FR-29">
<meta name="geo.placename" content="Finistère">
<meta name="theme-color" content="#0b1f2e">
<link rel="canonical" href="{canon}">
<meta property="og:type" content="website">
<meta property="og:locale" content="fr_FR">
<meta property="og:site_name" content="{esc(NOM)}">
<meta property="og:url" content="{canon}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{URL}/images/{img}">
<link rel="icon" type="image/svg+xml" href="/images/logo.svg">
<link rel="icon" type="image/png" href="/images/favicon.png">
<link rel="apple-touch-icon" href="/images/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,500..900&family=Manrope:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/style.css?v={asset_v("style.css")}">
{sch}</head>
'''

NAV_SVC = "".join(f'<a href="/{s["slug"]}/">{ic(SVC_ICON[s["slug"]],18)}<span>{esc(s["nom"])}</span></a>' for s in SERVICES)
NAV_ZONES = "".join(f'<a href="{vurl(VIL[c])}">{ic("pin",18)}<span>Plombier {esc(VIL[c]["nom"])}</span></a>' for c in ["brest","quimper","morlaix","concarneau","quimperle","landerneau","douarnenez","crozon","chateaulin","carhaix-plouguer"])

def logo_html(cls="brand"):
    return f'''<a href="/" class="{cls}" aria-label="{esc(NOM)} - accueil">
      <img src="/images/logo.svg" alt="" width="44" height="44">
      <span class="brand-txt"><strong>{esc(S["nom_l1"])}</strong><em>{esc(S["nom_l2"])} · 29</em></span>
    </a>'''

def header(active=""):
    def a(href, label, key):
        cur = ' aria-current="page"' if key == active else ""
        return f'<a href="{href}"{cur}>{label}</a>'
    return f'''<body>
<a href="#main" class="skip">Aller au contenu</a>
<div class="topbar">
  <div class="wrap topbar-row">
    <span class="tb-live"><span class="pulse" aria-hidden="true"></span>Artisans disponibles 7j/7 · Tout le Finistère (29)</span>
    <span class="tb-links"><a href="/urgence-plombier/">Urgence : que faire ?</a><a href="/contact/">Devis gratuit</a></span>
  </div>
</div>
<header class="site-head">
  <div class="wrap head-row">
    {logo_html()}
    <nav class="nav" aria-label="Navigation principale">
      <div class="dd"><a href="/prestations/" class="dd-btn"{' aria-current="page"' if active=="prestations" else ""}>Prestations {ic("chev",14)}</a>
        <div class="dd-panel"><div class="dd-grid">{NAV_SVC}</div><a href="/prestations/" class="dd-all">Toutes les prestations {ic("arrow",16)}</a></div></div>
      <div class="dd"><a href="/zones-intervention/" class="dd-btn"{' aria-current="page"' if active=="zones" else ""}>Villes {ic("chev",14)}</a>
        <div class="dd-panel"><div class="dd-grid">{NAV_ZONES}</div><a href="/zones-intervention/" class="dd-all">Tout le Finistère {ic("arrow",16)}</a></div></div>
      {a("/notre-reseau/","Le réseau","reseau")}
      {a("/realisations/","Réalisations","realisations")}
      {a("/faq/","FAQ","faq")}
      {a("/contact/","Contact","contact")}
    </nav>
    <div class="head-cta">
      <a href="/urgence-plombier/" class="btn-urg">{ic("alert",16)}<span>Urgence</span></a>
      <a href="tel:{TELI}" class="btn-tel">{ic("phone",17)}<span>{TEL}</span></a>
      <button type="button" class="burger" id="burger" aria-label="Ouvrir le menu" aria-controls="drawer" aria-expanded="false">{ic("menu",24)}</button>
    </div>
  </div>
</header>
<div class="drawer" id="drawer" aria-hidden="true">
  <div class="drawer-panel" role="dialog" aria-label="Menu">
    <div class="drawer-top">{logo_html()}<button type="button" class="burger" id="drawer-close" aria-label="Fermer le menu">{ic("x",24)}</button></div>
    <nav class="drawer-nav">
      <a href="/">Accueil</a>
      <a href="/urgence-plombier/" class="is-urg">{ic("alert",18)} Urgence plombier</a>
      <details><summary>Prestations {ic("chev",18)}</summary><div>{NAV_SVC}<a href="/prestations/">Toutes les prestations</a></div></details>
      <details><summary>Villes d'intervention {ic("chev",18)}</summary><div>{NAV_ZONES}<a href="/zones-intervention/">Tout le Finistère</a></div></details>
      <a href="/notre-reseau/">Notre réseau</a>
      <a href="/realisations/">Nos réalisations</a>
      <a href="/faq/">Questions fréquentes</a>
      <a href="/contact/">Contact &amp; devis</a>
    </nav>
    <a href="tel:{TELI}" class="drawer-call">{ic("phone",22)}<span><small>Appeler un plombier</small><strong>{TEL}</strong></span></a>
  </div>
</div>
<main id="main">
'''

def footer():
    svc = "".join(f'<li><a href="/{s["slug"]}/">{esc(s["nom"])}</a></li>' for s in SERVICES)
    zon = "".join(f'<li><a href="{vurl(v)}">Plombier {esc(v["nom"])}</a></li>' for v in VILLES[::2])
    return f'''</main>
<footer class="foot">
  <div class="wrap">
    <div class="foot-cta">
      <div><span class="kicker light">Un seul numéro pour tout le 29</span><p class="foot-big">Une fuite, une panne, un projet ?</p></div>
      <a href="tel:{TELI}" class="btn btn-accent btn-lg">{ic("phone",20)} {TEL}</a>
    </div>
    <div class="foot-grid">
      <div class="foot-about">
        {logo_html("brand brand-light")}
        <p>Réseau d'artisans plombiers dans tout le Finistère, 10 ans d'expérience. Un seul numéro : l'artisan le plus proche de chez vous intervient, avec un prix annoncé avant travaux.</p>
        <ul class="foot-contact">
          <li>{ic("phone",16)}<a href="tel:{TELI}">{TEL}</a></li>
          <li>{ic("clock",16)}<span>7j/7, appel ou SMS</span></li>
          <li>{ic("pin",16)}<span>Finistère (29) : Brest, Quimper, Morlaix…</span></li>
        </ul>
      </div>
      <div><p class="foot-h">Prestations</p><ul>{svc}</ul></div>
      <div><p class="foot-h">Villes</p><ul>{zon}</ul></div>
      <div><p class="foot-h">Le réseau</p><ul>
        <li><a href="/urgence-plombier/">Urgence plombier</a></li>
        <li><a href="/notre-reseau/">Notre réseau d'artisans</a></li>
        <li><a href="/realisations/">Nos réalisations</a></li>
        <li><a href="/faq/">Questions fréquentes</a></li>
        <li><a href="/zones-intervention/">Toutes nos zones</a></li>
        <li><a href="/contact/">Contact &amp; devis gratuit</a></li></ul></div>
    </div>
    <div class="foot-legal">
      <span>© <span id="year">2026</span> {esc(NOM)} · Réseau d'artisans plombiers · SIRET [À COMPLÉTER] · Finistère (29) · Site réalisé par Next Value Digital</span>
      <span class="foot-legal-links"><a href="/mentions-legales/">Mentions légales</a><a href="/politique-de-confidentialite/">Confidentialité</a><a href="#" id="cmp-manage">Gérer les cookies</a></span>
    </div>
  </div>
</footer>

<div class="callbar" aria-label="Contact rapide">
  <a href="tel:{TELI}" class="callbar-tel">{ic("phone",20)}<span><small>Appeler un plombier</small><strong>{TEL}</strong></span></a>
  <a href="/contact/" class="callbar-devis">Devis</a>
</div>

<div class="modal" id="quote-modal" aria-hidden="true">
  <div class="modal-card" role="dialog" aria-modal="true" aria-labelledby="quote-title">
    <button type="button" class="modal-x" id="quote-close" aria-label="Fermer">{ic("x",22)}</button>
    <span class="kicker">Devis gratuit · <span id="quote-service-label">Intervention</span></span>
    <h2 id="quote-title">Demander un devis</h2>
    {form("q", modal=True)}
  </div>
</div>

<div class="cmp" id="cmp-banner" role="dialog" aria-label="Cookies" aria-live="polite">
  <div class="cmp-txt"><strong>Cookies &amp; confidentialité</strong><p>Ce site peut utiliser des cookies de mesure d'audience. Vous pouvez accepter ou refuser. <a href="/politique-de-confidentialite/">En savoir plus</a>.</p></div>
  <div class="cmp-btns"><button type="button" class="btn btn-line btn-sm" id="cmp-refuse">Tout refuser</button><button type="button" class="btn btn-dark btn-sm" id="cmp-accept">Tout accepter</button></div>
</div>
<script src="/assets/site.js?v={asset_v("site.js")}" defer></script>
</body>
</html>
'''

def form(p, modal=False, subject="Nouvelle demande"):
    opts = "".join(f"<option>{esc(s['nom'])}</option>" for s in SERVICES)
    hidden_svc = f'<input type="hidden" name="service" id="quote-service-input" value="">' if modal else ""
    besoin = "" if modal else f'''<div class="field"><label for="{p}-besoin">Type de besoin *</label>
        <select id="{p}-besoin" name="besoin" required><option value="" disabled selected>Choisissez…</option>{opts}<option>Autre / je ne sais pas</option></select></div>'''
    return f'''<form class="form" action="https://formsubmit.co/{S["email"]}" method="POST">
      <input type="hidden" name="_subject" value="{"Devis service" if modal else subject} - {esc(NOM)}">
      <input type="hidden" name="_captcha" value="false">
      <input type="hidden" name="_template" value="table">
      <input type="hidden" name="_next" value="{URL}/merci/">
      {hidden_svc}
      <p class="honeypot" aria-hidden="true"><label>Ne remplissez pas ce champ<input type="text" name="_honey" tabindex="-1" autocomplete="off"></label></p>
      <div class="row2">
        <div class="field"><label for="{p}-prenom">Prénom *</label><input type="text" id="{p}-prenom" name="prenom" required autocomplete="given-name"></div>
        <div class="field"><label for="{p}-nom">Nom *</label><input type="text" id="{p}-nom" name="nom" required autocomplete="family-name"></div>
      </div>
      <div class="row2">
        <div class="field"><label for="{p}-tel">Téléphone *</label><input type="tel" id="{p}-tel" name="telephone" required autocomplete="tel" placeholder="06 00 00 00 00"></div>
        <div class="field"><label for="{p}-commune">Commune *</label><input type="text" id="{p}-commune" name="commune" required placeholder="Brest, Quimper, Morlaix…"></div>
      </div>
      {besoin}
      <div class="field"><label for="{p}-message">Votre message *</label><textarea id="{p}-message" name="message" required placeholder="Décrivez la situation : ce qui s'est passé, type d'installation, urgence ou non…"></textarea></div>
      <div class="consent"><input type="checkbox" id="{p}-consent" name="consent" required><label for="{p}-consent">J'accepte d'être recontacté au sujet de ma demande, conformément à la <a href="/politique-de-confidentialite/">politique de confidentialité</a>.</label></div>
      <button type="submit" class="btn btn-accent btn-block">Envoyer ma demande {ic("arrow",18)}</button>
      <p class="form-note">Pour une urgence, appelez directement le <a href="tel:{TELI}">{TEL}</a>.</p>
    </form>'''

def page(path, title, desc, body, active="", schemas=(), img="plombier-devis-client.jpg", noindex=False):
    out = head(path, title, desc, schemas, img, noindex) + header(active) + body + footer()
    d = os.path.join(ROOT, path.strip("/"))
    os.makedirs(d, exist_ok=True)
    fn = os.path.join(d, "index.html") if path.endswith("/") else os.path.join(ROOT, path.strip("/"))
    open(fn, "w", encoding="utf-8").write(out)
    if not noindex: SITEMAP.append(path)

SITEMAP = []

# ------------------------------------------------------------------ SCHÉMAS
def org_schema():
    return {"@context": "https://schema.org", "@type": "Plumber", "@id": URL + "/#entreprise", "name": NOM,
            "url": URL + "/", "telephone": TELI, "email": S["email"], "image": URL + "/images/plombier-devis-client.jpg",
            "logo": URL + "/images/favicon.png", "priceRange": "€€",
            "description": "Réseau d'artisans plombiers intervenant dans tout le Finistère : recherche de fuite, débouchage, chauffe-eau, installation sanitaire, dégât des eaux, rénovation de salle de bain.",
            "address": {"@type": "PostalAddress", "addressLocality": S["ville_base"], "postalCode": S["cp_base"], "addressRegion": "Bretagne", "addressCountry": "FR"},
            "geo": {"@type": "GeoCoordinates", "latitude": S["lat"], "longitude": S["lon"]},
            "areaServed": [{"@type": "AdministrativeArea", "name": "Finistère"}] + [{"@type": "City", "name": c} for z in ZONES for c in z["communes"][:4]],
            "openingHoursSpecification": {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"], "opens": "07:00", "closes": "22:00"}}

def faq_schema(items):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": strip(q), "acceptedAnswer": {"@type": "Answer", "text": strip(a)}} for q, a in items]}

def crumbs_schema(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": URL + h} for i, (n, h) in enumerate(items)]}

# ------------------------------------------------------------------ BLOCS RÉUTILISABLES
def crumbs(items):
    parts = []
    for i, (n, h) in enumerate(items):
        parts.append(f'<span aria-current="page">{esc(n)}</span>' if i == len(items) - 1 else f'<a href="{h}">{esc(n)}</a>')
    return '<nav class="crumbs" aria-label="Fil d\'Ariane">' + '<span class="sep">/</span>'.join(parts) + '</nav>'

def btn_tel(cls="btn btn-accent btn-lg", label=None):
    return f'<a href="tel:{TELI}" class="{cls}">{ic("phone",20)} {label or TEL}</a>'

def sec_head(kicker, title, sub="", center=False, light=False):
    c = " center" if center else ""
    l = " light" if light else ""
    s = f"<p>{sub}</p>" if sub else ""
    return f'<div class="sec-head{c}"><span class="kicker{l}">{kicker}</span><h2>{title}</h2>{s}</div>'

def facts():
    items = [("10 ans", "d'expérience en plomberie"), ("7j/7", "joignables, soirs et week-ends"), ("18 villes", "et leurs alentours, dans tout le 29"), ("0 €", "de surprise : prix annoncé avant")]
    return '<div class="facts">' + "".join(f'<div class="fact"><strong>{a}</strong><span>{b}</span></div>' for a, b in items) + '</div>'

def guarantees(title="Les mêmes garanties, quel que soit l'artisan"):
    g = [("shield", "Artisans assurés", "Décennale et RC professionnelle vérifiées avant l'entrée dans le réseau."),
         ("euro", "Prix annoncé avant", "Diagnostic d'abord, prix ensuite, travaux seulement avec votre accord."),
         ("doc", "Facture pour l'assurance", "Facture détaillée remise à chaque fois, reconnue par les assureurs."),
         ("users", "Un interlocuteur unique", "Le même numéro avant, pendant et après l'intervention.")]
    cards = "".join(f'<div class="gcard">{ic(i,26)}<h3>{t}</h3><p>{d}</p></div>' for i, t, d in g)
    return f'''<section class="sec sec-stone"><div class="wrap">{sec_head("Nos garanties", title, center=True)}<div class="gcards">{cards}</div></div></section>'''

def insurance_wall():
    logos = "".join(f'<li><img src="/images/assurances/{f}" alt="{esc(n)}" loading="lazy" width="120" height="48"></li>' for f, n in ASSURANCES)
    return f'''<section class="sec sec-white ins"><div class="wrap ins-grid">
    <div class="ins-copy"><span class="kicker">Assurances</span><h2>Une facture reconnue par votre assureur</h2>
      <p>Après un dégât des eaux ou une fuite, la facture détaillée remise par l'artisan précise l'origine du sinistre et les travaux réalisés. Elle est acceptée par les assureurs habitation, mutuelles et banques-assureurs, notamment :</p>
      <p class="ins-count"><strong>{len(ASSURANCES)}</strong> assureurs, mutuelles et banques-assureurs</p>
      <a href="/degat-des-eaux/" class="link-arrow">Dégât des eaux : les démarches {ic("arrow",18)}</a></div>
    <ul class="ins-logos">{logos}</ul></div></section>'''

def chantier_card(slug, link=True):
    c = CH[slug]
    _, t, d, svc, w, h = c
    more = f'<a class="ch-more" href="/{svc}/">{esc(SVC[svc]["nom"])} {ic("arrow",16)}</a>' if link else ""
    return f'''<figure class="ch">
      <a href="/images/chantiers/{slug}.jpg" class="ch-img" data-lightbox data-caption="{esc(t)}"><img src="/images/chantiers/{slug}.jpg" alt="{esc(t)}" width="{w}" height="{h}" loading="lazy"><span class="ch-zoom">{ic("plus",18)}</span></a>
      <figcaption><strong>{esc(t)}</strong><span>{esc(d)}</span>{more}</figcaption></figure>'''

def faq_list(items, open_first=True):
    out = []
    for i, (q, a) in enumerate(items):
        o = " open" if (i == 0 and open_first) else ""
        out.append(f'<details class="qa"{o}><summary><span>{q}</span><i aria-hidden="true">{ic("plus",20)}</i></summary><div class="qa-a"><p>{a}</p></div></details>')
    return '<div class="qas">' + "".join(out) + '</div>'

def cta_band(title="Une fuite, une panne, un projet ?", sub="Un seul numéro pour tout le Finistère, 7 jours sur 7."):
    return f'''<section class="cta"><div class="wrap cta-row"><div><h2>{title}</h2><p>{sub}</p></div>
    <div class="cta-btns">{btn_tel()}<a href="/contact/" class="btn btn-ghost-light btn-lg">Devis gratuit</a></div></div></section>'''

def aside_box(title="Besoin d'un plombier ?", text="Un seul numéro pour tout le Finistère : nous missionnons l'artisan du réseau le plus proche de chez vous.", service=None):
    q = f'<button type="button" class="btn btn-line btn-block svc-quote" data-service="{esc(service)}">Demander un devis gratuit</button>' if service else '<a href="/contact/" class="btn btn-line btn-block">Demander un devis gratuit</a>'
    return f'''<aside class="side">
      <div class="side-call"><span class="kicker light">{title}</span><p>{text}</p>
        <a href="tel:{TELI}" class="btn btn-accent btn-block btn-lg">{ic("phone",20)} {TEL}</a>{q}
        <small>7j/7 · Devis gratuit et sans engagement</small></div>
      <a href="/urgence-plombier/" class="side-urg">{ic("alert",20)}<span>Urgence ? Les bons gestes en attendant</span>{ic("arrow",18)}</a>
      <div class="side-list"><p class="side-h">Nos engagements</p><ul>
        <li>{ic("check",18)}<span><strong>Prix annoncé avant travaux</strong> : rien n'est fait sans votre accord.</span></li>
        <li>{ic("check",18)}<span><strong>Artisans vérifiés</strong> : entreprise déclarée, décennale et RC pro.</span></li>
        <li>{ic("check",18)}<span><strong>Facture détaillée</strong> : acceptée par les assurances habitation.</span></li>
        <li>{ic("check",18)}<span><strong>Un seul numéro</strong> : avant, pendant et après l'intervention.</span></li></ul></div>
    </aside>'''

def page_hero(crumb_items, kicker, h1, intro, img=None, img_alt="", service=None, urgent=False, slim=False):
    if slim:
        return f'''<section class="phero phero-slim"><div class="wrap">{crumbs(crumb_items)}<h1>{h1}</h1>{f"<p class='lead'>{intro}</p>" if intro else ""}</div></section>'''
    q = (f'<button type="button" class="btn btn-ghost-light btn-lg svc-quote" data-service="{esc(service)}">Demander un devis</button>' if service
         else '<a href="/contact/" class="btn btn-ghost-light btn-lg">Demander un devis</a>')
    pics = (f'<div class="phero-img"><img src="/images/{img}" alt="{esc(img_alt)}" width="640" height="720" loading="eager"></div>' if img else
            f'<div class="phero-img phero-map">{finistere_map(small=True)}</div>')
    u = " phero-urg" if urgent else ""
    ticks = ["Prix annoncé avant travaux", "Artisans vérifiés et assurés", "Facture pour l'assurance", "Tout le Finistère (29)"]
    return f'''<section class="phero{u}"><div class="wrap phero-grid">
    <div class="phero-copy">{crumbs(crumb_items)}<span class="kicker light">{kicker}</span><h1>{h1}</h1><p class="lead">{intro}</p>
      <div class="btns">{btn_tel()}{q}</div>
      <ul class="ticks">{"".join(f"<li>{ic('check',16)}{t}</li>" for t in ticks)}</ul></div>
    {pics}</div></section>'''

# ------------------------------------------------------------------ CARTE DU FINISTÈRE
COAST = [(-3.64,48.69),(-3.73,48.71),(-3.80,48.70),(-3.86,48.66),(-3.91,48.68),(-3.97,48.73),(-4.05,48.71),(-4.17,48.67),(-4.30,48.66),(-4.37,48.68),(-4.45,48.65),(-4.52,48.63),(-4.60,48.61),(-4.68,48.58),(-4.77,48.52),(-4.77,48.43),(-4.79,48.37),(-4.77,48.33),(-4.66,48.34),(-4.58,48.36),(-4.49,48.38),(-4.40,48.39),(-4.33,48.41),(-4.28,48.44),(-4.29,48.39),(-4.36,48.35),(-4.30,48.33),(-4.24,48.30),(-4.30,48.28),(-4.43,48.29),(-4.52,48.30),(-4.57,48.32),(-4.62,48.29),(-4.62,48.25),(-4.55,48.23),(-4.50,48.21),(-4.42,48.22),(-4.33,48.19),(-4.30,48.12),(-4.33,48.09),(-4.43,48.10),(-4.56,48.07),(-4.73,48.04),(-4.64,48.02),(-4.54,48.01),(-4.47,47.99),(-4.39,47.94),(-4.37,47.82),(-4.34,47.79),(-4.27,47.79),(-4.20,47.81),(-4.16,47.83),(-4.11,47.87),(-4.02,47.87),(-3.98,47.86),(-3.93,47.87),(-3.90,47.83),(-3.84,47.80),(-3.75,47.80),(-3.66,47.78),(-3.55,47.77),(-3.53,47.80),(-3.47,47.86),(-3.44,47.95),(-3.40,48.05),(-3.39,48.15),(-3.41,48.27),(-3.44,48.36),(-3.52,48.45),(-3.56,48.56),(-3.60,48.64)]
def proj(lon, lat, W=600):
    k = W / ((4.85 - 3.30) * 0.667)
    return ((lon + 4.85) * 0.667 * k, (48.80 - lat) * k)

def finistere_map(small=False, active=None):
    pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in (proj(a, b) for a, b in COAST))
    W, H = 600, proj(-4, 47.72)[1]
    dots = []
    MAIN = {"brest","quimper","morlaix","concarneau","quimperle","landerneau","chateaulin","douarnenez","crozon","carhaix-plouguer"}
    for z in VILLES:
        x, y = proj(z["lon"], z["lat"])
        on = " on" if active == z["slug"] else ""
        if z["slug"] not in MAIN and not on:
            dots.insert(0, f'<a class="m-pt m-sm" href="{vurl(z)}" aria-label="Plombier {esc(z["nom"])}"><circle class="dot" cx="{x:.0f}" cy="{y:.0f}" r="5"/></a>' if not small else f'<circle class="m-sm-dot" cx="{x:.0f}" cy="{y:.0f}" r="4"/>')
            continue
        lab = z["nom"].replace("-Plouguer","")
        anchor = "end" if x > 420 else "start"
        dx = -14 if anchor == "end" else 14
        dy = 6
        if z["slug"] == "concarneau": anchor, dx = "end", -14
        if z["slug"] == "quimperle": anchor, dx, dy = "middle", 0, 34
        tag = "a" if not small else "g"
        href = f' href="{vurl(z)}"' if not small else ""
        dots.append(f'<{tag} class="m-pt{on}"{href}><circle class="halo" cx="{x:.0f}" cy="{y:.0f}" r="26"/><circle class="dot" cx="{x:.0f}" cy="{y:.0f}" r="8"/><text x="{x+dx:.0f}" y="{y+dy:.0f}" text-anchor="{anchor}">{esc(lab)}</text></{tag}>')
    return f'''<svg class="fmap" viewBox="0 0 {W:.0f} {H:.0f}" role="img" aria-label="Carte du Finistère et des secteurs couverts par le réseau">
      <defs><pattern id="g" width="18" height="18" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.3" class="m-grid"/></pattern></defs>
      <rect width="{W:.0f}" height="{H:.0f}" fill="url(#g)"/>
      <polygon class="m-land" points="{pts}"/>
      {"".join(dots)}
    </svg>'''

# ------------------------------------------------------------------ CARTE INTERACTIVE (Leaflet)
MAIN_V = {"brest","quimper","morlaix","concarneau","quimperle","landerneau","chateaulin","douarnenez","crozon","carhaix-plouguer"}
def carte_section(title="Carte interactive : trouvez votre artisan", sub="Cliquez sur une ville, cherchez votre commune ou laissez-nous vous localiser : nous vous indiquons la ville du réseau la plus proche, avec ses services et son numéro.", bg="sec-white"):
    data = {"tel": TEL, "telIntl": TELI,
            "services": [{"slug": s["slug"], "court": s["court"]} for s in SERVICES],
            "villes": [{"slug": v["slug"], "nom": v["nom"], "cp": v["cp"], "lat": v["lat"], "lon": v["lon"],
                        "secteur": ZON[v["secteur"]]["nom"], "main": v["slug"] in MAIN_V} for v in VILLES]}
    groups = ""
    for z in ZONES:
        btns = "".join(f'<button type="button" data-ville="{v["slug"]}" data-extra="{esc(v["cp"] + " " + v["lieux"] + " " + " ".join(z["communes"]))}">{ic("pin",15)}<span>{esc(v["nom"])}</span><small>{v["cp"]}</small></button>' for v in VILLES if v["secteur"] == z["slug"])
        groups += f'<div class="clist-g"><p>{esc(z["nom"])}</p>{btns}</div>'
    return f'''<section class="sec {bg}" id="carte-section"><div class="wrap">
  {sec_head("Carte du Finistère", title, sub)}
  <div class="carte-wrap">
    <div class="carte-side">
      <label class="carte-search" for="carte-q">{ic("search",18)}<input type="search" id="carte-q" placeholder="Commune ou code postal…" autocomplete="off"></label>
      <button type="button" class="btn btn-dark btn-block" id="carte-geo">{ic("pin",18)} Trouver l'artisan le plus proche</button>
      <p class="carte-msg" id="carte-msg" aria-live="polite"></p>
      <div class="clist" id="carte-list">{groups}</div>
      <p class="carte-note">Commune absente de la liste ? Nous couvrons tout le Finistère : <a href="tel:{TELI}">{TEL}</a>.</p>
    </div>
    <div class="carte-map"><div id="carte" role="region" aria-label="Carte interactive des villes du réseau dans le Finistère"></div></div>
  </div>
</div>
<script type="application/json" id="carte-data">{json.dumps(data, ensure_ascii=False)}</script>
<link rel="stylesheet" href="/assets/leaflet/leaflet.css">
<script src="/assets/leaflet/leaflet.js" defer></script>
<script src="/assets/finistere-contour.js" defer></script>
<script src="/assets/carte.js?v={asset_v("carte.js")}" defer></script>
</section>'''

# ------------------------------------------------------------------ PAGES
def p_home():
    svc_cards = "".join(f'''<article class="svc">
      <a href="/{s["slug"]}/" class="svc-img"><img src="/images/{s["img"]}" alt="{esc(s["img_alt"])}" width="480" height="360" loading="lazy"></a>
      <div class="svc-body"><span class="svc-n">0{i+1}</span><h3><a href="/{s["slug"]}/">{esc(s["nom"])}</a></h3><p>{esc(s["resume"])}</p>
      <div class="svc-act"><a href="/{s["slug"]}/" class="link-arrow">En savoir plus {ic("arrow",16)}</a><button type="button" class="svc-quote chip" data-service="{esc(s["nom"])}">Devis</button></div></div></article>''' for i, s in enumerate(SERVICES))
    steps = [("Vous appelez", "Un seul numéro pour tout le Finistère. Vous expliquez la situation, on vous conseille tout de suite."),
             ("On missionne", "L'artisan du réseau le plus proche de chez vous part, avec un délai annoncé honnêtement."),
             ("Prix annoncé", "Sur place, il trouve la cause de la panne et vous donne le prix avant de commencer."),
             ("Travail & facture", "Intervention soignée, facture détaillée, et le même numéro pour tout suivi.")]
    steps_html = "".join(f'<li><span class="st-n">{i+1:02d}</span><h3>{a}</h3><p>{b}</p></li>' for i, (a, b) in enumerate(steps))
    zones_list = "".join(f'''<li><a href="{vurl(v)}"><span class="zl-n">{i+1:02d}</span><span class="zl-t"><strong>Plombier {esc(v["nom"])}</strong><small>{esc(v["cp"])} · {esc(ZON[v["secteur"]]["nom"])}</small></span>{ic("arrow",18)}</a></li>''' for i, v in enumerate([VIL[c] for c in ["brest","quimper","morlaix","concarneau","quimperle","landerneau","douarnenez","crozon"]]))
    chs = "".join(chantier_card(c) for c in ["salle-de-bain-renovation-complete", "douche-italienne-avant-apres", "chauffe-eau-ballon-avant-apres", "wc-avant-apres"])
    urg = "".join(f'<a href="/{u[3]}/" class="u-chip">{esc(u[0])}</a>' for u in URGENCES[:4])
    body = f'''
<section class="hero">
  <div class="wrap hero-grid">
    <div class="hero-copy">
      <span class="kicker light">Réseau d'artisans plombiers · Finistère (29)</span>
      <h1>Le plombier du bout du monde, <span class="hl">à deux pas de chez vous.</span></h1>
      <p class="lead">Fuite, canalisation bouchée, chauffe-eau en panne ? Un seul numéro pour tout le Finistère : c'est l'artisan de notre réseau le plus proche qui intervient. 10 ans d'expérience, prix annoncé avant de commencer, facture pour l'assurance.</p>
      <div class="btns">{btn_tel()}<a href="#devis" class="btn btn-ghost-light btn-lg">Devis gratuit en ligne</a></div>
      <div class="hero-proof"><span>{ic("shield",18)} Décennale &amp; RC pro</span><span>{ic("clock",18)} 7j/7, soirs et week-ends</span><span>{ic("euro",18)} Devis gratuit</span></div>
    </div>
    <div class="hero-media">
      <img src="/images/hero-plombier.jpg" alt="Artisan plombier intervenant sur un collecteur d'eau en cuivre" width="1600" height="1067" loading="eager">
      <div class="hero-card"><span class="pulse" aria-hidden="true"></span><div><strong>Prix annoncé sur place</strong><small>avant toute intervention</small></div></div>
      <div class="hero-badge"><strong>29</strong><small>Tout le<br>Finistère</small></div>
    </div>
  </div>
  <div class="wrap">{facts()}</div>
</section>

<section class="urg-strip"><div class="wrap urg-row">
  <p><strong>{ic("alert",18)} Une urgence ?</strong> {urg}</p>
  <div class="urg-btns"><a href="/urgence-plombier/" class="link-arrow light">Les bons gestes {ic("arrow",16)}</a><a href="tel:{TELI}" class="btn btn-accent btn-sm">{ic("phone",16)} Appeler</a></div>
</div></section>

<section class="sec sec-white" id="prestations"><div class="wrap">
  <div class="sec-split">{sec_head("Prestations", "Ce que nos artisans font pour vous")}<p class="sec-aside">Dépannage urgent ou travaux planifiés : chaque prestation a sa page détaillée. Vous hésitez ? Appelez, on vous oriente. <a href="/prestations/" class="link-arrow">Toutes les prestations {ic("arrow",16)}</a></p></div>
  <div class="svcs">{svc_cards}</div>
</div></section>

<section class="sec sec-night" id="apropos"><div class="wrap about">
  <div class="about-copy">
    <span class="kicker light">Qui sommes-nous</span>
    <h2>Un réseau d'artisans installés aux quatre coins du Finistère</h2>
    <p>L'Artisan Plombier Finistérien réunit des plombiers installés à Brest, Quimper, Morlaix, Concarneau, Landerneau, Châteaulin et dans leurs environs. Vous composez un seul numéro, et c'est <strong>l'artisan le plus proche</strong> qui se déplace : moins de route, un délai plus court, et quelqu'un qui connaît les maisons de votre secteur.</p>
    <p>Immeubles de la Reconstruction à Brest, maisons à pans de bois de Morlaix et du Vieux Quimper, longères en pierre de l'intérieur, maisons de vacances exposées aux embruns de la presqu'île au pays bigouden : en 10 ans, nos artisans ont croisé à peu près toutes les pannes que le Finistère peut réserver.</p>
    <div class="btns"><a href="/notre-reseau/" class="btn btn-accent">Découvrir le réseau {ic("arrow",18)}</a><a href="tel:{TELI}" class="btn btn-ghost-light">Parler à un plombier</a></div>
  </div>
  <div class="about-photo"><img src="/images/plombier-devis-client.jpg" alt="Artisans plombiers préparant le devis dans une cuisine" width="1400" height="784" loading="lazy"><div class="about-tag"><strong>18 villes</strong><span>un seul numéro</span></div></div>
</div></section>

<section class="sec sec-white"><div class="wrap">
  {sec_head("Comment ça se passe", "Simple, clair, sans surprise", "Quatre étapes, du premier appel à la facture.", center=True)}
  <ol class="timeline">{steps_html}</ol>
</div></section>

{insurance_wall()}

<section class="sec sec-stone"><div class="wrap">
  <div class="sec-split">{sec_head("Réalisations", "Nos chantiers en images")}<p class="sec-aside">Avant / après : quelques interventions réalisées par les artisans de notre réseau. <a href="/realisations/" class="link-arrow">Voir tous les chantiers {ic("arrow",16)}</a></p></div>
  <div class="ch-grid">{chs}</div>
</div></section>

{carte_section()}

{guarantees("Des artisans que vous rappellerez l'an prochain")}

<section class="sec sec-white" id="faq"><div class="wrap faq-wrap">
  <div>{sec_head("Questions fréquentes", "Avant d'appeler", "Les réponses aux questions que l'on nous pose le plus souvent.")}<a href="/faq/" class="link-arrow">Toutes les questions {ic("arrow",16)}</a></div>
  {faq_list(FAQ_HOME)}
</div></section>

<section class="sec sec-night" id="devis"><div class="wrap contact">
  <div class="contact-copy">
    <span class="kicker light">Devis gratuit</span><h2>Décrivez votre besoin</h2>
    <p>Réponse rapide, sans engagement. Pour une urgence, un appel reste le plus efficace.</p>
    <a href="tel:{TELI}" class="contact-tel">{ic("phone",26)}<span><small>Contact direct, 7j/7</small><strong>{TEL}</strong></span></a>
    <ul class="ticks">{"".join(f"<li>{ic('check',16)}{t}</li>" for t in ["Tout le Finistère (29)", "Artisans vérifiés et assurés", "L'artisan le plus proche intervient", "Prix annoncé avant travaux"])}</ul>
  </div>
  <div class="form-card">{form("s")}</div>
</div></section>
'''
    page("/", "Plombier Finistère (29) : Brest, Quimper, Morlaix | L'Artisan Plombier Finistérien",
         "Réseau d'artisans plombiers dans tout le Finistère (29), 10 ans d'expérience : fuite, débouchage, chauffe-eau, sanitaire, dégât des eaux. Un seul numéro, l'artisan le plus proche intervient. Prix annoncé avant travaux, 7j/7.",
         body, "", [org_schema(), faq_schema(FAQ_HOME)])

def related_services(exclude):
    return "".join(f'<a href="/{s["slug"]}/" class="rel">{ic(SVC_ICON[s["slug"]],22)}<span>{esc(s["nom"])}</span>{ic("arrow",18)}</a>' for s in SERVICES if s["slug"] != exclude)

def zone_links_inline():
    return ", ".join(f'<a href="{vurl(v)}">{esc(v["nom"])}</a>' for v in VILLES)

def p_service(s):
    path = f'/{s["slug"]}/'
    cr = [("Accueil", "/"), ("Prestations", "/prestations/"), (s["nom"], path)]
    blocs = "".join(f'<h2>{t}</h2>{h}' for t, h in s["blocs"])
    blocs += f'<div class="note">{ic("pin",22)}<p><strong>Partout dans le Finistère.</strong> Notre réseau couvre tout le département : {zone_links_inline()}. C\'est l\'artisan le plus proche de chez vous qui se déplace, avec les mêmes engagements partout.</p></div>'
    chs = "".join(chantier_card(c, link=False) for c in s["chantiers"])
    body = page_hero(cr, "Prestation", s["h1"], s["intro"], s["img"], s["img_alt"], service=s["nom"]) + f'''
<section class="sec sec-white"><div class="wrap article-grid"><article class="prose">{blocs}</article>{aside_box(service=s["nom"])}</div></section>
<section class="sec sec-stone"><div class="wrap">
  <div class="sec-split">{sec_head("Réalisations", "Exemples de chantiers")}<p class="sec-aside">Des interventions de ce type réalisées par les artisans du réseau. <a href="/realisations/" class="link-arrow">Tous les chantiers {ic("arrow",16)}</a></p></div>
  <div class="ch-grid ch-3">{chs}</div></div></section>
<section class="sec sec-white"><div class="wrap faq-wrap"><div>{sec_head("FAQ", "Vos questions fréquentes")}</div>{faq_list(s["faq"])}</div></section>
{guarantees()}
<section class="sec sec-stone"><div class="wrap">{sec_head("Près de chez vous", esc(s["nom"]) + " dans votre ville")}<div class="cities">{"".join(f'<a href="{curl(s["slug"], v)}">{ic("pin",16)}<span>{esc(s["court"])} {a_la(esc(v["nom"]))}</span></a>' for v in VILLES)}</div></div></section>
<section class="sec sec-white"><div class="wrap">{sec_head("Nos autres prestations", "Nous pouvons aussi vous aider pour")}<div class="rels">{related_services(s["slug"])}</div></div></section>
{cta_band()}'''
    page(path, s["title"], s["desc"], body, "prestations", [faq_schema(s["faq"]), crumbs_schema(cr)], s["img"])

def p_prestations():
    cr = [("Accueil", "/"), ("Prestations", "/prestations/")]
    rows = "".join(f'''<article class="srow">
      <a href="/{s["slug"]}/" class="srow-img"><img src="/images/{s["img"]}" alt="{esc(s["img_alt"])}" width="560" height="420" loading="lazy"></a>
      <div class="srow-body"><span class="svc-n">0{i+1}</span><h2><a href="/{s["slug"]}/">{esc(s["nom"])}</a></h2><p class="lead-dark">{esc(s["intro"])}</p>
      <ul class="check">{"".join(f"<li>{esc(t)}</li>" for t, _ in s["blocs"][:3])}</ul>
      <div class="btns"><a href="/{s["slug"]}/" class="btn btn-dark">Voir la prestation {ic("arrow",18)}</a><button type="button" class="btn btn-line svc-quote" data-service="{esc(s["nom"])}">Demander un devis</button></div></div></article>''' for i, s in enumerate(SERVICES))
    body = page_hero(cr, "Nos prestations", "Toutes nos prestations de plomberie dans le Finistère",
                     "Dépannage, réparation, installation, rénovation : voici tout ce que les artisans de notre réseau font pour vous, partout dans le 29.",
                     "installation-sanitaire.jpg", "Plombier posant une installation sanitaire") + f'''
<section class="sec sec-white"><div class="wrap srows">{rows}</div></section>
{guarantees()}{cta_band()}'''
    page("/prestations/", "Prestations de plomberie dans le Finistère (29) | L'Artisan Plombier Finistérien",
         "Recherche de fuite, débouchage, chauffe-eau, installation sanitaire, dégât des eaux, rénovation de salle de bain : toutes nos prestations de plomberie dans le Finistère. 06 85 79 47 71.",
         body, "prestations", [crumbs_schema(cr)])

SVC_LOCAL = {
  "recherche-de-fuite": "Les fuites cachées y sont fréquentes sur les raccords anciens : l'eau douce et légèrement agressive du Finistère use l'acier galvanisé et le cuivre ancien.",
  "debouchage-canalisation": "Évacuations anciennes, regards extérieurs et canalisations vers fosse ou tout-à-l'égout : nos artisans débouchent sans produit chimique, au furet ou par hydrocurage.",
  "chauffe-eau": "Avec l'eau douce du département, le tartre est rare mais l'anode s'use vite : un contrôle régulier prolonge nettement la vie du ballon.",
  "installation-sanitaire": "L'air humide et salin use la robinetterie plus vite qu'ailleurs : nous posons des équipements adaptés et des robinets d'arrêt accessibles.",
  "degat-des-eaux": "En copropriété comme en maison, nous stoppons l'écoulement, trouvons l'origine et vous remettons la facture détaillée demandée par l'assurance.",
  "renovation-salle-de-bain": "Remplacement de baignoire par une douche, salle d'eau sous combles ou dans une longère : nous refaisons les réseaux et soignons la ventilation.",
}

def voisines(v, n=6):
    return sorted([o for o in VILLES if o["slug"] != v["slug"]], key=lambda o: (o["lat"]-v["lat"])**2 + ((o["lon"]-v["lon"])*0.67)**2)[:n]

def p_ville(v):
    path = vurl(v); z = ZON[v["secteur"]]; nm = v["nom"]; enm = esc(nm); al = a_la(enm)
    cr = [("Accueil", "/"), ("Villes", "/zones-intervention/"), (f"Plombier {nm}", path)]
    svc = "".join(f'<a href="{curl(s["slug"], v)}" class="rel">{ic(SVC_ICON[s["slug"]],22)}<span>{esc(s["nom"])} {al}</span>{ic("arrow",18)}</a>' for s in SERVICES)
    vois = "".join(f'<a href="{vurl(o)}" class="rel">{ic("pin",22)}<span>Plombier {esc(o["nom"])}</span>{ic("arrow",18)}</a>' for o in voisines(v))
    comm = "".join(f"<li>{esc(c)}</li>" for c in z["communes"])
    faq = [(f"Intervenez-vous rapidement {al} ?", f"Oui. Un artisan de notre réseau est installé dans le secteur {esc(z['nom'])}. Appelez le {TEL} : nous vous donnons un délai réaliste pour {enm} ({v['cp']}) et vous conseillons en attendant."),
           (f"Le prix est-il plus élevé {al} ?", "Non. Les artisans du réseau appliquent les mêmes règles partout : le prix dépend de la panne et du matériel, et il est annoncé avant de commencer.")] + z["faq"]
    inter = "".join(f'<li><a href="{curl(sl, v)}"><strong>{esc(SVC[sl]["nom"])}</strong></a> : {esc(t)}</li>' for sl, t in z["interventions"])
    prose = (f'<h2>Votre plombier {al}</h2><p>{esc(v["local"])}</p>{z["contexte"]}'
             f'<p>Nous intervenons dans tous les quartiers et lieux-dits : {esc(v["lieux"])}.</p>'
             f'<h2>Nos prestations {al}</h2><ul class="check">{inter}</ul>'
             f'<h2>Comment ça se passe ?</h2><ol class="steps-list">'
             f'<li>Vous appelez le <a href="tel:{TELI}">{TEL}</a> et vous expliquez la situation.</li>'
             f'<li>Nous missionnons <strong>l\'artisan du réseau le plus proche de {enm}</strong> et vous annonçons le délai.</li>'
             f'<li>Sur place, il fait le diagnostic et vous annonce <strong>le prix avant de commencer</strong>.</li>'
             f'<li>Il intervient et vous remet une facture détaillée ; vous gardez le même numéro pour tout suivi.</li></ol>'
             f'<h2>Secteur {esc(z["nom"])}</h2><p>Depuis {enm}, nos artisans couvrent aussi :</p><ul class="tags">{comm}</ul>')
    hero = page_hero(cr, f"Plombier {nm} · {v['cp']}", f"Plombier {al} ({v['cp']})",
        f"Fuite, canalisation bouchée, chauffe-eau en panne {al} ? Un artisan plombier de notre réseau, installé près de chez vous, intervient 7j/7. Prix annoncé avant travaux, facture pour l'assurance.")
    hero = hero.replace(finistere_map(small=True), finistere_map(small=True, active=v["slug"]))
    body = hero + (
        f'<section class="sec sec-white"><div class="wrap article-grid"><article class="prose">{prose}</article>{aside_box("Plombier " + enm, "Un seul numéro : nous missionnons l&#x27;artisan le plus proche de " + enm + ".")}</div></section>'
        f'<section class="sec sec-stone"><div class="wrap">{sec_head("Nos prestations", "Nos services de plomberie " + al)}<div class="rels">{svc}</div></div></section>'
        f'<section class="sec sec-white"><div class="wrap faq-wrap"><div>{sec_head("FAQ", "Plombier " + al + " : vos questions")}</div>{faq_list(faq)}</div></section>'
        f'{guarantees()}'
        f'<section class="sec sec-white"><div class="wrap">{sec_head("Villes voisines", "Nous intervenons aussi près de " + enm)}<div class="rels">{vois}</div></div></section>'
        f'{cta_band("Besoin d&#x27;un plombier " + al + " ?", "Un seul numéro, 7 jours sur 7.")}')
    page(path, f"Plombier {nm} ({v['cp']}) : dépannage 7j/7, fuite, chauffe-eau",
         f"Plombier {a_la(nm)} ({v['cp']}) : recherche de fuite, débouchage, chauffe-eau, sanitaire, dégât des eaux, salle de bain. Artisan proche, prix annoncé avant travaux, 7j/7. {TEL}.",
         body, "zones", [faq_schema(faq), crumbs_schema(cr)])

def p_combo(s, v):
    path = curl(s["slug"], v); nm = v["nom"]; enm = esc(nm); al = a_la(enm)
    cr = [("Accueil", "/"), (f"Plombier {nm}", vurl(v)), (s["nom"], path)]
    titre = f'{s["nom"]} {a_la(nm)}'
    blocs = (f'<h2>{esc(s["nom"])} {al} : notre artisan local</h2><p>{esc(v["local"])} {esc(SVC_LOCAL[s["slug"]])}</p>'
             f'<p>Nous intervenons dans tout {enm} ({v["cp"]}) : {esc(v["lieux"])}, ainsi que dans les communes voisines.</p>')
    blocs += "".join(f'<h2>{t}</h2>{h}' for t, h in s["blocs"])
    blocs += (f'<div class="note">{ic("pin",22)}<p><strong>{enm} et alentours.</strong> Voir aussi notre page <a href="{vurl(v)}">plombier {al}</a> '
              f'et la prestation <a href="/{s["slug"]}/">{esc(s["nom"].lower())}</a> dans tout le Finistère.</p></div>')
    others = "".join(f'<a href="{curl(o["slug"], v)}" class="rel">{ic(SVC_ICON[o["slug"]],22)}<span>{esc(o["nom"])} {al}</span>{ic("arrow",18)}</a>' for o in SERVICES if o["slug"] != s["slug"])
    vois = "".join(f'<a href="{curl(s["slug"], o)}" class="rel">{ic("pin",22)}<span>{esc(s["court"])} {a_la(esc(o["nom"]))}</span>{ic("arrow",18)}</a>' for o in voisines(v, 3))
    faq = [(f"Intervenez-vous vite {al} ?", f"Oui, l'artisan le plus proche de {enm} est missionné. Appelez le {TEL} : nous vous donnons un délai réaliste et les bons gestes en attendant.")] + s["faq"]
    chs = "".join(chantier_card(c, link=False) for c in s["chantiers"])
    svcname = f'{s["nom"]} - {nm}'
    body = page_hero(cr, f"{s['court']} · {nm} {v['cp']}", esc(titre), s["intro"], s["img"], s["img_alt"], service=svcname) + (
        f'<section class="sec sec-white"><div class="wrap article-grid"><article class="prose">{blocs}</article>'
        f'{aside_box(esc(s["court"]) + " " + al, "Appelez : l&#x27;artisan le plus proche de " + enm + " se déplace.", service=svcname)}</div></section>'
        f'<section class="sec sec-stone"><div class="wrap">{sec_head("Réalisations", "Exemples de chantiers")}<div class="ch-grid ch-3">{chs}</div></div></section>'
        f'<section class="sec sec-white"><div class="wrap faq-wrap"><div>{sec_head("FAQ", "Vos questions fréquentes")}</div>{faq_list(faq)}</div></section>'
        f'{guarantees()}'
        f'<section class="sec sec-white"><div class="wrap">{sec_head("À " + enm, "Nos autres services")}<div class="rels">{others}</div>'
        f'<div class="gap"></div>{sec_head("À proximité", esc(s["court"]) + " dans les villes voisines")}<div class="rels">{vois}</div></div></section>'
        f'{cta_band(esc(s["court"]) + " " + al + " ?", "Un seul numéro, 7 jours sur 7.")}')
    page(path, f'{titre} ({v["cp"]}) | Plombier 7j/7, devis gratuit',
         f'{s["nom"]} {a_la(nm)} ({v["cp"]}) et environs : artisan plombier proche, prix annoncé avant travaux, facture pour l\'assurance. 7j/7, {TEL}.',
         body, "prestations", [faq_schema(faq), crumbs_schema(cr)], s["img"])

def p_zones():
    cr = [("Accueil", "/"), ("Villes d'intervention", "/zones-intervention/")]
    cards = ""
    for i, z in enumerate(ZONES):
        cities = "".join(f'<a href="{vurl(v)}">{ic("pin",14)} Plombier {esc(v["nom"])}</a>' for v in VILLES if v["secteur"] == z["slug"])
        tags = "".join(f"<li>{esc(c)}</li>" for c in z["communes"])
        cards += f'<article class="zcard"><span class="zl-n">{i+1:02d}</span><h2>{esc(z["nom"])}</h2><p>{esc(z["court"])}</p><div class="zcities">{cities}</div><ul class="tags">{tags}</ul></article>'
    body = page_hero(cr, "Villes d'intervention", "Plombier dans tout le Finistère (29)",
                     "Six secteurs, dix-huit villes principales, un seul numéro. Où que vous soyez dans le département, c'est l'artisan de notre réseau le plus proche qui intervient.") + (
        carte_section("Carte interactive du Finistère") +
        f'<section class="sec sec-stone"><div class="wrap">'
        f'<div class="zcards zcards-full">{cards}</div></div></section>'
        f'<section class="sec sec-stone"><div class="wrap narrow prose center-prose"><h2>Votre commune n\'apparaît pas ?</h2><p>Nos artisans couvrent l\'ensemble du Finistère, sur la côte comme dans les terres. Appelez le <a href="tel:{TELI}">{TEL}</a> : nous vous donnons un délai réaliste pour votre commune.</p></div></section>'
        f'{carte_section("Trouvez l&#x27;artisan le plus proche de chez vous", bg="sec-stone")}{guarantees()}{cta_band()}')
    page("/zones-intervention/", "Plombier dans tout le Finistère (29) : nos villes d'intervention",
         "Plombier à Brest, Quimper, Morlaix, Concarneau, Quimperlé, Landerneau, Douarnenez, Crozon, Châteaulin, Carhaix et dans tout le Finistère. Un artisan proche, 7j/7. 06 85 79 47 71.",
         body, "zones", [crumbs_schema(cr)])

def p_urgence():
    cr = [("Accueil", "/"), ("Urgence plombier", "/urgence-plombier/")]
    gestes = [("Coupez l'eau", "Fermez le robinet d'arrêt général, souvent près du compteur : placard, garage, cave ou regard en limite de terrain. Pour un seul appareil, fermez son robinet d'arrêt."),
              ("Coupez l'électricité", "Si l'eau approche des prises, luminaires ou appareils, coupez le disjoncteur général. Ne touchez pas un appareil électrique les pieds dans l'eau."),
              ("Limitez les dégâts", "Épongez, placez des seaux, mettez à l'abri meubles et papiers. Si l'eau vient du dessus, prévenez le voisin ou le syndic."),
              ("Prenez des photos", "Photographiez les dégâts et l'origine de la fuite avant de nettoyer : elles serviront pour votre assurance.")]
    g = "".join(f'<li><span class="st-n">{i+1}</span><h3>{a}</h3><p>{b}</p></li>' for i, (a, b) in enumerate(gestes))
    em = "".join(f'''<article class="em"><h3>{esc(t)}</h3><p>{esc(d)}</p><div class="em-do"><strong>En attendant</strong> {esc(a)}</div>
      <div class="em-act"><a href="tel:{TELI}" class="btn btn-accent btn-sm">{ic("phone",16)} Appeler</a><a href="/{sl}/" class="link-arrow">{esc(SVC[sl]["nom"])} {ic("arrow",16)}</a></div></article>''' for t, d, a, sl in URGENCES)
    faq = [("Une intervention d'urgence coûte-t-elle plus cher ?", "Une majoration peut s'appliquer le soir, le dimanche ou un jour férié. Elle vous est toujours annoncée avant le déplacement."),
           ("En combien de temps pouvez-vous arriver ?", "Cela dépend de votre commune et du moment. Nous vous donnons au téléphone un délai réaliste, pas une promesse intenable."),
           ("La fuite est sur la canalisation de la rue, que faire ?", "Avant le compteur, c'est le service des eaux qui intervient : appelez le numéro d'urgence indiqué sur votre facture d'eau.")]
    body = page_hero(cr, "Urgence plomberie · 7j/7", "Urgence plombier dans le Finistère, 7 jours sur 7",
                     f"Fuite, dégât des eaux, WC bouché, chauffe-eau qui fuit ? Appelez le {TEL} : nous vous disons tout de suite quoi faire, puis nous missionnons l'artisan le plus proche. Même en urgence, le prix est annoncé avant les travaux.",
                     "degat-des-eaux.jpg", "Dégât des eaux au plafond", urgent=True) + f'''
<section class="sec sec-white"><div class="wrap">
  {sec_head("Les bons réflexes", "En attendant le plombier : 4 gestes qui limitent les dégâts", "En cas de doute, appelez-nous : nous vous guidons par téléphone.")}
  <ol class="timeline tl-urg">{g}</ol>
  <div class="gas">{ic("alert",24)}<p><strong>Odeur de gaz ?</strong> Ce n'est pas une urgence plomberie : ne touchez à aucun interrupteur, n'allumez aucune flamme, aérez, quittez le logement et appelez Urgence Sécurité Gaz au <a href="tel:0800473333">0 800 47 33 33</a> (gratuit) ou le <a href="tel:112">112</a>.</p></div>
</div></section>
<section class="sec sec-stone"><div class="wrap">{sec_head("Nos interventions d'urgence", "Quelle est votre urgence ?", "Pour chaque situation : ce qu'il faut faire tout de suite, et comment intervient notre artisan.")}<div class="ems">{em}</div></div></section>
<section class="sec sec-white"><div class="wrap article-grid"><article class="prose">
  <h2>Comment se passe une intervention d'urgence</h2><ol class="steps-list">
  <li><strong>Vous appelez le {TEL}.</strong> Vous décrivez la situation ; nous vous indiquons immédiatement les gestes à faire.</li>
  <li><strong>Nous missionnons l'artisan le plus proche.</strong> Avec un réseau réparti dans tout le Finistère, c'est un plombier de votre secteur qui se déplace. Le délai annoncé est réaliste.</li>
  <li><strong>Mise en sécurité.</strong> L'artisan arrête la fuite ou le débordement et sécurise l'installation.</li>
  <li><strong>Diagnostic et prix.</strong> Il identifie la cause et vous annonce le prix de la réparation avant de la réaliser.</li>
  <li><strong>Réparation et facture.</strong> Avec votre accord, il répare, contrôle et vous remet une facture détaillée.</li></ol>
  <h2>Urgence ne veut pas dire prix abusif</h2><p>Une urgence, c'est le moment où l'on est le plus vulnérable, et certains dépanneurs en profitent. Chez nous, les règles restent les mêmes :</p>
  <ul class="check"><li>le <strong>prix est annoncé avant les travaux</strong>, majorations éventuelles de soirée ou de week-end comprises ;</li><li>au-delà de 150 € TTC, un <strong>devis écrit</strong> vous est remis avant de commencer ;</li><li>pas de travaux inutiles : on sécurise et on répare ce qui doit l'être, le reste peut attendre un devis à tête reposée ;</li><li>une <strong>facture détaillée</strong> systématique, reconnue par les assurances.</li></ul>
  <div class="tip"><strong>Avant ou après le compteur ?</strong> Si la fuite se situe avant votre compteur d'eau, sur le réseau public, c'est le service des eaux de votre commune ou de votre intercommunalité qui intervient : appelez le numéro d'urgence de votre facture d'eau. Après le compteur, c'est votre installation privée : c'est notre métier.</div>
  <h2>Partout dans le Finistère</h2><p>Notre réseau intervient en urgence dans tout le département : {zone_links_inline()}.</p>
</article>{aside_box("Urgence plomberie", "Appelez-nous : conseils immédiats au téléphone, puis l'artisan le plus proche de chez vous se déplace.")}</div></section>
<section class="sec sec-stone"><div class="wrap faq-wrap"><div>{sec_head("FAQ", "Questions sur l'urgence")}</div>{faq_list(faq)}</div></section>
{guarantees("Même en urgence, vous êtes protégé")}{cta_band("Urgence plomberie ?", "Appelez maintenant : nous vous guidons tout de suite.")}'''
    page("/urgence-plombier/", "Urgence plombier Finistère (29) 7j/7 | Brest, Quimper, Morlaix",
         "Urgence plomberie dans le Finistère 7j/7 : fuite, dégât des eaux, WC bouché, chauffe-eau qui fuit. Conseils immédiats, artisan le plus proche, prix annoncé avant travaux. 06 85 79 47 71.",
         body, "", [faq_schema(faq), crumbs_schema(cr)], "degat-des-eaux.jpg")

def p_reseau():
    cr = [("Accueil", "/"), ("Notre réseau", "/notre-reseau/")]
    charte = [("Prix annoncé avant travaux", "Diagnostic d'abord, prix ensuite. Rien n'est commencé sans votre accord ; devis écrit pour les travaux importants."),
              ("Conseil honnête", "Pas de travaux inutiles : si une réparation suffit, on répare ; si un remplacement s'impose, on explique pourquoi."),
              ("Respect du logement", "Sols et murs protégés, chantier nettoyé avant de partir."),
              ("Ponctualité", "Un délai annoncé de façon réaliste, et vous êtes prévenu en cas d'imprévu."),
              ("Facture détaillée", "Remise à chaque intervention, utile pour votre assurance habitation."),
              ("Suivi après intervention", "Une question, un souci ? Vous rappelez le même numéro : le réseau reste votre interlocuteur.")]
    ch = "".join(f'<li><span class="st-n">{i+1:02d}</span><h3>{a}</h3><p>{b}</p></li>' for i, (a, b) in enumerate(charte))
    zl = "".join(f'<li><strong>{esc(z["nom"])}</strong> : ' + ", ".join(f'<a href="{vurl(v)}">{esc(v["nom"])}</a>' for v in VILLES if v["secteur"] == z["slug"]) + '…</li>' for z in ZONES)
    body = page_hero(cr, "Notre réseau", "Un réseau d'artisans plombiers dans tout le Finistère",
                     "Un seul numéro, et c'est l'artisan du réseau le plus proche de chez vous qui intervient. 10 ans d'expérience, des artisans vérifiés et assurés, les mêmes engagements partout dans le 29.",
                     "plombier-devis-client.jpg", "Artisan plombier expliquant le devis à une cliente") + f'''
<section class="sec sec-white"><div class="wrap article-grid"><article class="prose">
  <h2>Qui sommes-nous ?</h2>
  <p>L'Artisan Plombier Finistérien est un réseau d'artisans plombiers installés aux quatre coins du Finistère. Depuis 10 ans, nous dépannons, réparons et installons : fuites, canalisations bouchées, chauffe-eau, équipements sanitaires, dégâts des eaux, salles de bain.</p>
  <p>L'idée est simple : <strong>un seul numéro pour tout le département</strong> et, pour chaque intervention, l'artisan le plus proche de chez vous. Vous profitez de la réactivité d'un plombier local, avec les garanties et le suivi d'un réseau organisé. Dans un département aussi étendu que le Finistère, du Conquet à Carhaix et de Roscoff à Clohars-Carnoët, cette proximité change tout.</p>
  <h2>Pourquoi un réseau plutôt qu'un seul plombier ?</h2>
  <ul class="check"><li><strong>La proximité</strong> : l'artisan vient de votre secteur, pas de l'autre bout du département. Moins de route, un délai plus court.</li>
  <li><strong>La disponibilité</strong> : si un artisan est déjà sur un chantier, un autre peut prendre le relais.</li>
  <li><strong>La connaissance du terrain</strong> : immeubles de la Reconstruction à Brest, maisons à pans de bois à Morlaix, longères de l'intérieur, maisons de bord de mer battues par les embruns.</li>
  <li><strong>Les mêmes engagements partout</strong> : même charte qualité, même interlocuteur, quel que soit l'artisan.</li></ul>
  <h2>Comment nous sélectionnons nos artisans</h2><p>On ne rejoint pas le réseau sans vérification. Avant de travailler avec un artisan, nous contrôlons :</p>
  <ul class="check"><li>que son entreprise est déclarée et en règle ;</li><li>qu'il dispose d'une assurance décennale et d'une RC professionnelle à jour ;</li><li>son expérience en plomberie et la qualité de son travail ;</li><li>son engagement à respecter notre charte qualité.</li></ul>
  <h2>Les bons réflexes face aux dépanneurs peu scrupuleux</h2><p>Le dépannage à domicile attire malheureusement des entreprises peu sérieuses. Que vous fassiez appel à nous ou à un autre professionnel, retenez ces règles :</p>
  <ul class="check"><li>le professionnel doit vous informer de ses prix <strong>avant</strong> l'intervention ;</li><li>au-delà de 150 € TTC de dépannage ou de réparation, un <strong>devis écrit</strong> doit vous être remis avant les travaux ;</li><li>ne signez rien dans la précipitation et ne payez jamais tout avant que le travail soit fait ;</li><li>exigez une facture détaillée, indispensable pour l'assurance.</li></ul>
  <p>Ce sont exactement les règles que notre réseau applique.</p>
  <h2>Partout dans le Finistère</h2><ul class="check">{zl}</ul>
</article>{aside_box()}</div></section>
<section class="sec sec-night"><div class="wrap">{sec_head("Notre charte qualité", "Six engagements, à chaque intervention", "Chaque artisan du réseau s'y engage par écrit.", light=True)}<ol class="timeline tl-6 tl-dark">{ch}</ol></div></section>
{insurance_wall()}{guarantees()}{cta_band()}'''
    page("/notre-reseau/", "Notre réseau d'artisans plombiers dans le Finistère (29)",
         "L'Artisan Plombier Finistérien : un réseau d'artisans plombiers vérifiés et assurés dans tout le Finistère. Un seul numéro, l'artisan le plus proche intervient. Charte qualité, prix annoncé avant travaux.",
         body, "reseau", [crumbs_schema(cr)])

def p_realisations():
    cr = [("Accueil", "/"), ("Réalisations", "/realisations/")]
    filters = '<div class="filters" role="group" aria-label="Filtrer les chantiers"><button type="button" class="chip on" data-filter="all">Tous</button>' + "".join(
        f'<button type="button" class="chip" data-filter="{s["slug"]}">{esc(s["court"])}</button>' for s in SERVICES if any(c[3] == s["slug"] for c in CHANTIERS)) + '</div>'
    cards = "".join(chantier_card(c[0]).replace('<figure class="ch">', f'<figure class="ch" data-cat="{c[3]}">') for c in CHANTIERS)
    body = page_hero(cr, "Réalisations", "Nos chantiers en images",
                     "Avant / après, installations, réparations : un aperçu du travail réalisé par les artisans de notre réseau. Cliquez sur une photo pour l'agrandir.", slim=True) + f'''
<section class="sec sec-white"><div class="wrap">{filters}<div class="ch-grid ch-masonry">{cards}</div>
<p class="small-note">Photos de chantiers réalisés par les artisans du réseau L'Artisan Plombier, présentées à titre d'exemples de prestations.</p></div></section>
{guarantees()}{cta_band("Un projet similaire ?", "Décrivez-le nous : devis gratuit et sans engagement.")}'''
    page("/realisations/", "Nos réalisations de plomberie | L'Artisan Plombier Finistérien (29)",
         "Avant / après de chantiers de plomberie : salles de bain rénovées, chauffe-eau remplacés, réparations de fuite, installations sanitaires. Réseau d'artisans plombiers dans le Finistère.",
         body, "realisations", [crumbs_schema(cr)])

def p_faq():
    cr = [("Accueil", "/"), ("Questions fréquentes", "/faq/")]
    allq = [q for _, items in FAQ_CATS for q in items]
    nav = "".join(f'<a href="#cat-{i}">{esc(c)}</a>' for i, (c, _) in enumerate(FAQ_CATS))
    cats = "".join(f'<div class="faq-cat" id="cat-{i}"><h2>{esc(c)}</h2>{faq_list(items, open_first=False)}</div>' for i, (c, items) in enumerate(FAQ_CATS))
    body = page_hero(cr, "FAQ", "Questions fréquentes", "Prix, délais, assurance, équipements : les réponses aux questions que l'on nous pose le plus souvent.", slim=True) + f'''
<section class="sec sec-white"><div class="wrap faq-page"><nav class="faq-nav" aria-label="Catégories">{nav}<a href="tel:{TELI}" class="btn btn-accent btn-block">{ic("phone",18)} {TEL}</a></nav><div>{cats}</div></div></section>
{guarantees()}{cta_band("Vous avez une autre question ?", "Appelez-nous, on vous répond directement.")}'''
    page("/faq/", "FAQ plombier Finistère : prix, urgences, assurance | L'Artisan Plombier Finistérien",
         "Toutes les réponses à vos questions : prix d'une intervention, délais, urgences, dégât des eaux et assurance, chauffe-eau, débouchage. Réseau d'artisans plombiers dans le Finistère.",
         body, "faq", [faq_schema(allq), crumbs_schema(cr)])

def p_contact():
    cr = [("Accueil", "/"), ("Contact", "/contact/")]
    body = page_hero(cr, "Contact", "Contact et devis gratuit", "Appelez-nous ou décrivez votre besoin : un artisan de notre réseau vous recontacte rapidement.", slim=True) + f'''
<section class="sec sec-white"><div class="wrap contact contact-light">
  <div class="contact-copy">
    <a href="tel:{TELI}" class="contact-tel">{ic("phone",26)}<span><small>Le plus rapide : appelez</small><strong>{TEL}</strong></span></a>
    <ul class="info-list">
      <li>{ic("clock",20)}<span><strong>7 jours sur 7</strong>, de 7 h à 22 h, appel ou SMS</span></li>
      <li>{ic("mail",20)}<span><a href="mailto:{S["email"]}">{S["email"]}</a></span></li>
      <li>{ic("pin",20)}<span><strong>Tout le Finistère (29)</strong> : Brest, Quimper, Morlaix, Concarneau, Quimperlé, Landerneau, Crozon, Douarnenez, Châteaulin, Carhaix…</span></li>
      <li>{ic("euro",20)}<span><strong>Devis gratuit</strong> et sans engagement</span></li>
    </ul>
    <div class="tip"><strong>Pour un devis plus rapide</strong>, indiquez votre commune, le type d'installation et, si possible, joignez des photos en réponse à notre premier message.</div>
  </div>
  <div class="form-card form-card-light"><h2>Votre demande</h2>{form("c")}</div>
</div></section>
{guarantees()}'''
    page("/contact/", "Contact & devis gratuit | Plombier Finistère (29) - 06 85 79 47 71",
         "Contactez L'Artisan Plombier Finistérien : 06 85 79 47 71, 7j/7. Devis gratuit et sans engagement pour vos travaux de plomberie dans tout le Finistère.",
         body, "contact", [crumbs_schema(cr)])

def legal(path, title, h1, content):
    body = page_hero([("Accueil", "/"), (h1, path)], "", h1, "", slim=True) + f'<section class="sec sec-white"><div class="wrap narrow prose">{content}</div></section>'
    page(path, title, f"{h1} du site {NOM}.", body)

def p_legal():
    legal("/mentions-legales/", f"Mentions légales | {NOM}", "Mentions légales", f'''
<h2>Éditeur du site</h2><p>Le présent site est édité par :</p><ul>
<li>Raison sociale : [À COMPLÉTER]</li><li>Forme juridique et capital : [À COMPLÉTER]</li><li>Adresse du siège : [À COMPLÉTER]</li><li>SIRET : [À COMPLÉTER]</li>
<li>Immatriculation (RCS ou Répertoire des métiers) : [À COMPLÉTER]</li><li>N° de TVA intracommunautaire : [À COMPLÉTER]</li>
<li>Téléphone : {TEL}</li><li>E-mail : {S["email"]}</li><li>Directeur de la publication : [À COMPLÉTER]</li></ul>
<h2>Fonctionnement du réseau</h2><p>{NOM} met en relation ses clients avec des artisans plombiers de son réseau, installés dans le Finistère. Chaque intervention est réalisée par un artisan du réseau, qui dispose de sa propre assurance décennale et responsabilité civile professionnelle. [À COMPLÉTER / À VÉRIFIER selon votre organisation : qui établit le devis et la facture.]</p>
<h2>Assurance professionnelle</h2><p>Assureur et numéro de contrat (décennale / RC professionnelle) : [À COMPLÉTER]. Zone géographique couverte : France.</p>
<h2>Hébergement</h2><p>Le site est hébergé par Netlify, Inc., San Francisco, Californie, États-Unis — <a href="https://www.netlify.com" rel="noopener">www.netlify.com</a>.</p>
<h2>Propriété intellectuelle</h2><p>L'ensemble des contenus de ce site (textes, logo, mise en page) est protégé. Toute reproduction sans autorisation est interdite. Certaines photos sont des illustrations. Les logos des compagnies d'assurance appartiennent à leurs propriétaires respectifs et sont cités à titre informatif.</p>
<h2>Médiation de la consommation</h2><p>Conformément au Code de la consommation, en cas de litige non résolu, vous pouvez recourir gratuitement au médiateur de la consommation : [À COMPLÉTER : nom et coordonnées du médiateur].</p>
<h2>Données personnelles</h2><p>Voir notre <a href="/politique-de-confidentialite/">politique de confidentialité</a>.</p>''')
    legal("/politique-de-confidentialite/", f"Politique de confidentialité | {NOM}", "Politique de confidentialité", f'''
<h2>Responsable du traitement</h2><p>{NOM} — [À COMPLÉTER : raison sociale et adresse] — <a href="mailto:{S["email"]}">{S["email"]}</a>.</p>
<h2>Données collectées</h2><p>Lorsque vous remplissez un formulaire de contact ou de devis, nous collectons : prénom, nom, numéro de téléphone, commune, type de besoin et message. Ces informations sont nécessaires pour vous rappeler et organiser l'intervention.</p>
<h2>Finalités et base légale</h2><p>Vos données servent uniquement à répondre à votre demande, établir un devis et réaliser l'intervention (mesures précontractuelles et exécution du contrat). Elles ne sont jamais vendues.</p>
<h2>Destinataires</h2><ul><li>l'équipe de {NOM} ;</li><li>l'artisan du réseau chargé de votre intervention, pour le strict nécessaire (nom, téléphone, commune, description du besoin) ;</li><li>notre prestataire d'envoi de formulaires (FormSubmit), qui transmet votre message par e-mail.</li></ul>
<h2>Durée de conservation</h2><p>Les données des demandes sans suite sont conservées au maximum 3 ans après le dernier contact. Les données liées à une intervention sont conservées pendant la durée nécessaire à nos obligations légales et comptables.</p>
<h2>Cookies et mesure d'audience</h2><p>Ce site peut utiliser des outils de mesure d'audience et de suivi publicitaire (Google Tag Manager, Google Analytics, Google Ads). Ils ne sont activés qu'avec votre accord, recueilli via le bandeau cookies. Vous pouvez modifier votre choix à tout moment avec le lien « Gérer les cookies » en bas de page.</p>
<h2>Vos droits</h2><p>Vous disposez d'un droit d'accès, de rectification, d'effacement, d'opposition et de limitation du traitement de vos données. Pour les exercer, écrivez-nous à <a href="mailto:{S["email"]}">{S["email"]}</a>. Vous pouvez également introduire une réclamation auprès de la CNIL (<a href="https://www.cnil.fr" rel="noopener">www.cnil.fr</a>).</p>''')

def p_merci():
    body = f'''<section class="phero phero-slim phero-center"><div class="wrap">
  <span class="merci-ic">{ic("check",34)}</span><span class="kicker light">Demande envoyée</span><h1>Merci, votre demande est bien partie</h1>
  <p class="lead">Un artisan de notre réseau vous recontacte rapidement. Pour une urgence, n'attendez pas : appelez directement le {TEL}.</p>
  <div class="btns center">{btn_tel(label="Appeler le " + TEL)}<a href="/" class="btn btn-ghost-light btn-lg">Retour à l'accueil</a></div></div></section>
<section class="sec sec-white"><div class="wrap">{sec_head("En attendant", "Nos conseils")}<div class="rels">
  <a href="/urgence-plombier/" class="rel">{ic("alert",22)}<span>Urgence : les bons gestes</span>{ic("arrow",18)}</a>
  <a href="/notre-reseau/" class="rel">{ic("users",22)}<span>Comment fonctionne notre réseau</span>{ic("arrow",18)}</a>
  <a href="/realisations/" class="rel">{ic("home",22)}<span>Nos chantiers en images</span>{ic("arrow",18)}</a></div></div></section>'''
    page("/merci/", f"Merci | {NOM}", "Votre demande a bien été envoyée.", body, noindex=True)

def p_404():
    body = f'''<section class="phero phero-slim phero-center"><div class="wrap"><span class="kicker light">Erreur 404</span><h1>Cette page n'existe pas</h1>
  <p class="lead">La page demandée a peut-être été déplacée. Besoin d'un plombier ? Appelez le <a href="tel:{TELI}">{TEL}</a> ou revenez à l'<a href="/">accueil</a>.</p></div></section>
<section class="sec sec-white"><div class="wrap">{sec_head("Nos prestations", "Vous cherchiez peut-être")}<div class="rels">{related_services("")}</div></div></section>'''
    out = head("/404.html", f"Page introuvable | {NOM}", "Page introuvable.", noindex=True) + header() + body + footer()
    open(os.path.join(ROOT, "404.html"), "w", encoding="utf-8").write(out)

def write_seo():
    urls = "\n".join(f'  <url><loc>{URL}{p}</loc><priority>{"1.0" if p == "/" else "0.8"}</priority></url>' for p in SITEMAP)
    open(os.path.join(ROOT, "sitemap.xml"), "w").write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n')
    open(os.path.join(ROOT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\n\nSitemap: {URL}/sitemap.xml\n")

if __name__ == "__main__":
    p_home(); p_prestations()
    for s in SERVICES: p_service(s)
    p_urgence(); p_zones()
    for v in VILLES:
        p_ville(v)
        for sv in SERVICES: p_combo(sv, v)
    p_reseau(); p_realisations(); p_faq(); p_contact(); p_legal(); p_merci(); p_404(); write_seo()
    print(len(SITEMAP), "pages indexables générées")
