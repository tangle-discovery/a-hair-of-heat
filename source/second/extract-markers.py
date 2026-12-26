import fitz, json
d=fitz.open('s.pdf')
def dots(i,col):
 for v in d[i].get_drawings():
  r=v['rect']
  x,y=(r.x0+r.x1)/2,(r.y0+r.y1)/2
  if v['fill']!=col or r.width<1:continue
  if i==5 and 123<x<300 and 294<y<386:yield (x,y)
  if i==7 and 120<x<300 and 625<y<655:yield (x,y)
series={}
for col,gap in [((0,0,0),3),((1,0,0),4.5),((0,0,1),6)]:
 a,b=list(dots(5,col)),list(dots(7,col))
 assert len(a)==len(b)
 series[str(gap)]=[[round(q,4) for q in (*x,*y)] for x,y in zip(a,b)]
print(json.dumps(series,separators=(',',':')))
