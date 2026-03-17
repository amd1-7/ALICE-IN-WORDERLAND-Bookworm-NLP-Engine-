import argparse

parser = argparse.ArgumentParser(description='Indiquez votre nom pour le voir écrit plusieur fois')

parser.add_argument('--nom',type=str,default=None,help='Ton nom')
parser.add_argument('--time',type=int,default=0,help='Repetition voulu')

arg = parser.parse_args()

for i in range(arg.time):
    print(arg.nom)