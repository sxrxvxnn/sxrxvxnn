import base64, io, json, math, os, random, html
from fontTools import subset
from fontTools.ttLib import TTFont
from PIL import Image
random.seed(11)
G=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(G,'..','..','assets'); SITE=os.path.join(G,'src')
os.makedirs(OUT,exist_ok=True)
INK='#101a45'; NAVY='#0b1030'; NAVY2='#161f55'; CREAM='#f3ecd8'; PAPER='#eee4cd'; GOLD='#ffc21f'; ORANGE='#ff5a1f'; TEAL='#5fb3a1'; VERM='#c8321c'
esc=html.escape

def b64(data): return base64.b64encode(data).decode()
def font_css(fam, ttf, text, weight=400, style='normal'):
    opts=subset.Options(); opts.flavor='woff'; opts.layout_features=['kern','liga']; opts.name_IDs=[]; opts.notdef_outline=False
    f=TTFont(f'{G}/ttf/{ttf}'); sub=subset.Subsetter(opts); sub.populate(text=text+' .,-'); sub.subset(f); f.flavor='woff'
    buf=io.BytesIO(); f.save(buf)
    return f"@font-face{{font-family:'{fam}';font-weight:{weight};font-style:{style};src:url(data:font/woff;base64,{b64(buf.getvalue())}) format('woff')}}"
def jpeg(path,w,q=64,crop=None):
    im=Image.open(path).convert('RGB')
    if crop: im=im.crop(crop)
    if im.width>w: im=im.resize((w,round(im.height*w/im.width)),Image.LANCZOS)
    buf=io.BytesIO(); im.save(buf,'JPEG',quality=q,optimize=True,progressive=True); return b64(buf.getvalue()),im.size
def write(name,svg):
    open(f'{OUT}/{name}','w').write(svg); print(name, round(len(svg)/1024),'KB')

SERIF="'Instrument Serif', Georgia, serif"; SANS="'Instrument Sans', -apple-system, Helvetica, Arial, sans-serif"; MONO="'IBM Plex Mono', ui-monospace, Menlo, monospace"

# ---------- koi (top-down, swims right; undulates by SMIL)
def koi(scale=1.0, body='#f6efe0', patch=ORANGE, ink=INK, dur=1.1):
    segs=[(24,0,6.5,6),(12,0,9.5,8.5),(-2,0,9.5,8),(-16,0,8,6.2),(-28,0,6.4,4.4)]
    out=f'<g transform="scale({scale})">'
    # tail fin sways
    out+=f'<g><path d="M-33 0 C -42 -9 -52 -12 -58 -14 C -52 -6 -52 6 -58 14 C -52 12 -42 9 -33 0 Z" fill="{body}" opacity=".92"/><animateTransform attributeName="transform" type="rotate" values="-16 -33 0;16 -33 0;-16 -33 0" dur="{dur}s" repeatCount="indefinite"/></g>'
    for i,(x,y,rx,ry) in enumerate(segs):
        ph=i*0.12
        out+=f'<g><ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{body}"/>'
        if i in (1,3): out+=f'<ellipse cx="{x}" cy="{y-1.5}" rx="{rx*0.7:.1f}" ry="{ry*0.62:.1f}" fill="{patch}"/>'
        if i==2: out+=f'<ellipse cx="{x+2}" cy="{y+1}" rx="4.5" ry="3.2" fill="{ink}" opacity=".85"/>'
        out+=f'<animateTransform attributeName="transform" type="translate" values="0 -2.4;0 2.4;0 -2.4" dur="{dur}s" begin="{-ph:.2f}s" repeatCount="indefinite"/></g>'
    out+=f'<circle cx="28" cy="-3.2" r="1.2" fill="{ink}"/><circle cx="28" cy="3.2" r="1.2" fill="{ink}"/>'
    out+=f'<path d="M10 -8 l-8 -9 l12 4 Z M10 8 l-8 9 l12 -4 Z" fill="{body}" opacity=".85"><animateTransform attributeName="transform" type="rotate" values="-8 10 0;8 10 0;-8 10 0" dur="{dur*1.6:.2f}s" repeatCount="indefinite"/></path></g>'
    return out

def snow(W,H,n,seed=3,color=CREAM):
    random.seed(seed); s=''
    for i in range(n):
        x=random.uniform(0,W); r=random.choice([1.3,1.7,2.2,2.8]); dur=random.uniform(8,16); dl=-random.uniform(0,dur); dx=random.choice([-40,-24,24,40])
        s+=f'<circle cx="{x:.0f}" cy="-8" r="{r}" fill="{color}" opacity="{random.uniform(.45,.9):.2f}"><animate attributeName="cy" from="-8" to="{H+8}" dur="{dur:.1f}s" begin="{dl:.1f}s" repeatCount="indefinite"/><animate attributeName="cx" values="{x:.0f};{x+dx:.0f};{x:.0f}" dur="{dur/2:.1f}s" begin="{dl:.1f}s" repeatCount="indefinite"/></circle>'
    return s

def torn(W,y,amp=7,seed=5,fill=NAVY,stroke='#8791bd'):
    random.seed(seed); pts=[(0,y)]; x=0
    while x<W: x+=random.uniform(10,22); pts.append((min(x,W),y+random.uniform(-amp,amp)))
    d='M'+' L'.join(f'{a:.0f} {b:.0f}' for a,b in pts)
    return f'<path d="{d} L{W} 900 L0 900 Z" fill="{fill}"/><path d="{d}" fill="none" stroke="{stroke}" stroke-width="4" stroke-linejoin="round"/>'


import subprocess
def contrib():
    q='query{user(login:"sxrxvxnn"){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}'
    r=subprocess.run(['gh','api','graphql','-f','query='+q],capture_output=True,text=True,check=True).stdout
    return json.loads(r)['data']['user']['contributionsCollection']['contributionCalendar']
import json, os, datetime as dt
PAPER_C='#efe6cf'; EMPTY='#ddd1b3'; RAMP=['#ffd9c2','#ff9d70','#ff5a1f','#c8321c']
d=contrib(); weeks=d['weeks']; days=[x for w in weeks for x in w['contributionDays']]
tot=d['totalContributions']
# streaks
longest=cur=0
for x in days:
    cur=cur+1 if x['contributionCount']>0 else 0; longest=max(longest,cur)
cur=0
for x in reversed(days):
    if x['contributionCount']>0: cur+=1
    elif x is days[-1]: continue
    else: break
active=sum(1 for x in days if x['contributionCount']>0); busiest=max(x['contributionCount'] for x in days)
mon={}
for x in days: k=x['date'][:7]; mon[k]=mon.get(k,0)+x['contributionCount']
mkeys=sorted(mon)[-12:]; MN=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
def card_open(W,H,extra=''):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H+16}" viewBox="0 0 {W} {H+16}"><defs><clipPath id="c"><rect width="{W}" height="{H}" rx="26"/></clipPath>{extra}</defs><rect width="{W}" height="{H}" rx="26" fill="{PAPER_C}"/>'
T=lambda s: s
# ---- HERO
def hero():
    W,H=1000,430
    img,_=jpeg(f'{SITE}/fuji.webp',700,66)
    css=font_css('Instrument Serif','InstrumentSerif-normal-400.ttf','Shravan')+font_css('Instrument Serif','InstrumentSerif-italic-400.ttf','OmanakuttanS','400','italic')+font_css('Instrument Sans','InstrumentSans-normal-400.ttf','I build machine learning that works outside a notebook. shravanomanakuttan.in ↗',400)+font_css('IBM Plex Mono','IBMPlexMono-normal-500.ttf','AI / ML ENGINEER · TRIVANDRUM',500)
    kp='M-60 330 C 100 290, 200 360, 330 320 S 440 290, 520 330 C 400 372, 200 300, 60 360 S -40 360 -60 330'
    svg=card_open(W,H,'<filter id="w" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency="0.006 0.012" numOctaves="2" seed="4"><animate attributeName="baseFrequency" values="0.006 0.012;0.010 0.018;0.006 0.012" dur="12s" repeatCount="indefinite"/></feTurbulence><feDisplacementMap in="SourceGraphic" scale="12" xChannelSelector="R" yChannelSelector="G"/></filter><clipPath id="p"><rect x="610" y="34" width="356" height="362" rx="18"/></clipPath>')+f'''
<style>{css}.u{{opacity:0;animation:u 1s cubic-bezier(.2,.7,.2,1) forwards}}@keyframes u{{from{{opacity:0;transform:translateY(22px)}}to{{opacity:1;transform:none}}}}</style>
<g clip-path="url(#c)"><g class="u" style="animation-delay:.1s"><rect x="48" y="52" width="9" height="9" rx="2" fill="{ORANGE}"/><text x="68" y="61" font-family="{MONO}" font-weight="500" font-size="13" letter-spacing="2.2" fill="{INK}" opacity=".7">AI / ML ENGINEER · TRIVANDRUM</text></g>
<text class="u" style="animation-delay:.25s" x="44" y="178" font-family="{SERIF}" font-size="124" fill="{INK}" letter-spacing="-2.5">Shravan</text>
<text class="u" style="animation-delay:.45s" x="44" y="288" font-family="{SERIF}" font-style="italic" font-size="100" fill="{INK}" letter-spacing="-2">Omanakuttan</text>
<text class="u" style="animation-delay:.8s" x="50" y="364" font-family="{SANS}" font-size="20" fill="{INK}" opacity=".85">I build machine learning that works outside a notebook.</text>
<text class="u" style="animation-delay:1s" x="50" y="398" font-family="{MONO}" font-weight="500" font-size="14" fill="{INK}">shravanomanakuttan.in <tspan fill="{ORANGE}">↗</tspan></text>
<g clip-path="url(#p)"><g filter="url(#w)"><image href="data:image/jpeg;base64,{img}" x="590" y="14" width="400" height="402" preserveAspectRatio="xMidYMid slice"><animateTransform attributeName="transform" type="translate" values="0 0;-14 6;0 0" dur="14s" repeatCount="indefinite"/></image></g>
{snow(1000,430,26,seed=2)}<g transform="translate(610 34)"><g><animateMotion path="{kp}" dur="24s" repeatCount="indefinite" rotate="auto"/>{koi(1.0)}</g></g></g>
<rect x="610" y="34" width="356" height="362" rx="18" fill="none" stroke="{INK}" stroke-opacity=".18" stroke-width="1.5"/>
<g transform="translate(906 64) rotate(6)"><rect width="46" height="46" rx="7" fill="{VERM}"/><text x="23" y="35" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-size="32" fill="{CREAM}">S</text></g></g></svg>'''
    write('hero.svg',svg)
# ---- HEATMAP
def heat():
    W,H=1000,262; cs=14; gp=3.6; left=(W-53*(cs+gp)+gp)/2
    css=font_css('Instrument Serif','InstrumentSerif-normal-400.ttf','Every day, ')+font_css('Instrument Serif','InstrumentSerif-italic-400.ttf','in orange','400','italic')+font_css('IBM Plex Mono','IBMPlexMono-normal-500.ttf','REFRESHED DAILY lessmore',500)
    cells='';mask=''
    for i,w in enumerate(weeks):
        for j,x in enumerate(w['contributionDays']):
            c=x['contributionCount']; lv=0 if c==0 else 1 if c<=3 else 2 if c<=9 else 3 if c<=24 else 4
            col=EMPTY if lv==0 else RAMP[lv-1]; px=left+i*(cs+gp); py=92+j*(cs+gp)
            cells+=f'<rect x="{px:.1f}" y="{py:.1f}" width="{cs}" height="{cs}" rx="3.5" fill="{col}" opacity="0"><animate attributeName="opacity" from="0" to="1" dur=".5s" begin="{.3+i*.02:.2f}s" fill="freeze"/></rect>'
            mask+=f'<rect x="{px:.1f}" y="{py:.1f}" width="{cs}" height="{cs}" rx="3.5" fill="#fff"/>'
    svg=card_open(W,H,f'<mask id="m">{mask}</mask><linearGradient id="g"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".75"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>')+f'''<style>{css}</style><g clip-path="url(#c)">
<text x="44" y="68" font-family="{SERIF}" font-size="46" fill="{INK}">Every day, <tspan font-style="italic" fill="{ORANGE}">in orange</tspan></text>
<text x="{W-44}" y="62" text-anchor="end" font-family="{MONO}" font-weight="500" font-size="12" letter-spacing="2" fill="{INK}" opacity=".55">REFRESHED DAILY</text>
{cells}<g mask="url(#m)"><rect x="-160" y="80" width="150" height="140" fill="url(#g)" transform="skewX(-16)"><animate attributeName="x" values="-160;1100;1100" keyTimes="0;.45;1" dur="7s" begin="2.2s" repeatCount="indefinite"/></rect></g></g></svg>'''
    write('heatmap.svg',svg)
# ---- STATS
def stats():
    W,H=1000,360
    allt=f'{tot:,} contributions 0123456789/ days current streak, and the longest days with a commit on the busiest day'+''.join(MN)
    css=font_css('Instrument Serif','InstrumentSerif-normal-400.ttf',f'{tot:,}{streakt}0123456789/ ')+font_css('Instrument Serif','InstrumentSerif-italic-400.ttf','contributions days','400','italic')+font_css('Instrument Sans','InstrumentSans-normal-400.ttf','current streak the longest days with a commit on the busiest day',400)+font_css('IBM Plex Mono','IBMPlexMono-normal-500.ttf','THE LAST 12 MONTHS ON GITHUB'+''.join(MN).upper()+''.join(MN)+'0123456789',500)
    mx=max(mon[k] for k in mkeys); bars='';bw=34; gap=11; x0=44; base=300
    for i,k in enumerate(mkeys):
        v=mon[k]; h=max(10,v/mx*140); x=x0+i*(bw+gap); hot=v==mx; col=ORANGE if hot else INK
        bars+=f'<rect x="{x}" y="{base-h:.0f}" width="{bw}" height="{h:.0f}" rx="6" fill="{col}" style="transform-box:fill-box;transform-origin:50% 100%"><animateTransform attributeName="transform" type="scale" values="1 0;1 0;1 1;1 1;1 0" keyTimes="0;{i*.02:.2f};{i*.02+.1:.2f};.9;1" dur="9s" repeatCount="indefinite" calcMode="spline" keySplines="0 0 1 1;.2 .8 .2 1;0 0 1 1;.6 0 1 1"/></rect><text x="{x+bw/2}" y="{base+22}" text-anchor="middle" font-family="{MONO}" font-weight="500" font-size="11" fill="{INK}" opacity=".6">{MN[int(k[5:])-1]}</text>'
        if hot: bars+=f'<text x="{x+bw/2}" y="{base-h-8:.0f}" text-anchor="middle" font-family="{MONO}" font-weight="500" font-size="12" fill="{ORANGE}">{v:,}</text>'
    rx=700
    def stat(y,big,small,sub):
        return f'<text x="{rx}" y="{y}" font-family="{SERIF}" font-size="58" fill="{INK}">{big}<tspan font-size="38" opacity=".4"> {small}</tspan></text><text x="{rx}" y="{y+26}" font-family="{SANS}" font-size="15" fill="{INK}" opacity=".6">{sub}</text>'
    svg=card_open(W,H)+f'''<style>{css}</style><g clip-path="url(#c)">
<text x="44" y="56" font-family="{MONO}" font-weight="500" font-size="12" letter-spacing="2" fill="{INK}" opacity=".55">THE LAST 12 MONTHS ON GITHUB</text>
<text x="44" y="128" font-family="{SERIF}" font-size="78" fill="{INK}" letter-spacing="-1">{tot:,} <tspan font-style="italic">contributions</tspan></text>
{bars}
<line x1="{rx-30}" y1="150" x2="{rx-30}" y2="330" stroke="{INK}" stroke-opacity=".12"/>
{stat(176,f"{cur}","days","current streak")}{stat(250,f"{longest}","days","longest streak")}{stat(324,f"{busiest}","","on the busiest day")}
</g></svg>'''
    write('stats.svg',svg)
streakt=f'{cur}{longest}{busiest}'
# ---- 3 cards
def tri(name,art,kanji,label,big,sub,delay):
    W,H=334,330
    img,_=jpeg(art,420,66)
    css=font_css('Instrument Serif','InstrumentSerif-normal-400.ttf',big+'→/0123456789')+font_css('Instrument Serif','InstrumentSerif-italic-400.ttf',kanji,'400','italic')+font_css('Instrument Sans','InstrumentSans-normal-400.ttf',' '.join(sub),400)+font_css('IBM Plex Mono','IBMPlexMono-normal-500.ttf',label,500)
    lines=''.join(f'<text x="26" y="{258+i*22}" font-family="{SANS}" font-size="15" fill="{INK}" opacity=".7">{esc(l)}</text>' for i,l in enumerate(sub))
    svg=card_open(W,H,'<clipPath id="a"><rect x="14" y="14" width="306" height="128" rx="16"/></clipPath>').replace(f'width="{W}" height="{H+16}" viewBox="0 0 {W} {H+16}"',f'width="{W+12}" height="{H+16}" viewBox="-6 0 {W+12} {H+16}"')+f'''<style>{css}</style><g clip-path="url(#c)">
<g clip-path="url(#a)"><image href="data:image/jpeg;base64,{img}" x="14" y="14" width="306" height="128" preserveAspectRatio="xMidYMid slice"><animateTransform attributeName="transform" type="translate" values="0 0;-10 -4;0 0" dur="12s" begin="{delay}s" repeatCount="indefinite"/></image></g>
<g transform="translate(262 28) rotate(-5)"><rect width="40" height="40" rx="6" fill="{VERM}"/><text x="20" y="31" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-size="28" fill="{CREAM}">{kanji}</text></g>
<text x="26" y="176" font-family="{MONO}" font-weight="500" font-size="12" letter-spacing="2" fill="{INK}" opacity=".55">{label}</text>
<text x="24" y="232" font-family="{SERIF}" font-size="56" fill="{INK}" letter-spacing="-1">{big}</text>{lines}
<rect x="26" y="306" width="0" height="3" rx="1.5" fill="{ORANGE}"><animate attributeName="width" values="0;282;282;0" keyTimes="0;.3;.8;1" dur="6s" begin="{delay}s" repeatCount="indefinite"/></rect></g></svg>'''
    write(name,svg)
hero(); heat(); stats()
tri('tri-build.svg',f'{SITE}/truck_c.jpg','B','BUILD · TORKVIK','56 → 19 min',['truck wait in the simulated yard,','from a routing agent you can build.'],0)
tri('tri-shield.svg',f'{SITE}/fraud_c.jpg','S','SHIP · FRAUDSHIELD','168 of 171',['frauds stopped, wrongly blocking','2 of 1,501 genuine customers.'],1.5)
tri('tri-learn.svg',f'{SITE}/bridge.webp','L','LEARN · THE COURSE','1,242 lessons',['125 modules and 2,500+ interview','questions. Python runs in the page.'],3)
