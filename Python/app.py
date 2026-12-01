from flask import Flask
from services.csv_reader import load_csv

app = Flask(__name__)

@app.route("/")
def hello_world():
    dict_date = load_csv()
    for row in dict_date :
       print(row)
    return "<p>Hello, World!</p>"


if __name__ == "__main__":
  app.run(host="127.0.0.1", port=5000)