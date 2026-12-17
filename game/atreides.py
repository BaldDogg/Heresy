"""Leto II. Pixel layers, attack effects and directed Arrakis finales."""
from functools import lru_cache
from math import sin, cos, pi
from settings import G, pg, surf, poly, line, dot, diamond, middle, WHITE, GOLD, INK

SPICE = "#62ddff"
SHADE = "#371e33"


@lru_cache(maxsize=4)
def portrait(blink, voice):
    # Local grid from the crown of the hair to the tapered chin.
    p = surf(48, 62)
    for x, d in ((6, -1), (41, 1)):
        for w, c in ((6, SHADE), (5, "#bb6e55"), (4, "#eb9e72"), (2, "#aa544c")):
            pg.draw.ellipse(p, c, (x-w//2-2+(d+1), 27+6-w, w+2, 4+2*w))
        line(p, "#ffcb91", (x+2*d, 29), (x+2*d, 34))
    poly(p, SHADE, (4,22),(8,9),(20,4),(36,7),(43,20),(41,38),
         (36,49),(30,58),(26,60),(20,60),(15,57),(9,48),(6,37))
    poly(p,"#c47759",(5,23),(8,10),(33,6),(42,17),(40,37),(34,50),
         (29,57),(25,59),(20,59),(15,56),(10,48),(7,37))
    poly(p,"#f1ae7c",(7,18),(15,10),(37,10),(41,19),(38,36),(34,47),
         (29,55),(26,57),(20,57),(16,54),(12,47),(8,37))
    poly(p,"#ffd098",(8,21),(11,12),(32,9),(37,17),(35,22),(24,26),(16,23))
    poly(p,"#ffdda6",(10,20),(12,15),(24,12),(30,13),(22,15),(16,20))
    poly(p,"#d88661",(37,13),(41,21),(39,36),(35,41),(34,35),(36,28))
    for d in (-1,1):
        def pt(i,j):
            return 24+d*i,j
        poly(p, "#fbc28d",pt(6,33),pt(14,32),pt(13,37),pt(6,44),pt(3,40))
        poly(p, "#dd865f",pt(14,37),pt(11,45),pt(7,46),pt(10,40))
        poly(p, "#b86851",pt(2,27),pt(6,24),pt(14,24),pt(14,28),pt(6,30),pt(3,33))
        poly(p, "#714031",pt(3,26),pt(6,23),pt(11,22),pt(15,24),pt(11,24),pt(4,26))
        line(p,"#a0673c",pt(5,24),pt(11,22))
        poly(p,"#da8062",pt(4,30),pt(13,30),pt(10,34),pt(6,33))
        line(p,"#ffdcac",pt(6,34),pt(11,33))
        line(p,SHADE,pt(5,29),pt(13,28),2)
        if not blink:
            poly(p,"#291f54",pt(4,30),pt(7,27),pt(12,27),pt(14,29),pt(10,32),pt(6,31))
            line(p,"#2679e7",pt(5,30),pt(12,29),2)
            dot(p,SPICE,*pt(8,30),2)
            dot(p,"#102d73",*pt(8,29))
            p.set_at((24+d*8-1,28),WHITE)
    poly(p,"#ffe0ac",(23,27),(25,30),(26,38),(24,41),(21,39))
    poly(p,"#d4845f",(26,29),(28,37),(27,40),(25,41),(26,38))
    line(p,"#ea9a6d",(21,32),(20,40))
    line(p,"#9f4e3e",(20,40),(24,42))
    line(p,"#a15a4b",(24,42),(28,40))
    line(p,"#fff2c0",(23,39),(25,39))
    poly(p,"#cc6857",(17,46),(22,45),(24,46),(26,45),(30,46),(26,49),(21,49))
    poly(p,"#752f38",(17,46),(25,47),(31,45),(28,47),(24,48))
    if voice:
        pg.draw.ellipse(p, SHADE, (19,45,11,7))
        line(p, WHITE, (21,46),(27,46))
    else:
        line(p,"#ffac80",(21,48),(26,48))
        line(p,"#c87a60",(21,50),(26,50))
    line(p,"#ffd099",(20,54),(26,54),2)
    # Closely cropped sides and a short fringe combed across the forehead.
    poly(p,"#472933",(4,29),(3,15),(7,8),(14,3),(25,1),(34,3),(41,9),(43,17),
         (41,29),(39,18),(34,11),(22,13),(17,12),(10,16),(7,20),(6,29))
    poly(p,"#83522f",(5,23),(5,14),(12,6),(23,2),(34,4),(40,9),(42,16),
         (41,22),(37,13),(34,10),(25,12),(28,10),(14,13),(8,17))
    for i in range(10):
        x = 5+3*i
        line(p,("#ae773e","#cf9452","#996134")[i%3],(x,16-i//2-(i%3)),(x+6,8-3*sin(i/3)))
    line(p, "#edb96a", (9,10),(19,4),2)
    line(p, "#c8894d", (35,6),(40,12))
    return p


def hood(s, x, y, blink, voice):
    for i in range(-10,11):
        a = i * .169
        tip = 53 - 6*(i%2) - abs(i)*.36
        u,v = x+tip*sin(a), y-tip*cos(a)
        line(s,SHADE,(x+33*sin(a),y-33*cos(a)),(u,v),3)
        line(s, GOLD,(x+33*sin(a),y-33*cos(a)),(u,v))
        dot(s, WHITE, u,v,1)
    for r,c in ((39,INK),(37,"#ae6650"),(36,"#f8b86b"),(34,"#ffe7a4"),(32,"#b25640"),
                (30,"#fa8852"),(28,"#bc4837"),(26,"#702638"),(23,"#34182e")):
        pg.draw.ellipse(s,c,(x-r,y-r-4,2*r,2*r+9))
        poly(s,c,(x-r+1,y+10),(x,y+r+18),(x+r-1,y+10))
    for d in (-1,1):
        for i in range(10):
            a = .35+i*.208
            line(s,"#ef9b57",(x+d*31*sin(a),y-33*cos(a)),(x+d*36*sin(a),y-39*cos(a)))
        line(s,WHITE,(x+d*27,y+30),(x,y+55))
    middle(s,portrait(blink,voice),x,y-1)
    diamond(s,SHADE,x,y+44,6,9)
    diamond(s,SPICE,x,y+44,3,6)
    dot(s,WHITE,x-1,y+42)


def coil(s, x, y, r):
    # Overlapping keratin rings with a warm reflected light on the underside.
    x,y,r = round(x),round(y),round(r)
    for a,b,w,h,c in (
        (-.83,-1,1.66,2,INK),(-.78,-.95,1.58,1.90,"#754034"),
        (-.77,-.88,1.48,1.72,"#412432"),(-.70,-.92,1.42,1.50,"#985540"),
        (-.6,-.93,1.25,1.21,"#bc7952"),(-.49,-.91,1,.62,"#e8a769"),
        (-.33,-.86,.52,.21,"#ffe09b")):
        pg.draw.ellipse(s,c,(x+round(a*r),y+round(b*r),max(1,round(w*r)),max(1,round(h*r))))
    for i in range(5):
        d = (i-2)*.22
        line(s,"#653039",(x-r*.72,y+r*d),(x-r*.53,y+r*(d-.11)))


@lru_cache(maxsize=88)
def frame(phase, walk, pose):
    s = surf(252,180)
    a = phase*pi/12
    hit = pose in ("hit","strike")
    wind = pose in ("warn","wind")
    x = 137 + round(3*sin(a)) + (10 if hit else -6 if wind else 0)
    y = 56 + round(3*cos(a)) + (4 if hit else -2 if wind else 0)
    for i in range(17):
        q = i/16
        u = 162 + 69*sin(pi*q) - 65*q
        v = 155 - 43*q + 3*sin(a-6*q)
        coil(s,u,v,3+31*q)
    for i in range(15):
        q = i/14
        u = 141-111*sin(pi*q)+4*sin(a-5*q)
        v = 116 + 13*q + (6 if walk else 3)*cos(a-q*8)
        coil(s,u,v,24+10*q)
    # Interlocking chevrons expand independently as the head rises.
    for i in range(5):
        u = round(139+(x-139)*i/4)
        v = round(136-i*12+(y-56)*i/4)
        r = 34+2*i
        for offset,c in ((0,INK),(3,"#6b3b38"),(7,"#b37151"),(12,"#e4a775"),(16,"#ffe0a0")):
            k = v-offset
            poly(s,c,(u-r,k-16),(u-r+4,k+7),(u-16,k+23),(u,k+27),(u+16,k+23),
                 (u+r-4,k+7),(u+r,k-16),(u,k-28))
        for d in (-1,1):
            line(s,"#fff0c1",(u+d*(r-8),v-4),(u+d*15,v+7),2)
            line(s,"#a9654c",(u+d*7,v+13),(u+d*3,v+16))
    hood(s,x,y,phase==17,pose=="hit")
    for d in (-1,1):
        lift = 1 if hit and d>0 else .60 if wind else .1+.07*sin(a+d)
        shoulder = (x+34*d,y+31)
        elbow = (x+(46+12*lift)*d,y+56-24*lift)
        palm = (x+(45+38*lift)*d,y+82-63*lift)
        for w,c in ((16,INK),(13,"#965746"),(10,"#d89367"),(6,"#ffda96"),(2,WHITE)):
            line(s,c,shoulder,elbow,w)
            dot(s,c,*shoulder,w//2+2)
            line(s,c,elbow,palm,max(1,w-4))
            dot(s,c,*elbow,max(1,w//2-1))
        dot(s,"#c28560",*palm,6)
        for i in range(-2,3):
            u,v = palm
            line(s,INK,(u+i*2,v),(u+i*3+d*4*lift,v+10-abs(i)*2),3)
            line(s,WHITE,(u+i*2,v-2),(u+i*3+d*4*lift,v+9-abs(i)*2),2)
        if wind or hit:
            diamond(s,SPICE,*palm,7,10)
            diamond(s,WHITE,*palm,3,6)
    return s


def draw_leto(s,x,y,t,z,face,walk,pose,hurt):
    img = frame(int(t*(24 if walk else 12))%24,walk,pose)
    if hurt:
        img = img.copy()
        img.fill((130,60,55,0),special_flags=pg.BLEND_RGBA_ADD)
    if face < 0:
        img = pg.transform.flip(img,True,False)
    k = .8*z
    middle(s,pg.transform.scale_by(img,k),x-11*k*face,y-10*k)


def impact(s,mode,origin,face,x,r,t):
    if mode == "near":
        for i in range(13):
            q = i/12
            coil(s,origin+face*(30+q*93),G-14-q*q*58+sin(t*19+q*4)*6,18-14*q)
        pg.draw.arc(s,WHITE,(x-r,G-109,2*r,125),-1.6 if face>0 else pi,0 if face>0 else 4.7,3)
    elif mode == "voice":
        for i in range(8):
            q = (i/8+t*2)%1
            u = origin+(x-origin)*q
            pg.draw.ellipse(s,SPICE if i%2 else WHITE,(u-26*q,G-92-54*q,52*q+2,44+96*q),2)
        for i in range(3):
            pg.draw.circle(s,GOLD,(round(x),G-60),int(r*(.5+.25*i)),2)
    else:
        for i in range(15):
            u = x+r*(i-7)/8
            h = (194 if mode=="choir" else 58)+sin(i*4+t*19)*33
            poly(s,"#c26229",(u-9,G),(u,G-h),(u+8,G))
            line(s,GOLD,(u,G),(u,G-h),5)
            line(s,WHITE,(u,G),(u,G-h),2)
            diamond(s,SPICE,u,G-h-8,3,7)


def bridge(s, t, fall):
    for x in range(-10,641,58):
        h = 122 + (x*29)%65
        poly(s,"#592639",(x-16,260),(x-10,h),(x,h-17),(x+10,h),(x+16,260))
        for y in range(h+10,230,14):
            line(s,"#e99459",(x-5,y),(x+4,y))
    for x in range(0,640,32):
        if 352 <= x < 544:
            offset = fall*(130+45*sin(x*2))
        else:
            offset = 0
        y = 247+offset
        poly(s,INK,(x,y),(x+32,y),(x+24,y+31),(x+7,y+24))
        line(s,"#a06158",(x,y+5),(x+30,y+5),7)
        line(s,GOLD,(x,y),(x+31,y),2)
        diamond(s,GOLD,x+15,y+13,5,4)
        if x%128==0 and not offset:
            poly(s,INK,(x,y),(x+26,y),(x+19,312),(x-2,312))
    for y in range(274,312):
        line(s,("#13556c","#1e6980","#104565")[(y//7)%3],(0,y),(640,y))
    for i in range(99):
        x = (97*i + t*40*sin(i))%650
        y = 274 + i*11%38
        line(s,SPICE if i%4 else WHITE,(x,y),(x+5+11*sin(i),y))


def finale(s,winner,victim,j,t):
    from cinema import actor, tint, sparks, smooth, COLORS
    duel = {winner,victim}
    fall = smooth((j-210)/36)
    cast = smooth((j-130)/80)
    enter = smooth((j-90)/44)
    tint(s,"#210b2f",116)
    for r,c in ((76,"#ad4939"),(69,"#ee783d"),(64,"#ffbd57"),(53,"#ffe69c")):
        dot(s,c,321,121,r)
    for i in range(18):
        a = i*pi/9+t*.12
        line(s,GOLD,(321+77*cos(a),121+77*sin(a)),(321+100*cos(a),121+100*sin(a)))
    x = 56+114*enter
    y = 178+5*sin(t*4)
    pose = "wind" if j<195 else "strike"
    if "emperor" in duel:
        bridge(s,t,fall)
        for i in range(5):
            u = 448+(i-2)*42*(1-cast)
            line(s,SPICE if i%2 else WHITE,(x,147),(u,246),1+i%2)
        actor(s,winner,x,y,t,1.38,1,pose)
        actor(s,victim,447,182+180*fall,t,1.26,-1,"rest")
        if fall:
            for i in range(54):
                u = 451 + (i*37%200-100)*fall
                h = 273 - sin(fall*pi*.8)*(i*53%117)
                diamond(s,WHITE if i%3==0 else SPICE,u,h,2,7)
    elif "worm" in duel:
        # The victor calls the sand inward, or bursts up under the cart.
        if winner == "leto":
            actor(s,winner,x,y+14,t,1.69,1,pose)
            actor(s,victim,452,163+213*fall,t,1.44,-1,"strike")
            for i in range(6):
                a = (t*1.35+i/6)%1
                pg.draw.ellipse(s,GOLD,(x+290*a-26*a,147-70*a,52*a+2,20+158*a),2)
        else:
            actor(s,victim,405,201-66*cast+120*fall,t,1.46*(1-fall),-1,"rest")
            actor(s,winner,100+302*cast,258-80*cast-40*fall,t,1.02+cast,1,pose)
        for i in range(15):
            h = 267 - i*6*cast
            w = 151 - i*6 + sin(i+t*10)*10
            pg.draw.arc(s,WHITE if i%3==0 else GOLD,(424-w,h,2*w,27),pi,6.27,2)
            for k in range(7):
                a = t*9+k*2.39+i*.2
                dot(s,GOLD,424+w*cos(a),h+17*sin(a),2)
    else:
        # Multiple possible futures collapse onto a single path.
        for i in (-1,1):
            u = 445+i*144*(1-cast)
            line(s,GOLD,(x,147),(u,258),2)
            if j<197:
                actor(s,victim,u,206-44*(1-cast),t,.78,-1,"rest")
        if j<197:
            tint(s,"#270b34",124)
        actor(s,victim,445,191,t,1.36*(1-fall),-1,"rest")
        actor(s,winner,x,y+10,t,1.6,1,pose)
        for i in range(12):
            u = 445+(i-5.5)*(26-25*cast+13*fall)
            line(s,WHITE if i%2 else GOLD,(u,265),(u,265-216*cast),2)
    if j >= 210:
        sparks(s,432,185,(j-210)/48,110,COLORS[winner],1)
        tint(s,WHITE,209*(1-smooth((j-210)/10)))
