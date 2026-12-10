from PIL import Image, ImageDraw, ImageFont
Z=0.75; M=90; P=170; NB=8; CX=1360; W=1530; HT=1116
FB=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',15)
FS=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',12)
FN=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',13)
img=Image.new('RGB',(int(W*Z)+2*M+20,int(HT*Z)+100),'white'); d=ImageDraw.Draw(img)
X=lambda x:M+x*Z; Y=lambda y:40+(HT-y)*Z
REG=(255,205,150); ADD=(150,195,240); MUX=(170,225,150); AND=(205,205,240); NOR=(240,170,200); DRV=(240,220,120); INV=(170,225,225)
def box(x,y,w,h,col,lab,font=FB,rot=False):
    d.rectangle([X(x),Y(y+h),X(x+w),Y(y)],fill=col,outline='black',width=2)
    if not lab: return
    cx,cy=X(x+w/2),Y(y+h/2)
    if rot:
        tw=int(d.textlength(lab,font=font))+4; t=Image.new('RGBA',(tw,18),(0,0,0,0)); ImageDraw.Draw(t).text((2,1),lab,fill='black',font=font)
        t=t.rotate(90,expand=True); img.paste(t,(int(cx-t.width/2),int(cy-t.height/2)),t)
    else:
        lines=lab.split('\n'); 
        for k,l in enumerate(lines):
            tw=d.textlength(l,font=font); d.text((cx-tw/2,cy-9*len(lines)+18*k),l,fill='black',font=font)
d.rectangle([X(0),Y(HT),X(W),Y(0)],outline='black',width=2)
for b in range(NB):
    x=P*b
    box(x,930,P,186,REG,'Input reg'); box(x,744,P,186,ADD,'Subtractor'); box(x,558,P,186,ADD,'Adder')
    box(x,465,130,93,MUX,'Mux')
    box(x,372,70,93,AND,'AND'); box(x+70,372,70,93,AND,'AND')
    box(x,186,P,186,REG,'Max reg'); box(x,0,P,186,REG,'Acc reg')
    tw=d.textlength(f'Bit {b}',font=FN); d.text((X(x+P/2)-tw/2,12),f'Bit {b}',fill='black',font=FN)
box(CX,930,170,186,REG,'Clear reg'); box(CX,744,170,186,ADD,'Subtractor')
FT=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',10)
for k,lab in enumerate(('Mux select','Clear driver','Clear driver')): box(CX+40*k,465,40,93,DRV,lab,FT,True)
box(CX-20,372,190,93,NOR,'NOR8'); box(CX,186,170,186,REG,'Zero reg'); box(CX,0,80,93,DRV,'Clock\ndriver',FS)
d.line([X(0),Y(0)+20,X(W),Y(0)+20],fill='black',width=2); t=f'{W}λ'; d.text((X(W/2)-d.textlength(t,font=FN)/2,Y(0)+26),t,fill='black',font=FN)
d.line([X(W)+20,Y(HT),X(W)+20,Y(0)],fill='black',width=2); d.text((X(W)+26,Y(HT/2)-8),f'{HT}λ',fill='black',font=FN)
img.save('/home/ahmed/PycharmProjects/UCD_FA26_HW/EEC 116/Final Project/report/fig/floorplan.png'); print(img.size)
