import os
from dotenv import load_dotenv
import csv

load_dotenv()

CSV_PATH = os.getenv("CSV_PATH") 

def load_csv ():
    """
    Traduire le fichier csv en dictionnaire
    """
    with open(CSV_PATH) as csvfile:
        spamreader = csv.reader(csvfile, delimiter=',')
        for row in spamreader:
            print(', '.join(row))
