from pathlib import Path
import ezdxf,cairosvg
from subprocess import run
from tempfile import TemporaryDirectory
ink='#16333d'; teal='#126f70'; tan='#edcf9f'; red='#b3472b'
def num(a):
    return f'{a:.2f}'.rstrip('0').rstrip('.').replace('.',',')
def text(x,y,t,z=4,c=ink,anchor='start',rot=0):
    items.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" transform="rotate({rot} {x} {y})" font-size="{z}" fill="{c}" font-family="DejaVu Sans">{t}</text>')
def line(x,y,X,Y,c=ink,th=.28):
    items.append(f'<path d="M{x} {y}L{X} {Y}" stroke="{c}" stroke-width="{th}"/>')
def box(x,y,w,h,fill):
    items.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{ink}" stroke-width=".28"/>')
def horizontal(x,X,y,y0,v):
    line(x,y,X,y);text((x+X)/2,y-1.6,num(v),3.7,teal,'middle')
    for a in [x,X]:
        line(a,y0,a,y+(-2 if y<y0 else 2),teal,.18);line(a-1,y+1,a+1,y-1)
def vertical(y,Y,x,x0,v):
    line(x,y,x,Y);text(x-1.5,(y+Y)/2,num(v),3.5,teal,'middle',-90)
    for a in [y,Y]:
        line(x0,a,x+(-2 if x<x0 else 2),a,teal,.18);line(x-1,a+1,x+1,a-1)
with TemporaryDirectory() as tmp:
 files=[]
 for w,H,n in [(800,190,159),(700,180,140),(1100,220,228)]:
    W=w+100; h=w*77/736.5;gap=(H-h)/2
    items=['<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" viewBox="0 0 420 297">']
    text(18,16,'COLORMAMA    /    DESKA DĘBOWA    •    WYMIARY NOMINALNE',5,teal)
    text(18,30,f'{W} × {H} × 25 mm',10)
    text(402,26,f'Napis {w} mm   /   {n} LED',6,ink,'end')
    line(18,36,402,36)
    x=210-W/8;y=87-H/8;X=x+W/4;Y=y+H/4
    box(x,y,W/4,H/4,tan)
    d=ezdxf.readfile(f'../simulation/output/{w}-montaz.dxf')
    path=''
    for e in d.modelspace().query('LWPOLYLINE[layer=="LETTER"]'):
        path+='M'+'L'.join(f'{x+a/4:.4f},{Y-b/4:.4f}' for a,b in e.get_points('xy'))+'Z'
    items.append(f'<path d="{path}" fill="white" fill-rule="evenodd" stroke="{ink}" stroke-width=".2"/>')
    horizontal(x,X,47,y,W)
    horizontal(x+12.5,X-12.5,128,Y-gap/4,w)
    horizontal(x,x+12.5,128,Y,50);horizontal(X-12.5,X,128,Y,50)
    vertical(y,Y,x-10,x,H)
    vertical(y,y+gap/4,X+10,X,gap);vertical(y+gap/4,Y-gap/4,X+10,X,h);vertical(Y-gap/4,Y,X+10,X,gap)
    text(18,139,'FRONT   /   1:4     •     Logo wycentrowane. Przy naturalnej krawędzi wymiary dotyczą prostokąta odniesienia.',4)
    line(18,146,402,146)
    text(18,157,'PRZEKRÓJ PRZEZ L   /   2:1',5,teal)
    a=10.9*w/736.5
    b=75;u=181
    for side in (-1,1):
        box(b-44 if side<0 else b+a,u,44-a,50,tan)
        box(b-a-8 if side<0 else b+a+4.8,231,3.2,1.2,'#303e44')
        if w!=1100:
            box(b-a-8 if side<0 else b+a+4.8,232.2,3.2,11.2,teal)
            box(b-a-8 if side<0 else b+10.5,243.4,a-2.5,4,teal)
        else:
            box(b-a-8 if side<0 else b+10.5,232.2,a-2.5,4,teal)
            box(b-a+.6 if side<0 else b+10.5,212.2,a-11.1,20,teal)
    box(b-a,u,2*a,5,'#c7e9ef')
    z=212.2 if w==1100 else 241.4
    box(b-10,z+3.2,20,2.8,'#657078');box(b-5,z,10,3.2,'#efad3b')
    vertical(u,231,25,31,25)
    horizontal(b-a,b+a,174,u,a)
    text(75,166,'Front',4,ink,'middle')
    line(b+2,183.5,b+17,177,red);line(b+17,177,130,177,red)
    text(131,178,'2,5 mm',4,red)
    text(75,259,'Tył • dostęp do lutów',4,ink,'middle')
    text(171,157,'ZAŁOŻENIA MONTAŻU',5,teal)
    info=[
     'Dąb satynowy, 25 mm po wyrównaniu i szlifie.',
     'Mleczna żywica 2,5 mm po szlifie, na równi z frontem.',
     'Zamknięte środki liter wymagają podparcia podczas zalewania.',
     'Wkładka 10 mm od kołnierza, luz 0,3 mm na stronę.' if w==1100 else 'Obudowa za drewnem 7,6 mm. Rant szerokości 1,6 mm.',
     'Ciemna uszczelka pod rantem, po ściśnięciu około 0,6 mm.',
     'Gniazdo przelotowe Ø10,5 mm. Mocowanie za krawędź płytki.',
     'Dwa otwory Ø3,4 mm w uszkach każdej litery.',
     'Przed wierceniem przyłóż wydruk. Otwory dotyczą uszek,',
     'nie średnicy otworów prowadzących w drewnie.',
     'Pozycję diody pokazano poglądowo. Sprawdź literę O na próbce.'
    ]
    for i,msg in enumerate(info):text(171,170+i*9,msg,4.2)
    line(18,268,402,268)
    text(18,280,'A3   /   mm   /   100%     •     Kontrola skali',4)
    line(118,279,218,279);line(118,277,118,281);line(218,277,218,281);text(168,277,'100 mm',3.3,ink,'middle')
    text(402,280,f'CM–{w}   /   01     •     Rysunek koncepcyjny',4.2,teal,'end')
    dest=f'{tmp}/{w}.pdf'
    cairosvg.svg2pdf(bytestring=(''.join(items)+'</svg>').encode(),write_to=dest)
    files.append(dest)
 run(['pdfunite',*files,'Colormama-deski-A3.pdf'],check=True)
