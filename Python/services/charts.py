"""
Génération des graphiques Vizora (matplotlib).

- Chaque graphique = une fonction `chart_xxx(rows)` qui dessine sur une Figure.
- Le registre CHARTS regroupe les graphiques par rubrique (menu du front).
- `render_chart(chart_id, filtres)` est la fonction appelée par le backend :
  elle dessine le graphique en mémoire et renvoie les octets du PNG.
"""
import io
from collections import Counter
from datetime import datetime

from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator

from services.csv_reader import load_csv
from base64 import b64encode


VERT = "#004943"
BORDEAUX = "#5a1a2e"
BLEU = "#1f77b4"
GRIS = "#d3d3d3"
PALETTE = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd",
           "#8c564b", "#e377c2", "#7f7f7f", "#bcbd22", "#17becf"]
FOND = "#fffaf6"  # fond crème du site

# Mots-clés pour repérer les caméras de surveillance dans la colonne `type`
MOTS_SURVEILLANCE = ("surveillance", "camera", "caméra", "webcam", "dashcam", "cctv")
# Valeurs considérées comme « vide »
VIDES = {"", "null", "none", "nan", "n/a", "na", "inconnu", "inconnue", "unknown"}


# Nettoyage des données (le CSV contient des espaces, des "null", des listes…)
def _clean(value):
    """Texte propre en minuscules, ou None si vide / null."""
    if value is None:
        return None
    v = str(value).strip().lower()
    return None if v in VIDES else v

def _auteurs(value):
    """'[jean; jeanne;greg]' -> ['jean', 'jeanne', 'greg'] ; 'null' -> []"""
    v = _clean(value)
    if v is None:
        return []
    v = v.strip("[]")
    return [a.strip() for a in v.split(";") if a.strip() and a.strip() not in VIDES]

def _annee(value):
    """'20-01-2001' -> 2001 (None si illisible)."""
    v = str(value or "").strip()
    for fmt in ("%d-%m-%Y", "%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(v, fmt).year
        except ValueError:
            continue
    return None

def _is_surveillance(type_):
    return type_ is not None and any(m in type_ for m in MOTS_SURVEILLANCE)

def _new_fig(title):
    """Figure + axes au style Vizora."""
    fig = Figure(figsize=(8, 5), dpi=100, facecolor=FOND)
    ax = fig.subplots()
    ax.set_facecolor(FOND)
    ax.set_title(title, color=BORDEAUX, fontsize=16, fontweight="bold", pad=15)
    return fig, ax

def _no_data(title):
    fig, ax = _new_fig(title)
    ax.axis("off")
    ax.text(0.5, 0.5, "Aucune donnée disponible", ha="center", va="center",
            fontsize=14, color="#888", transform=ax.transAxes)
    return fig

def _clean_axes(ax):
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)

def _pie(labels, values, title):
    if not values or sum(values) == 0:
        return _no_data(title)
    fig, ax = _new_fig(title)
    ax.pie(values, labels=labels, colors=PALETTE[:len(values)], startangle=90,
           counterclock=False, autopct="%1.0f%%", pctdistance=0.75,
           wedgeprops=dict(edgecolor=FOND, linewidth=2),
           textprops=dict(fontsize=11))
    ax.axis("equal")
    return fig


def _bar_h(counter, title, xlabel="Nombre d'images", ylabel="", top=15):
    """Barres horizontales triées (le plus grand en haut)."""
    if not counter:
        return _no_data(title)
    items = counter.most_common(top)[::-1]
    fig, ax = _new_fig(title)
    ax.barh([k for k, _ in items], [v for _, v in items], color=BLEU)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    _clean_axes(ax)
    fig.tight_layout()
    return fig

def chart_auteur_presence(rows):
    """Camembert : une œuvre a-t-elle un auteur ?"""
    avec = sum(1 for r in rows if _auteurs(r.get("auteur")))
    return _pie(["Avec auteur", "Sans auteur"], [avec, len(rows) - avec],
                "Les images ont-elles un auteur ?")


def chart_auteur_vs_licence(rows):
    """Barres empilées : les images sans auteur sont-elles plus souvent sans licence ?"""
    titre = "Licence connue selon la présence d'un auteur"
    if not rows:
        return _no_data(titre)
    cpt = Counter()
    for r in rows:
        a = "Avec auteur" if _auteurs(r.get("auteur")) else "Sans auteur"
        l = "connue" if _clean(r.get("license")) else "inconnue"
        cpt[(a, l)] += 1
    cats = ["Avec auteur", "Sans auteur"]
    connue = [cpt[(c, "connue")] for c in cats]
    inconnue = [cpt[(c, "inconnue")] for c in cats]
    fig, ax = _new_fig(titre)
    ax.bar(cats, connue, color="#4682b4", label="Licence connue")
    ax.bar(cats, inconnue, bottom=connue, color=GRIS, label="Licence inconnue")
    ax.set_ylabel("Nombre d'images")
    ax.legend(frameon=False)
    _clean_axes(ax)
    fig.tight_layout()
    return fig

def chart_licence_protegee(rows):
    """Camembert : l'image est-elle protégée par une licence ?"""
    avec = sum(1 for r in rows if _clean(r.get("license")))
    return _pie(["Avec licence", "Sans licence"], [avec, len(rows) - avec],
                "Images protégées par une licence")

def chart_licence_top(rows):
    """Barres : licences les plus utilisées."""
    c = Counter(_clean(r.get("license")) for r in rows)
    c.pop(None, None)
    c = Counter({k.upper(): v for k, v in c.items()})
    return _bar_h(c, "Licences les plus utilisées", ylabel="Licence")

def chart_lieu_top(rows):
    """Barres : lieux qui reviennent le plus."""
    c = Counter(_clean(r.get("lieu_geographique")) for r in rows)
    c.pop(None, None)
    c = Counter({k.title(): v for k, v in c.items()})
    return _bar_h(c, "Lieux les plus fréquents", ylabel="Lieu")


def chart_lieu_surveillance(rows):
    """Barres : lieux avec le plus de vidéosurveillance."""
    c = Counter()
    for r in rows:
        if _is_surveillance(_clean(r.get("type"))):
            lieu = _clean(r.get("lieu_geographique"))
            if lieu:
                c[lieu.title()] += 1
    return _bar_h(c, "Lieux avec le plus de vidéosurveillance", ylabel="Lieu")

def chart_type_repartition(rows):
    """Camembert : répartition des types d'images."""
    c = Counter(_clean(r.get("type")) for r in rows)
    c.pop(None, None)
    return _pie([k.capitalize() for k in c], list(c.values()),
                "Répartition des types d'images")

def chart_source_par_type(rows):
    """Histogramme empilé : source × type (quel réseau social est le plus important ?)."""
    titre = "Sources par type d'image"
    cpt = Counter()
    for r in rows:
        s, t = _clean(r.get("source")), _clean(r.get("type"))
        if s and t:
            cpt[(s, t)] += 1
    if not cpt:
        return _no_data(titre)
    total_source = Counter()
    for (s, _), v in cpt.items():
        total_source[s] += v
    sources = [s for s, _ in total_source.most_common()]
    types = sorted({t for _, t in cpt})

    fig, ax = _new_fig(titre)
    bas = [0] * len(sources)
    for i, t in enumerate(types):
        vals = [cpt[(s, t)] for s in sources]
        ax.bar(sources, vals, bottom=bas, label=t.capitalize(), color=PALETTE[i % len(PALETTE)])
        bas = [b + v for b, v in zip(bas, vals)]
    ax.set_xlabel("Source")
    ax.set_ylabel("Nombre d'images")
    ax.legend(frameon=False)
    ax.tick_params(axis="x", rotation=30)
    _clean_axes(ax)
    fig.tight_layout()
    return fig

def chart_images_par_annee(rows):
    """Histogramme : nombre d'images par année."""
    titre = "Nombre d'images par année"
    c = Counter(_annee(r.get("date")) for r in rows)
    c.pop(None, None)
    if not c:
        return _no_data(titre)
    annees = sorted(c)
    fig, ax = _new_fig(titre)
    ax.bar([str(a) for a in annees], [c[a] for a in annees], color=BLEU)
    ax.set_xlabel("Année")
    ax.set_ylabel("Nombre d'images")
    ax.tick_params(axis="x", rotation=45)
    _clean_axes(ax)
    fig.tight_layout()
    return fig

CHARTS = {
    "auteur": [
        ("auteur_presence", chart_auteur_presence),
        ("auteur_vs_licence", chart_auteur_vs_licence),
    ],
    "licence": [
        ("licence_protegee", chart_licence_protegee),
        ("licence_top", chart_licence_top),
    ],
    "geolocalisation": [
        ("lieu_top", chart_lieu_top),
        ("lieu_surveillance", chart_lieu_surveillance),
    ],
    "type": [
        ("type_repartition", chart_type_repartition),
    ],
    "source": [
        ("source_par_type", chart_source_par_type),
    ],
    "date": [
        ("images_par_annee", chart_images_par_annee),
    ],
}
# Index à plat : id du graphique -> fonction qui le dessine
BUILDERS = {chart_id: fn for liste in CHARTS.values() for chart_id, fn in liste}

# Filtres autorisés (= colonnes du CSV, plus "annee" tirée de la date)
FILTRES_OK = ("lieu_geographique", "license", "type", "source", "annee")


def _filtrer(rows, filtres):
    """Garde les lignes qui correspondent à tous les filtres. Ex: {"license": "by"}"""
    def ok(r):
        for champ, voulu in filtres.items():
            if champ == "annee":
                if _annee(r.get("date")) != int(voulu):
                    return False
            elif _clean(r.get(champ)) != _clean(voulu):
                return False
        return True
    return [r for r in rows if ok(r)]

def render_chart(chart_id, filtres=None):
    """
    Dessine un graphique à la demande et renvoie les octets du PNG.
    Rien n'est écrit sur le disque. Lève KeyError si l'id est inconnu.
    """
    # print(BUILDERS)
    fig = BUILDERS[chart_id](_filtrer(load_csv(), filtres or {}))
    # print(type(fig))
    buf = io.BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight", facecolor=fig.get_facecolor())
    base64img = "data:image/png;base64,"+b64encode(buf.getvalue()).decode('ascii')
    return base64img