import requests
import re

url = 'https://www.gutenberg.org/cache/epub/17/pg17.txt'

requete = requests.get(url=url)
text = requete.text
match_start = re.search(r'\*\*\* START OF.+?\*\*\*', text)
match_end = re.search(r'\*\*\* START OF.+?\*\*\*', text)
if match_start:
    text = text[match_start.end():]

print(match_start)