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

## Apariții în media

Rândurile din `media` se pun în orice ordine. Site-ul le sortează și le grupează singur, cu cele mai noi sus:

- fiecare an și fiecare lună cu apariții apare automat, cu numărul lor;
- anul cel mai nou e deschis, ceilalți sunt pliați;
- într-un an cu cel mult 6 apariții sunt deschise toate lunile, altfel doar ultima;
- fiecare lună are link stabil, de exemplu `#media-2025-05`.

## Termenele promisiunilor

Graficul „Cât a mai rămas” se face din câmpurile promisiunii: `spus`, `pana` (data termenului), `realizat` (data îndeplinirii) și `socotit` (cum a fost transformat în dată un termen vag). Zilele se recalculează în browser la fiecare deschidere. Generatorul refuză „Îndeplinită” fără dată și „Neîndeplinită” fără termen sau înainte de termen.

## Schema de legături

O persoană sau o firmă nouă intră la `noduri`, o legătură la `legaturi`. Legăturile „a semnat acte” se adaugă singure, din lista `acte`. Liniile se desenează în browser, după poziția căsuțelor.

## Fișiere

- `sabloane/` - șabloanele paginilor
- `site.css`, `site.js` - aspectul și interacțiunile; paginile se citesc și fără JavaScript
- `fonturi/` - Onest, găzduit local (licența OFL în folder)
- `date/exemplu-dovezi.csv`, `.json` - export generat

Structura declarațiilor pe ani continuă ideea proiectului avere.md al Asociației ADEPT (2014-2018).
