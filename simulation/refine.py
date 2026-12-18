import math,json
from pathlib import Path
from build import layout
import csv
def run():
 layouts=[layout(w) for w in [1100,700,800]]
 for s in layouts:
  rows=[]
  for l in s['letters']:
   seq=l['d']
   def cost(p):return sum(math.dist(a,b)**2 for a,b in zip(p,p[1:]))
   while True:
    score=cost(seq)
    nxt=min((seq[:a]+seq[a:b][::-1]+seq[b:] for a in range(1,len(seq)-1) for b in range(a+2,len(seq)+1)),key=cost)
    if cost(nxt)>=score-1e-6:break
    seq=nxt
   l['d']=seq
   for i,(x,y) in enumerate(seq):
    rows.append([l['k'],i+1,round(x,3),round(s['H']-y,3)])
  with open(f"output/{s['w']}-LED.csv",'w') as f:
   wr=csv.writer(f);wr.writerow(['letter','index','x_mm','y_mm']);wr.writerows(rows)
 Path('layouts.json').write_text(json.dumps(layouts,separators=(',',':')))
run()
