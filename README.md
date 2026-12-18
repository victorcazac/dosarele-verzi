# Dosarele Verzi

Prototip de site despre integritatea funcționarilor din domeniul mediului din Republica Moldova: apariții în media, promisiuni publice, declarații de avere, acte semnate, controale și legături. Fiecare afirmație are etichetă, document și locul exact din document.

**Niciun profil real nu e publicat.** Dosarul exemplu, actul și firma sunt fictive. Structura instituțiilor e cea din actele publice din 2026.

## Cum se modifică

Nu edita fișierele `.html`: se generează.

1. Schimbă datele în `date/exemplu.yaml` (sau `date/organigrama.yaml`).
2. Rulează `pip install jinja2 pyyaml`, apoi `python genereaza.py`.
3. Pentru imaginile de distribuire: `python genereaza.py --imagini` (cere `playwright`).

Un fapt se corectează o dată și apare corect în dosar, în pagina actului și în pagina firmei. Totalurile, termenele, data actualizării și schema de legături se calculează.

Generatorul se oprește, fără să scrie nimic, dacă:

- o afirmație nu are sursă și loc exact;
- apare o etichetă care nu e publică („Neconfirmat”, „Neverificat”);
- sumele nu se adună, un link nu duce nicăieri sau un câmp e gol;
- textul conține un posibil IDNP, un telefon mobil sau un email.

## Schema de legături

O persoană sau o firmă nouă intră la `noduri`, o legătură la `legaturi`. Legăturile „a semnat acte” se adaugă singure, din lista `acte`. Liniile se desenează în browser, după poziția căsuțelor.

## Fișiere

- `sabloane/` - șabloanele paginilor
- `site.css`, `site.js` - aspectul și interacțiunile; paginile se citesc și fără JavaScript
- `fonturi/` - Onest, găzduit local (licența OFL în folder)
- `date/exemplu-dovezi.csv`, `.json` - export generat

Structura declarațiilor pe ani continuă ideea proiectului avere.md al Asociației ADEPT (2014-2018).
