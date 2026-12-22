"""Hera's sprite poses. Coordinates are native art pixels."""
from math import sin, cos, pi
from PySide6.QtCore import Qt, QPoint
from PySide6.QtGui import QColor, QPainter, QPixmap, QPolygon, QTransform

INK='#292538'
SLATE='#65627c'
GREY='#999bb1'
MIST='#c6cada'
ICE='#e6e8f0'
WHITE='#fffcf6'
ROSE='#ec898d'
PINK='#ffc0b6'

def sprite(state,t,direction=1):
    img=QPixmap(64,44)
    img.fill(Qt.transparent)
    p=QPainter(img)
    p.setPen(Qt.NoPen)
    def box(x,y,w,h,c):
        p.fillRect(round(x),round(y),w,h,QColor(c))
    def disc(x,y,w,h,c):
        p.setBrush(QColor(c))
        p.drawEllipse(round(x),round(y),w,h)
    def poly(coords,c):
        p.setBrush(QColor(c))
        p.drawPolygon(QPolygon([QPoint(round(x),round(y)) for x,y in coords]))
    def face(x,y,closed=False,side=False):
        x,y=round(x),round(y)
        p.save()
        p.translate(x,y)
        for sign in [-1,1]:
            p.save()
            p.scale(sign,1)
            twitch=int(t%3.7<.14 and sign==1)
            poly([(3,-6),(9,-11+twitch),(11,-11+twitch),(11,-3),(8,0)],INK)
            poly([(4,-5),(9,-10+twitch),(10,-10+twitch),(10,-2)],MIST)
            poly([(5,-4),(9,-8+twitch),(9,-2)],ROSE)
            box(8,-6,1,3,PINK)
            p.restore()
        for j,w in enumerate([5,8,9,10,11,11,12,12,12,12,12,11,10,9,7,4]):
            box(-w,j-7,w*2,1,INK)
            if 0<j<15:
                box(1-w,j-7,w*2-2,1,[GREY,MIST,ICE,WHITE][min(3,j//4)])
        box(-4,-6,8,1,MIST)
        for sign in (-1,1):
            p.save()
            p.scale(sign,1)
            box(1,-6,2,3,GREY)
            box(1,-3,1,2,MIST)
            box(5,-5,2,2,GREY)
            box(5,-3,1,1,GREY)
            box(8,-3,2,1,MIST)
            box(9,2,2,1,GREY)
            box(8,3,2,1,MIST)
            box(8,5,5,1,SLATE)
            box(10,6,3,1,SLATE)
            p.restore()
        dx=2 if side else 0
        for sign in (-1,1):
            u=sign*5+dx
            if closed:
                box(u-2,2,4,1,INK)
                box(u-3,1,1,1,INK)
                box(u+2,1,1,1,INK)
            else:
                box(u-2,-1,4,6,INK)
                box(u-3,0,6,4,INK)
                box(u-2,0,4,4,'#a6b67e')
                box(u-2,3,4,1,'#d4da90')
                box(u-1+(sign-1)//2,0,3,3,'#151427')
                box(u-1,0,1,1,WHITE)
                box(u+1,2,1,1,'#fff3c4')
        box(dx-2,3,4,1,'#8e505c')
        box(dx-1,3,2,1,ROSE)
        box(dx-1,4,2,1,'#8e505c')
        box(dx-2,5,1,1,SLATE)
        box(dx+1,5,1,1,SLATE)
        p.restore()
    def limb(x,y,X,Y,w,shade):
        for border,c in [(1,INK),(0,shade)]:
            for i in range(10):
                z=i/9
                disc(x+(X-x)*z-w//2-border,y+(Y-y)*z-w//2-border,w+border*2,w+border*2,c)
    def paw(x,y,c=WHITE):
        box(x-3,y-3,7,3,INK)
        box(x-2,y-4,5,5,INK)
        box(x-2,y-3,5,3,c)
        box(x,y-1,1,1,MIST)
    def tail(points):
        for w in (6,4):
            for i,(x,y) in enumerate(points):
                col=INK if w==6 else (SLATE if i>len(points)-5 else [MIST,GREY][(i//4)%2])
                disc(x-w//2,y-w//2,w,w,col)
    def heart(x,y):
        for j,row in enumerate(('0110110','1221221','1222221','0122210','0012100','0001000')):
            for i,ch in enumerate(row):
                if ch!='0':box(x+i,y+j,1,1,'#972f56' if ch=='1' else '#ff6283')
        box(x+1,y+1,1,1,PINK)
    a=t*2*pi*1.48
    blink=t%3.1<.11 and t>.2
    if state in ('sit','love','happy'):
        bob=round(.6*sin(t*3))
        tail([(37+i*.85,38-2*sin(i/6)-i*i*.024+sin(t*3)*i/7) for i in range(19)])
        disc(20,22,24,20,INK)
        disc(21,23,22,18,MIST)
        disc(23,21,18,20,ICE)
        disc(25,23,14,14,WHITE)
        for x in (28,36):
            limb(x,31,x,38,5,ICE)
            paw(x,41)
        face(32,22+bob,blink or state!='sit')
        if state!='sit':
            heart(41,8-round(5*t)%7)
            if t>.45:heart(16,9-round(5*t-2)%7)
    elif state=='held':
        sway=round(2*sin(t*5))
        tail([(32+sway-i*.72,29+i*.42+2*sin(i*.22+t*4)) for i in range(20)])
        for i in (-1,1):
            limb(32+i*4,26,32+i*5+sway,38,5,MIST)
            paw(32+i*5+sway,41)
        disc(24,13,16,21,INK)
        disc(25,14,14,19,ICE)
        disc(28,18,8,14,WHITE)
        for i in (-1,1):
            limb(32+i*7,19,32+i*9+sway,26,5,ICE)
            paw(32+i*9+sway,29)
        face(32,12,blink)
    elif state=='sleep':
        disc(13,25,36,17,INK)
        disc(14,26,34,15,MIST)
        disc(17,30,30,11,ICE)
        face(39,33,True)
        tail([(17+i,33+5*sin(i*.117)) for i in range(23)])
        for i in range(2):
            x,y=47+i*5,17-round((t*4+i*6)%12)
            box(x,y,5,1,SLATE);box(x,y+4,5,1,SLATE)
            for j in range(3):box(x+3-j,y+j+1,1,1,SLATE)
    else:
        air=state=='air'
        eating=state=='eat'
        landing=state=='land'
        moving=state in ('walk','chase','follow')
        z=29+(4 if landing else 0)+(round(sin(2*a)) if moving else 0)
        if air:z=23
        tail([(22-14*sin(i*.072),z-1-i*.73+3*sin(t*4+i*.18)) for i in range(27)])
        legs=[]
        for far in (1,0):
            for front in (0,1):
                x=22+front*18+far*3-2
                phase=a+far*pi+front*1.32
                u=(phase/(2*pi))%1
                stride=5-10*u/.6 if u<.6 else -5*cos(pi*(u-.6)/.4)
                X=x+(round(stride) if moving else 0)
                Y=41-(round(4*max(0,sin(pi*(u-.6)/.4))) if moving and u>.6 else 0)
                if air:
                    X=x+(1 if front else -1)*(6 if t<.22 else 2)
                    Y=33+far*2+min(4,int(t*11))
                if landing:X+=3 if front else -3
                legs.append((x,X,Y,far))
        def feet(parts):
            for x,X,Y,far in parts:
                limb(x,z,X,Y-3,5,MIST if far else ICE)
                paw(X+1,Y,MIST if far else WHITE)
        feet(legs[:2])
        disc(15,z-8,32,16,INK)
        disc(16,z-7,30,14,MIST)
        disc(17,z-4,28,11,ICE)
        disc(20,z,24,7,WHITE)
        for x in (22,28,34):
            box(x,z-6,3,3,GREY);box(x+1,z-3,1,2,MIST)
        feet(legs[2:])
        if eating:
            z=31+round(2*sin(10*t))
        face(44,z if eating else z-6,blink or eating or landing,True)
        if eating:
            box(39,38,19,4,INK)
            box(38,37,21,2,INK)
            box(39,37,19,2,'#ffaf83')
            box(40,39,17,2,'#d74e65')
            for i in range(max(0,6-int(t*2))):
                disc(41+i*3,35-i%2,3,3,'#ab592e')
        if landing:
            for x in (9,50):box(x,39-round(t*10),3,1,MIST)
    p.end()
    return img if direction>0 else img.transformed(QTransform().scale(-1,1))

