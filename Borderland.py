import requests
import argparse
import re

def cleanbook(book_id:str):

    url = f'https://www.gutenberg.org/cache/epub/{book_id}/pg{book_id}'

    reponse = requests.get(url=url)
    reponse.raise_for_status()

    text = reponse.text

    start = re.search(r'\*\*\* START OF .?+\*\*\*',text)
    if start:
        text = text[start.start():]
    
    end = re.search(r'\*\*\* START OF .?+\*\*\*',text)
    if end:
        text = text[:end.end()]
    
    return text.strip()

parser = argparse.ArgumentParser(description='Analyse de livre provenant de l\'organisation Gutenberg')

parser.add_argument('id',type=int,default=0,help='Entrez l\'id du livre.')

arg = parser.parse_args()

if __name__ == '__main__':
    cleanbook(arg.id)

    if not arg.id:
        parser.print_help()