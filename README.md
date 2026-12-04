# L'Artisan Plombier Finistérien (29)

Site statique (HTML/CSS/JS, sans build côté hébergeur) du réseau d'artisans plombiers dans le Finistère.

## Structure

- 6 pages prestations (`/recherche-de-fuite/`, `/chauffe-eau/`…)
- 18 pages villes (`/plombier-brest/`, `/plombier-quimper/`, `/plombier-morlaix/`…)
- 108 pages « prestation + ville » (`/chauffe-eau-brest/`, `/debouchage-canalisation-quimper/`…)
- Accueil, urgence, villes d'intervention, réseau, réalisations, FAQ, contact, mentions légales, confidentialité, merci, 404, `sitemap.xml`, `robots.txt`.

## Modifier le site

Les pages sont générées par `_generateur/build.py` à partir des textes de `_generateur/contenu.py`
(téléphone, e-mail, prestations, villes, FAQ…). Après une modification :

```bash
python3 _generateur/build.py
```

## À compléter avant la mise en ligne

- **Nom de domaine** : adresse provisoire `https://lartisan-plombier-finisterien.netlify.app` (variable `url` dans `contenu.py`).
- **E-mail** : les formulaires partent (via FormSubmit) vers l'adresse `email` de `contenu.py`. FormSubmit enverra un e-mail d'activation au premier envoi depuis ce site.
- **Mentions légales** : champs `[À COMPLÉTER]` (raison sociale, SIRET, assureur, médiateur).
- **Suivi Google** : Google Tag Manager / Google Ads / GA4 non installés (identifiants propres à ce site à ajouter).
