import os
from dotenv import load_dotenv
import csv

load_dotenv()

CSV_PATH = os.getenv("CSV_PATH") 

def load_csv ():
    """
    Traduire le fichier csv en dictionnaire
    """
    dict_csv : dict = {}
    key : list[str] = []
    with open(CSV_PATH) as csvfile:
        spamreader = csv.DictReader(csvfile, delimiter=',')
        print(type(spamreader))
        # for row in spamreader:
        #     print(row)
        #     print(row['type'])
    return spamreader
