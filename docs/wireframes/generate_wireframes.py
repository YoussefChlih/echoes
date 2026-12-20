from PIL import Image, ImageDraw, ImageFont
import os, math

OUT = os.path.dirname(__file__)
W,H = 390,844  # phone canvas
BG = (20,18,16)
PANEL = (34,30,27)
PANEL2 = (45,39,35)
AMBER = (214,160,74)
AMBER_DIM = (140,104,52)
TEXT = (235,225,210)
MUTED = (170,158,140)
LINE = (74,64,56)
BLUE = (86,156,214)
RED = (196,92,76)
GREEN = (120,170,110)
PAPER = (58,52,46)

def font(size, bold=False):
    # Windows common fonts
    for name in ["segoeuib.ttf","seguisb.ttf","arialbd.ttf","segoeui.ttf","arial.ttf"]:
        for p in [os.path.join(os.environ.get('WINDIR','C:/Windows'), 'Fonts', name)]:
            if os.path.exists(p):
                try:
                    return ImageFont.truetype(p, size)
                except Exception:
                    pass
    return ImageFont.load_default()

F_T = font(30, True)
F_H = font(22, True)
F_M = font(17, True)
F_S = font(14)
F_XS = font(12)

def phone(title, subtitle=None):
    img = Image.new('RGB',(W,H),BG)
    d = ImageDraw.Draw(img)
    # status bar
    d.rectangle([0,0,W,44], fill=(16,14,12))
    d.text((20,12), '9:41', fill=MUTED, font=F_XS)
    d.text((W-72,12), 'LTE  ▮▮▮', fill=MUTED, font=F_XS)
    # header
    d.text((24,58), title, fill=AMBER, font=F_T)
    if subtitle:
        d.text((24,94), subtitle, fill=MUTED, font=F_S)
    # bottom nav bar
    d.rectangle([0,H-84,W,H], fill=(16,14,12))
    return img,d

def nav(d, active):
    items = ['Inbox','Map','Archive','Settings']
    x0=0
    bw=W//4
    for i,it in enumerate(items):
        color = AMBER if it==active else MUTED
        cx=x0+i*bw+bw//2
        d.text((cx-22,H-56), it, fill=color, font=F_XS)
        if it==active:
            d.rectangle([cx-20,H-20,cx+20,H-16], fill=AMBER)
    d.line([0,H-84,W,H-84], fill=LINE)

def rounded(d, xy, r, fill, outline=None, width=1):
    d.rounded_rectangle(xy, radius=r, fill=fill, outline=outline, width=width)

def wrap_text(d, text, font, max_w):
    words=text.split()
    lines=[]; cur=''
    for w in words:
        t=(cur+' '+w).strip()
        if d.textlength(t,font=font)<=max_w:
            cur=t
        else:
            if cur: lines.append(cur)
            cur=w
    if cur: lines.append(cur)
    return lines

def screen_inbox():
    img,d = phone('Echoes', 'One memory arrives each day. Act I · Pilot City')
    nav(d,'Inbox')
    y=132
    echoes=[
        ('NEW','Echo 15 · The Broken Clock','Mara, 1998  ·  0.4 km away','"If you hear this, you made it to the tower..."',True),
        ('LOCKED','Echo 16 · After the Rain','Arrives tomorrow','Unlocks in 14:22:08',False),
        ('READ','Echo 14 · Cinema Lights','Visited · Token collected','"We promised we would come back."',False),
        ('READ','Echo 13 · Bridge Steps','Unlocked by deduction','"The river keeps what we forget."',False),
    ]
    for tag,title,meta,body,is_new in echoes:
        h=112
        fill=PANEL2 if is_new else PANEL
        outline=AMBER if is_new else LINE
        rounded(d,[20,y,W-20,y+h],14,fill=fill,outline=outline,width=2 if is_new else 1)
        tag_color=AMBER if tag=='NEW' else (MUTED if tag!='LOCKED' else (120,110,100))
        d.text((36,y+14), tag, fill=tag_color, font=F_XS)
        d.text((92,y+12), title, fill=TEXT if tag!='LOCKED' else MUTED, font=F_M)
        d.text((36,y+40), meta, fill=AMBER_DIM if is_new else MUTED, font=F_XS)
        d.text((36,y+64), body, fill=TEXT if tag!='LOCKED' else (130,120,110), font=F_S)
        if tag=='LOCKED':
            d.text((W-54,y+14), '🔒', fill=MUTED, font=F_S)
        if is_new:
            d.rectangle([W-40,y+18,W-28,y+30], fill=AMBER)
        y+=126
    rounded(d,[20,H-160,W-20,H-100],12,fill=(40,34,30),outline=LINE)
    d.text((36,H-144), 'Free Act I: 15/15 available · Full story locked', fill=MUTED, font=F_XS)
    img.save(os.path.join(OUT,'01_inbox.png'))

def draw_map_bg(d, x0,y0,x1,y1):
    # watercolor-ish blocks
    d.rectangle([x0,y0,x1,y1], fill=(44,58,52))
    for box,clr in [([x0+10,y0+20,x0+150,y0+140],(74,88,72)),([x0+170,y0+30,x0+340,y0+120],(86,78,66)),([x0+20,y0+170,x0+180,y0+290],(70,82,78)),([x0+200,y0+150,x0+340,y0+320],(92,82,68)),([x0+30,y0+320,x0+220,y0+430],(78,72,62)),([x0+230,y0+340,x0+340,y0+430],(66,76,70))]:
        rounded(d,box,18,fill=clr)
    # river/roads
    d.line([x0+40,y0+260,x0+330,y0+210], fill=(104,124,136), width=10)
    d.line([x0+80,y0+20,x0+120,y0+430], fill=(210,198,176), width=4)
    d.line([x0+20,y0+150,x0+350,y0+150], fill=(210,198,176), width=4)
    d.line([x0+20,y0+330,x0+350,y0+300], fill=(210,198,176), width=3)

def screen_map():
    img,d = phone('Map', 'Pilot City · District: Old Quarter')
    nav(d,'Map')
    x0,y0,x1,y1=20,126,W-20,H-180
    rounded(d,[x0,y0,x1,y1],18,fill=(44,58,52),outline=LINE)
    draw_map_bg(d,x0,y0,x1,y1)
    # route and pins
    pts=[(90,560),(150,470),(210,380),(265,290)]
    d.line(pts, fill=AMBER, width=4)
    for i,(px,py) in enumerate(pts[:-1]):
        d.ellipse([px-10,py-10,px+10,py+10], fill=PANEL, outline=AMBER, width=2)
        d.text((px-4,py-7), str(12+i), fill=AMBER, font=F_XS)
    tx,ty=pts[-1]
    d.ellipse([tx-18,ty-18,tx+18,ty+18], fill=AMBER)
    d.ellipse([tx-8,ty-8,tx+8,ty+8], fill=BG)
    d.text((tx-5,ty-9), '15', fill=AMBER, font=F_XS)
    # player
    px,py=120,520
    d.ellipse([px-12,py-12,px+12,py+12], fill=(40,70,100), outline=BLUE, width=3)
    d.ellipse([px-4,py-4,px+4,py+4], fill=BLUE)
    # card
    rounded(d,[20,H-170,W-20,H-96],14,fill=PANEL2,outline=AMBER,width=2)
    d.text((36,H-154), "Today's Echo: The Broken Clock", fill=TEXT, font=F_M)
    d.text((36,H-130), '0.4 km away · GPS < 40m to unlock full memory', fill=MUTED, font=F_XS)
    d.text((W-110,H-150), 'Navigate', fill=AMBER, font=F_S)
    img.save(os.path.join(OUT,'02_map.png'))

def screen_ar():
    img,d = phone('Memory Reveal', 'Echo 15 · The Broken Clock')
    # custom bottom area
    d.rectangle([0,H-84,W,H], fill=(16,14,12))
    d.text((24,H-56), 'Align overlay with the clock tower', fill=MUTED, font=F_XS)
    # camera background
    x0,y0,x1,y1=0,126,W,H-150
    d.rectangle([x0,y0,x1,y1], fill=(78,88,96))
    # fake city/camera scene
    d.rectangle([0,430,W,H-150], fill=(92,92,86))
    d.rectangle([30,250,140,430], fill=(110,112,116), outline=(130,132,136))
    for r in range(4):
        for c in range(2):
            d.rectangle([45+c*35,270+r*35,70+c*35,292+r*35], fill=(150,170,190))
    d.polygon([(220,430),(300,220),(380,430)], fill=(120,122,126))
    d.rectangle([286,250,314,320], fill=(150,160,170)) # clock tower
    d.ellipse([288,228,312,252], fill=(230,220,190), outline=(80,70,60))
    d.line([300,240,300,232], fill=(60,50,40), width=2)
    d.line([300,240,306,244], fill=(60,50,40), width=2)
    # sepia memory overlay
    overlay = Image.new('RGBA',(W,H),(0,0,0,0))
    od = ImageDraw.Draw(overlay)
    od.rectangle([0,126,W,H-150], fill=(120,90,50,55))
    # ghost figures
    od.ellipse([150,340,185,375], fill=(235,220,190,90))
    od.rectangle([155,375,180,430], fill=(235,220,190,75))
    od.ellipse([195,345,225,375], fill=(235,220,190,80))
    od.rectangle([198,375,222,430], fill=(235,220,190,65))
    od.text((52,150), '1998 MEMORY OVERLAY', fill=(255,226,170,200), font=F_S)
    od.rectangle([20,180,W-20,235], fill=(30,24,18,150))
    od.text((34,192), '"I waited by the clock until the lights went out."', fill=(245,230,205,230), font=F_XS)
    img = Image.alpha_composite(img.convert('RGBA'), overlay).convert('RGB')
    d = ImageDraw.Draw(img)
    # scan corners
    for sx,sy,dx,dy in [(24,150,54,150),(24,150,24,180),(W-24,150,W-54,150),(W-24,150,W-24,180),(24,H-174,54,H-174),(24,H-174,24,H-204),(W-24,H-174,W-54,H-174),(W-24,H-174,W-24,H-204)]:
        d.line([sx,sy,dx,dy], fill=AMBER, width=3)
    rounded(d,[20,H-140,W-20,H-94],14,fill=(30,24,18),outline=AMBER,width=2)
    d.text((36,H-126), 'Token collected · Full memory unlocked', fill=AMBER, font=F_S)
    img.save(os.path.join(OUT,'03_ar_reveal.png'))

def screen_echo_response():
    img,d = phone('Echo 15', 'The Broken Clock · Full memory')
    nav(d,'Inbox')
    rounded(d,[20,132,W-20,360],16,fill=PANEL,outline=LINE)
    d.text((36,148), 'MARA · OCT 12, 1998', fill=AMBER_DIM, font=F_XS)
    body = '"If you hear this, you made it to the tower. I waited until the lights went out. I needed you to see what they did to this place. Don\'t answer if it\'s not safe."'
    y=176
    for line in wrap_text(d, body, F_S, W-80):
        d.text((36,y), line, fill=TEXT, font=F_S); y+=22
    d.text((36,322), 'Voice note · 0:42', fill=MUTED, font=F_XS)
    rounded(d,[150,316,220,338],10,fill=PANEL2,outline=LINE)
    d.text((170,320), 'Play', fill=AMBER, font=F_XS)

    d.text((24,384), 'How do you respond?', fill=AMBER, font=F_H)
    opts=[
        ('Comfort','"I hear you. You weren\'t alone there."', (62,74,66)),
        ('Confront','"Who were they? Tell me what happened."', (74,58,54)),
        ('Silence','Keep the message. Say nothing.', (60,58,70)),
    ]
    y=424
    for label,txt,clr in opts:
        rounded(d,[20,y,W-20,y+86],14,fill=clr,outline=LINE)
        d.text((36,y+14), label, fill=AMBER, font=F_M)
        for i,line in enumerate(wrap_text(d,txt,F_S,W-80)):
            d.text((36,y+42+i*20), line, fill=TEXT, font=F_S)
        y+=98
    img.save(os.path.join(OUT,'04_echo_response.png'))

def screen_archive():
    img,d = phone('Archive', 'Tokens 14/60 · Secret ending locked')
    nav(d,'Archive')
    # timeline
    d.line([54,140,54,H-120], fill=LINE, width=2)
    entries=[
        ('Act I · Old Quarter','Echo 15 unlocked','Token collected',AMBER,True),
        ('Act I · Old Quarter','Echo 14 unlocked','Token collected',AMBER,True),
        ('Act I · Riverwalk','Echo 13 unlocked','Deduction path',BLUE,False),
        ('Act I · Riverwalk','Echo 12 unlocked','Token collected',AMBER,True),
    ]
    y=150
    for act,title,meta,color,token in entries:
        d.ellipse([44,y+8,64,y+28], fill=color)
        rounded(d,[80,y,W-20,y+84],12,fill=PANEL,outline=LINE)
        d.text((96,y+12), act, fill=MUTED, font=F_XS)
        d.text((96,y+32), title, fill=TEXT, font=F_M)
        d.text((96,y+58), meta, fill=color, font=F_XS)
        if token:
            d.text((W-56,y+30), '◉', fill=AMBER, font=F_H)
        y+=98
    rounded(d,[20,H-170,W-20,H-96],14,fill=PANEL2,outline=AMBER,width=2)
    d.text((36,H-154), 'Deduction Mode', fill=AMBER, font=F_M)
    d.text((36,H-130), 'Can\'t travel? Match fragments to unlock standard memory.', fill=MUTED, font=F_XS)
    img.save(os.path.join(OUT,'05_archive.png'))

def screen_paywall():
    img,d = phone('Unlock the Story', 'Echo 15/15 completed in Act I')
    # no normal nav focus
    d.rectangle([0,H-84,W,H], fill=(16,14,12))
    rounded(d,[20,132,W-20,360],18,fill=PANEL2,outline=AMBER,width=2)
    d.text((36,154), 'Continue Mara\'s Trail', fill=AMBER, font=F_H)
    lines=[
        'Unlock all 60 echoes and 5 endings.',
        'Follow the full route across 5 districts.',
        'Keep every token you have collected.',
        'No ads. No consumables. No energy timers.'
    ]
    y=196
    for ln in lines:
        d.text((36,y), '• '+ln, fill=TEXT, font=F_S); y+=34
    rounded(d,[36,304,W-36,344],12,fill=AMBER)
    d.text((120,314), 'Unlock Full Story · $4.99', fill=BG, font=F_M)
    d.text((110,370), 'Restore purchase', fill=MUTED, font=F_S)
    rounded(d,[20,410,W-20,520],16,fill=PANEL,outline=LINE)
    d.text((36,430), 'Future DLC', fill=AMBER, font=F_M)
    d.text((36,458), 'New city chapters · $2.99', fill=TEXT, font=F_S)
    d.text((36,482), 'Community-voted. Your pilot progress stays safe.', fill=MUTED, font=F_XS)
    d.text((36,H-56), 'You can still replay Act I for free.', fill=MUTED, font=F_XS)
    img.save(os.path.join(OUT,'06_paywall.png'))

if __name__ == '__main__':
    screen_inbox()
    screen_map()
    screen_ar()
    screen_echo_response()
    screen_archive()
    screen_paywall()
    print('generated', len([f for f in os.listdir(OUT) if f.endswith('.png')]))