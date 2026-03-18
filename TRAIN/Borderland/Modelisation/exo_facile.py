import requests

url = 'https://www.gutenberg.org/cache/epub/17/pg17'
response = requests.get(url=url)

text = response.text.split('Chapter')


phrase = ["le", "lapin", "blanc", "regarde", "la", "montre"]
stop_words = ["le", "la", "les", "un", "une", "des"]

retour = [mot for mot in phrase if not mot in stop_words]


import sklearn