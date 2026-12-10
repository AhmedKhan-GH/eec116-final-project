"""Clock wires on the core floorplan (vector).  Geometry from make_core.py: metal6 rows at y0+135..143 (y0 = 0, 186, 930),
metal5 spine at x 1505..1513 from y 46 to 1073, flip-flop CLK pins at (x0+3, y0+117), clock driver at (1360, 0) 80x93."""
P=170; NB=8; CX=1360; W=1530; HT=1116; M=60
REG='#ffe2c2'; DRV='#f0dc78'; OTH='#f2f2f2'; M6='#c0392b'; M5='#1f6fd1'
o=[]; Y=lambda y: 40+(HT-y)
def rect(x,y,w,h,fill,stroke='#999',sw=1.5): o.append(f'<rect x="{M+x}" y="{Y(y+h)}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
def text(x,y,s,fs=18,col='black',bold=False,anchor='middle',bg=False):
    if bg:
        tw=len(s)*fs*0.6; o.append(f'<rect x="{M+x-tw/2-4}" y="{Y(y)-fs*0.75}" width="{tw+8}" height="{fs*1.5}" fill="white" fill-opacity="0.9"/>')
    o.append(f'<text x="{M+x}" y="{Y(y)}" font-size="{fs}" font-family="DejaVu Sans"{" font-weight=\"bold\"" if bold else ""} fill="{col}" text-anchor="{anchor}" dominant-baseline="central">{s}</text>')
# other logic, faded
for y,h in ((744,186),(558,186),(465,93),(372,93)): rect(0,y,CX,h,OTH)
rect(CX,744,170,186,OTH); rect(CX,372,170,186,OTH)
# registers
for b in range(NB):
    for y0 in (930,186,0): rect(P*b,y0,P,186,REG)
rect(CX,930,170,186,REG); rect(CX,186,170,186,REG)
rect(CX,0,80,93,DRV,'black',2)
# metal6 rows and metal5 spine (drawn 8 lambda wide)
for y0 in (0,186,930): o.append(f'<rect x="{M}" y="{Y(y0+143)}" width="{W}" height="8" fill="{M6}"/>')
o.append(f'<rect x="{M+1505}" y="{Y(1073)}" width="8" height="{1073-46}" fill="{M5}"/>')
for y0 in (0,186,930): text(4*P,y0+168,'metal6, 1530λ × 8λ',28,M6,True,bg=True)
o.append(f'<text x="{M+1530+30}" y="{Y(560)}" font-size="28" font-family="DejaVu Sans" font-weight="bold" fill="{M5}" text-anchor="middle" transform="rotate(-90 {M+1530+30} {Y(560)})">metal5, 1000λ × 8λ</text>')
# legend-free key line under the plan
o.append(f'<rect x="{M}" y="{Y(HT)}" width="{W}" height="{HT}" fill="none" stroke="black" stroke-width="2"/>')
SW,SH=M+W+70,Y(0)+20
svg=f'<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" width="{SW}" height="{SH}" viewBox="0 0 {SW} {SH}">\n<rect width="100%" height="100%" fill="white"/>\n'+'\n'.join(o)+'\n</svg>\n'
open('/home/ahmed/PycharmProjects/UCD_FA26_HW/EEC 116/Final Project/report/fig/clk_wires.svg','w').write(svg); print(SW,SH)
