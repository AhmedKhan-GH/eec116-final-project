"""Core floorplan as SVG (vector), same layout as make_floorplan.py.  1 unit = 1 lambda."""
P=170; NB=8; CX=1360; W=1530; HT=1116; M=110
REG='#ffcd96'; ADD='#96c3f0'; MUX='#aae196'; AND='#cdcdf0'; NOR='#f0aac8'; DRV='#f0dc78'
o=[]; Y=lambda y: 50+(HT-y)
def box(x,y,w,h,col,lab,fs=20,rot=False):
    o.append(f'<rect x="{M+x}" y="{Y(y+h)}" width="{w}" height="{h}" fill="{col}" stroke="black" stroke-width="2.5"/>')
    cx,cy=M+x+w/2,Y(y+h/2); lines=lab.split('\n')
    for k,l in enumerate(lines):
        dy=(k-(len(lines)-1)/2)*fs*1.15
        tr=f' transform="rotate(-90 {cx} {cy})"' if rot else ''
        o.append(f'<text x="{cx}" y="{cy+dy}" font-size="{fs}" font-family="DejaVu Sans" font-weight="bold" text-anchor="middle" dominant-baseline="central"{tr}>{l}</text>')
for b in range(NB):
    x=P*b
    box(x,930,P,186,REG,'Input reg'); box(x,744,P,186,ADD,'Subtractor'); box(x,558,P,186,ADD,'Adder')
    box(x,465,130,93,MUX,'Mux'); box(x,372,70,93,AND,'AND'); box(x+70,372,70,93,AND,'AND')
    box(x,186,P,186,REG,'Max reg'); box(x,0,P,186,REG,'Acc reg')
    o.append(f'<text x="{M+x+P/2}" y="30" font-size="18" font-family="DejaVu Sans" text-anchor="middle">Bit {b}</text>')
box(CX,930,170,186,REG,'Clear reg'); box(CX,744,170,186,ADD,'Subtractor')
for k,lab in enumerate(('Mux select','Clear driver','Clear driver')): box(CX+40*k,465,40,93,DRV,lab,12,True)
box(CX-20,372,190,93,NOR,'NOR8'); box(CX,186,170,186,REG,'Zero reg'); box(CX,0,80,93,DRV,'Clock\ndriver',15)
o.append(f'<rect x="{M}" y="{Y(HT)}" width="{W}" height="{HT}" fill="none" stroke="black" stroke-width="2.5"/>')
o.append(f'<line x1="{M}" y1="{Y(0)+25}" x2="{M+W}" y2="{Y(0)+25}" stroke="black" stroke-width="2.5"/>')
o.append(f'<text x="{M+W/2}" y="{Y(0)+52}" font-size="20" font-family="DejaVu Sans" text-anchor="middle">{W}λ</text>')
o.append(f'<line x1="{M+W+25}" y1="{Y(HT)}" x2="{M+W+25}" y2="{Y(0)}" stroke="black" stroke-width="2.5"/>')
o.append(f'<text x="{M+W+35}" y="{Y(HT/2)}" font-size="20" font-family="DejaVu Sans" dominant-baseline="central">{HT}λ</text>')
SW,SH=M+W+110,Y(0)+70
svg=f'<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" width="{SW}" height="{SH}" viewBox="0 0 {SW} {SH}">\n<rect width="100%" height="100%" fill="white"/>\n'+'\n'.join(o)+'\n</svg>\n'
open('/home/ahmed/PycharmProjects/UCD_FA26_HW/EEC 116/Final Project/report/fig/floorplan.svg','w').write(svg); print(SW,SH)
