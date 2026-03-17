import requests
from joblib import Memory
import os

cache = './cache'

mem = Memory(cache,verbose=0)

@mem.cache
def get_clean_book(book_id:int):
    url = f'https://www.gutenberg.org/cache/epub/{book_id}/pg{book_id}'

    for i in range(2):
        try:
            reponse = requests.get(url=url,timeout=2)
            reponse.raise_for_status()
            break

        except requests.RequestException as a:
            if i == 1:
                raise a
    if reponse.status_code not in range(200,300):
        return reponse.raise_for_status();

    text = reponse.text

    text = text.replace('START OF THE PROJECT GUTENBERG EBOOK','')
    print(text)

get_clean_book(17)

