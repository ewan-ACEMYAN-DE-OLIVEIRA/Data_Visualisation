from flask import Flask,render_template
from services.csv_reader import load_csv

app = Flask(__name__)

@app.route("/")
def hello_world():
    dict_date = load_csv()
    for row in dict_date :
    #    print(row)
        print(row["auteur"])
    return render_template("index.html")

@app.route("/test")
def test():
    # dict_date = load_csv()
    # for row in dict_date :
    # #    print(row)
    #     print(row["auteur"])
    return render_template("test.html")


if __name__ == "__main__":
    app.run(debug=True,host="127.0.0.1", port=5000)