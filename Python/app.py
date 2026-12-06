from flask import Flask,render_template, Response,request, abort
from services.csv_reader import load_csv
from services.charts import *

app = Flask(__name__)

LIBELLES = {
    "auteur_presence": "Présence d'un auteur",
    "auteur_vs_licence": "Auteur et licence",
    "licence_protegee": "Images protégées",
    "licence_top": "Licences les plus utilisées",
    "lieu_top": "Lieux les plus fréquents",
    "lieu_surveillance": "Lieux de vidéosurveillance",
    "type_repartition": "Répartition des types",
    "source_par_type": "Sources par type",
    "images_par_annee": "Images par année",
}

# {"auteur": [("auteur_presence", "Présence d'un auteur"), ...], ...}  -> pour le menu
MENU = {rub: [(cid, LIBELLES.get(cid, cid)) for cid, _ in liste]
        for rub, liste in CHARTS.items()}

# Liste à plat de tous les graphiques, dans l'ordre : sert aux flèches et aux points
TOUS = [(rub, cid) for rub, liste in CHARTS.items() for cid, _ in liste]
IDS = [cid for _, cid in TOUS]

@app.route("/")
def hello_world():
    #dict_date = load_csv()
    #for row in dict_date :
    #    print(row)
        #print(row["auteur"])
    # g = render_chart("licence_protegee")
    # print(g)
    # return render_template("index.html", g=g)
    g = request.args.get("g", IDS[0])
    if g not in IDS:
        abort(404)
    i = IDS.index(g)
    image = render_chart(g)
    return render_template("index.html", g=g, image=image,rubrique=TOUS[i][0], precedent=IDS[i - 1],
        suivant=IDS[(i + 1) % len(IDS)], ids=IDS, menu=MENU)

@app.route("/test")
def test():
    # dict_date = load_csv()
    # for row in dict_date :
    # #    print(row)
    #     print(row["auteur"])
    return render_template("test.html")
   
if __name__ == "__main__":
    app.run(debug=True,host="127.0.0.1", port=5000)