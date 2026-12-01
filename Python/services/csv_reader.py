import os
from dotenv import load_dotenv
import csv

load_dotenv()

CSV_PATH = os.getenv("CSV_PATH") 

def load_csv ():
    """
    Traduire le fichier csv en dictionnaire
    """
    # dict_csv : dict = {}
    list_data : list = []
    with open(CSV_PATH) as csvfile:
        spamreader = csv.DictReader(csvfile, delimiter=',')
        for row in spamreader:
            list_data.append(row)
            # print(row['type'])
    return list_data
