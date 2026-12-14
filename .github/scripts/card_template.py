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
import json, os, sys
W=1000; H=1086; PADX=48
d=contrib(); weeks=d['weeks']; days=[x for w in weeks for x in w['contributionDays']]; tot=d['totalContributions']
longest=cur=0
for x in days:
    cur=cur+1 if x['contributionCount']>0 else 0; longest=max(longest,cur)
cur=0
for x in reversed(days):
    if x['contributionCount']>0: cur+=1
    elif x is days[-1]: continue
    else: break
busiest=max(x['contributionCount'] for x in days)
mon={}
for x in days: k=x['date'][:7]; mon[k]=mon.get(k,0)+x['contributionCount']
mkeys=sorted(mon)[-12:]; MN=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
def frag(tag,dur,idp):
    j=json.load(open(f'{G}/koi/frag_{tag}.json'))
    return j['def'].replace('@@ID',idp).replace('@@DUR',f'{dur}s'), j['body'].replace('@@ID',idp).replace('@@DUR',f'{dur}s')
kd,kb=frag('kohaku',1.5,'kk'); ad,ab=frag('asagi',1.2,'ka')
img,_=jpeg(f'{SITE}/fuji.webp',640,66)
LEDGER=NAVY2
allt='Shravan Omanakuttan I build machine learning that works outside a notebook. 0123456789,→/ Every day, in orange contributions days current streak longest streak on the busiest day truck wait in the simulated yard, from a routing agent you can build. frauds stopped, wrongly blocking 2 of 1,501 genuine customers. 125 modules and 2,500+ interview questions. Python runs in the page. 56 min 168 of 171 lessons 1,242'
css=(font_css('Instrument Serif','InstrumentSerif-normal-400.ttf',allt)+font_css('Instrument Serif','InstrumentSerif-italic-400.ttf',allt+'OmanakuttanS','400','italic')
 +font_css('Instrument Sans','InstrumentSans-normal-400.ttf',allt+'shravanomanakuttan.in résumé checker linkedin x / ',400)+font_css('Instrument Sans','InstrumentSans-normal-600.ttf','LinkedIn Site X résumé checker ↗ → shravanomanakuttan.in',600)
 +font_css('IBM Plex Mono','IBMPlexMono-normal-500.ttf','AI / ML ENGINEER · TRIVANDRUM REFRESHED DAILY THE LAST 12 MONTHS ON GITHUB BUILD SHIP LEARN · TORKVIK FRAUDSHIELD THE COURSE'+''.join(MN).upper()+''.join(MN)+'0123456789 ↗',500))
EMPTY='#1e2868'; RAMP=['#7a4a3a','#ff9d70','#ff5a1f','#ffc21f']
cs=14; gp=3.6; left=(W-53*(cs+gp)+gp)/2
cells='';mask=''; y0=516
for i,w in enumerate(weeks):
    for j,x in enumerate(w['contributionDays']):
        c=x['contributionCount']; lv=0 if c==0 else 1 if c<=3 else 2 if c<=9 else 3 if c<=24 else 4
        col=EMPTY if lv==0 else ['#c9482a','#ff7a45','#ff5a1f','#ffc21f'][lv-1]; px=left+i*(cs+gp); py=y0+j*(cs+gp)
        cells+=f'<rect x="{px:.1f}" y="{py:.1f}" width="{cs}" height="{cs}" rx="3.5" fill="{col}" opacity="0"><animate attributeName="opacity" from="0" to="1" dur=".5s" begin="{.4+i*.02:.2f}s" fill="freeze"/></rect>'
        mask+=f'<rect x="{px:.1f}" y="{py:.1f}" width="{cs}" height="{cs}" rx="3.5" fill="#fff"/>'
mx=max(mon[k] for k in mkeys); bars=''; bw=34; gap=11; base=858
for i,k in enumerate(mkeys):
    v=mon[k]; h=max(10,v/mx*70); x=PADX+i*(bw+gap); hot=v==mx; col=ORANGE if hot else CREAM
    bars+=f'<rect x="{x}" y="{base-h:.0f}" width="{bw}" height="{h:.0f}" rx="6" fill="{col}" opacity="{1 if hot else .88}" style="transform-box:fill-box;transform-origin:50% 100%"><animateTransform attributeName="transform" type="scale" values="1 0;1 0;1 1;1 1;1 0" keyTimes="0;{i*.02:.2f};{i*.02+.1:.2f};.9;1" dur="9s" repeatCount="indefinite" calcMode="spline" keySplines="0 0 1 1;.2 .8 .2 1;0 0 1 1;.6 0 1 1"/></rect><text x="{x+bw/2}" y="{base+22}" text-anchor="middle" font-family="{MONO}" font-weight="500" font-size="11" fill="{CREAM}" opacity=".6">{MN[int(k[5:])-1]}</text>'
    if hot: bars+=f'<text x="{x+bw/2}" y="{base-h-8:.0f}" text-anchor="middle" font-family="{MONO}" font-weight="500" font-size="12" fill="{GOLD}">{v:,}</text>'
rx=680
def stat(y,big,small,sub): return f'<text x="{rx}" y="{y}" font-family="{SERIF}" font-size="56" fill="{CREAM}">{big}<tspan font-size="36" opacity=".45"> {small}</tspan></text><text x="{rx}" y="{y+24}" font-family="{SANS}" font-size="15" fill="{CREAM}" opacity=".6">{sub}</text>'
def col(x,k,label,big,l1,l2,delay):
    return f'''<g><rect x="{x}" y="962" width="34" height="3" rx="1.5" fill="{GOLD}"/><text x="{x+46}" y="968" font-family="{MONO}" font-weight="500" font-size="12" letter-spacing="2" fill="{GOLD}">{label}</text>
<text x="{x}" y="1020" font-family="{SERIF}" font-size="52" fill="{CREAM}" letter-spacing="-1">{big}</text>
<text x="{x}" y="1048" font-family="{SANS}" font-size="14.5" fill="{CREAM}" opacity=".65">{l1}</text><text x="{x}" y="1068" font-family="{SANS}" font-size="14.5" fill="{CREAM}" opacity=".65">{l2}</text>
<g transform="translate({x+232} 950) rotate(-5)"><rect width="34" height="34" rx="5" fill="{VERM}"/><text x="17" y="26" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-size="24" fill="{CREAM}">{k}</text></g></g>'''

def pill(x,w,label,fill,delay):
    h=42; t=f'0;{delay/12:.3f};{delay/12+.06:.3f};{delay/12+.2:.3f};{delay/12+.26:.3f};1'
    return f'''<g class="u" style="animation-delay:{1+delay*.15:.2f}s"><g transform="translate({x} 392)"><rect x="0" y="5" width="{w}" height="{h}" rx="21" fill="#04061a" opacity=".7"/>
<g><animateTransform attributeName="transform" type="translate" values="0 0;0 0;0 -3;0 -3;0 0;0 0" keyTimes="{t}" dur="6s" repeatCount="indefinite"/>
<rect width="{w}" height="{h}" rx="21" fill="{fill}" stroke="{CREAM}" stroke-width="1.6"/><text x="{w/2}" y="27" text-anchor="middle" font-family="{SANS}" font-weight="600" font-size="16" fill="{INK}">{label}</text></g></g></g>'''
pills=pill(PADX,226,'shravanomanakuttan.in ↗',ORANGE,0)+pill(PADX+238,126,'LinkedIn ↗',GOLD,1)+pill(PADX+376,92,'X ↗',TEAL,2)
kp='M650 200 C 760 120, 900 170, 910 260 C 920 350, 760 370, 680 330 C 620 300, 600 240, 650 200 Z'
ap='M1160 600 C 900 540, 640 650, 380 590 S 60 540, -120 610'
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W+16}" height="{H+22}" viewBox="0 0 {W+16} {H+22}" role="img" aria-label="Shravan Omanakuttan, AI/ML engineer in Trivandrum. I build machine learning that works outside a notebook. {tot:,} contributions in the last year. Torkvik cut truck wait from 56 to 19 minutes; FraudShield stopped 168 of 171 frauds; the course has 1,242 lessons.">
<style>{css}.u{{opacity:0;animation:u 1s cubic-bezier(.2,.7,.2,1) forwards}}@keyframes u{{from{{opacity:0;transform:translateY(22px)}}to{{opacity:1;transform:none}}}}</style>
<defs><clipPath id="card"><rect width="{W}" height="{H}" rx="28"/></clipPath><clipPath id="pr"><rect x="606" y="64" width="346" height="320" rx="18"/></clipPath>
<filter id="w" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency="0.006 0.012" numOctaves="2" seed="4"><animate attributeName="baseFrequency" values="0.006 0.012;0.010 0.018;0.006 0.012" dur="12s" repeatCount="indefinite"/></feTurbulence><feDisplacementMap in="SourceGraphic" scale="12" xChannelSelector="R" yChannelSelector="G"/></filter>
<mask id="hm">{mask}</mask><linearGradient id="sh"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".6"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#121a52"/><stop offset="1" stop-color="{NAVY}"/></linearGradient><filter id="gr"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" stitchTiles="stitch"/><feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 1.2 -.1"/></filter><radialGradient id="vg" cx=".5" cy=".45" r=".8"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#02030f" stop-opacity=".45"/></radialGradient>{kd}{ad}</defs>
<rect x="12" y="12" width="{W}" height="{H}" rx="28" fill="#04061a" opacity=".65"/>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="27" fill="url(#bg)" stroke="{CREAM}" stroke-opacity=".92" stroke-width="2"/>
<g clip-path="url(#card)">
<g class="u" style="animation-delay:.1s"><rect x="{PADX}" y="66" width="34" height="3" rx="1.5" fill="{GOLD}"/><text x="{PADX+46}" y="72" font-family="{MONO}" font-weight="500" font-size="13" letter-spacing="2.2" fill="{GOLD}">AI / ML ENGINEER · TRIVANDRUM</text></g>
<text class="u" style="animation-delay:.25s" x="{PADX-4}" y="198" font-family="{SERIF}" font-size="124" fill="{CREAM}" letter-spacing="-2.5">Shravan</text>
<text class="u" style="animation-delay:.45s" x="{PADX-4}" y="308" font-family="{SERIF}" font-style="italic" font-size="100" fill="{GOLD}" letter-spacing="-2">Omanakuttan</text>
<text class="u" style="animation-delay:.8s" x="{PADX}" y="364" font-family="{SANS}" font-size="20" fill="{CREAM}" opacity=".88">I build machine learning that works outside a notebook.</text>
{pills}
<path d="M{PADX} 322 C 120 332, 260 316, 536 326" fill="none" stroke="{ORANGE}" stroke-width="5" stroke-linecap="round" stroke-dasharray="520" stroke-dashoffset="520"><animate attributeName="stroke-dashoffset" values="520;0;0;520" keyTimes="0;.18;.85;1" dur="9s" begin="1.2s" repeatCount="indefinite"/></path>
<g clip-path="url(#pr)"><g filter="url(#w)"><image href="data:image/jpeg;base64,{img}" x="586" y="44" width="386" height="360" preserveAspectRatio="xMidYMid slice"><animateTransform attributeName="transform" type="translate" values="0 0;-14 6;0 0" dur="14s" repeatCount="indefinite"/></image></g>{snow(1000,420,24,seed=2)}</g>
<rect x="606" y="64" width="346" height="320" rx="18" fill="none" stroke="{CREAM}" stroke-opacity=".5" stroke-width="1.5"/>
<g transform="translate(900 52) rotate(6)"><rect width="46" height="46" rx="7" fill="{VERM}" stroke="{CREAM}" stroke-width="1.5"/><text x="23" y="35" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-size="32" fill="{CREAM}">S</text></g>
<line x1="{PADX}" x2="{W-PADX}" y1="452" y2="452" stroke="{CREAM}" stroke-opacity=".14"/>
<text x="{PADX}" y="498" font-family="{SERIF}" font-size="40" fill="{CREAM}">Every day, <tspan font-style="italic" fill="{ORANGE}">in orange</tspan></text>
<text x="{W-PADX}" y="488" text-anchor="end" font-family="{MONO}" font-weight="500" font-size="12" letter-spacing="2" fill="{CREAM}" opacity=".5">REFRESHED DAILY</text>
{cells.replace('y="470"','y="470"')}
<g mask="url(#hm)"><rect x="-160" y="{y0-10}" width="150" height="140" fill="url(#sh)" transform="skewX(-16)"><animate attributeName="x" values="-160;1100;1100" keyTimes="0;.45;1" dur="7s" begin="2.2s" repeatCount="indefinite"/></rect></g>
<line x1="{PADX}" x2="{W-PADX}" y1="664" y2="664" stroke="{CREAM}" stroke-opacity=".14"/>
<text x="{PADX}" y="700" font-family="{MONO}" font-weight="500" font-size="12" letter-spacing="2" fill="{CREAM}" opacity=".5">THE LAST 12 MONTHS ON GITHUB</text>
<text x="{PADX-2}" y="768" font-family="{SERIF}" font-size="68" fill="{CREAM}" letter-spacing="-1">{tot:,} <tspan font-style="italic" fill="{GOLD}">contributions</tspan></text>
{bars}
<line x1="{rx-30}" y1="716" x2="{rx-30}" y2="850" stroke="{CREAM}" stroke-opacity=".14"/>
{stat(764,f"{cur}","days","current streak") if False else ''}
<text x="{rx}" y="660" font-family="{SERIF}" font-size="1" fill="none"></text>
<g transform="translate(0 -62)">{stat(764,f"{cur}","days","current streak")}{stat(836,f"{longest}","days","longest streak")}{stat(908,f"{busiest}","","on the busiest day")}</g>
<line x1="{PADX}" x2="{W-PADX}" y1="914" y2="914" stroke="{CREAM}" stroke-opacity=".14"/>
{col(PADX,'B','BUILD · TORKVIK','56 → 19 min','truck wait in the simulated yard,','from a routing agent you can build.',0)}
{col(PADX+300,'S','SHIP · FRAUDSHIELD','168 of 171','frauds stopped, wrongly blocking','2 of 1,501 genuine customers.',1)}
{col(PADX+600,'L','LEARN · THE COURSE','1,242 lessons','125 modules and 2,500+ interview','questions. Python runs in the page.',2)}
<g clip-path="url(#pr)"><g><animateMotion path="{kp}" dur="16s" repeatCount="indefinite" rotate="auto"/><g transform="translate(40 0) scale(1.15)">{kb}</g></g></g>
<g><animateMotion path="{ap}" dur="26s" begin="-9s" repeatCount="indefinite" rotate="auto"/><g transform="translate(34 0) scale(1.2)">{ab}</g></g>
<rect width="{W}" height="{H}" filter="url(#gr)" opacity=".07"/><rect width="{W}" height="{H}" fill="url(#vg)"/></g></svg>'''
open(f'{OUT}/card.svg','w').write(svg); print('card.svg',round(len(svg)/1024),'KB')
