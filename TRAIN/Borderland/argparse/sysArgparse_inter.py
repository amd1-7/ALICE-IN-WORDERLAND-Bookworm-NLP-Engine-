import argparse

parser = argparse.ArgumentParser(description='Lire fichier.txt')

parser.add_argument('--fichier',type=str,default=None,help='Le fichier à lire')
parser.add_argument('--maj',action='store_true',help='Mettre en majuscule')

arg = parser.parse_args()

with open(arg.fichier,'r') as f:
        txt = f.read()
        if arg.maj:
            txt = txt.upper()
        print(txt)