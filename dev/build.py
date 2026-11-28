# Builds ../index.html (the GitHub Pages page) from flight-808.html and extracts g.js for the Node checks.
# Run from this folder:  python3 build.py && node --check g.js && node fuzz.js && node fuzz2.js && node mk.js
import os
here=os.path.dirname(os.path.abspath(__file__))
s=open(os.path.join(here,'flight-808.html')).read(); i=s.index('<header>')
doc='<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><style>body{margin:0}img{max-width:100%}[hidden]{display:none!important}</style>\n'+s[:i]+'</head><body>\n'+s[i:]+'</body></html>\n'
open(os.path.join(here,'..','index.html'),'w').write(doc)
open(os.path.join(here,'g.js'),'w').write(s[s.index('<script>')+8:s.rindex('</script>')])
