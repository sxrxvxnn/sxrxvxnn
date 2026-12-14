import base64, io, json, math, os, random, html
from fontTools import subset
from fontTools.ttLib import TTFont
from PIL import Image
random.seed(11)
G=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(G,'..','..','assets'); SITE=''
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

# ---------- HERO
def hero():
    W,H=1280,460
    img,_=jpeg(f'{SITE}/art/prints/fuji.webp',1150,60)
    title='Shravan Omanakuttan'; sub='AI / ML engineer'; line='I build machine learning that works outside a notebook.'
    css=font_css('Instrument Serif','InstrumentSerif-normal-400.ttf',title+'.')+font_css('Instrument Serif','InstrumentSerif-italic-400.ttf',sub+'S','400','italic')+font_css('Instrument Sans','InstrumentSans-normal-400.ttf',line,400)+font_css('IBM Plex Mono','IBMPlexMono-normal-500.ttf','01 · TRIVANDRUM, KERALA',500)
    koi_path='M-120 372 C 200 330, 380 420, 640 372 S 1100 330, 1400 392 C 1100 430, 700 330, 400 400 S -40 430, -120 372'
    svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Shravan Omanakuttan, AI/ML engineer. Hokusai's Red Fuji, moving in the wind, with snow falling and a koi swimming.">
<style>{css}
.t{{opacity:0;animation:up 1s cubic-bezier(.2,.7,.2,1) forwards}}@keyframes up{{from{{opacity:0;transform:translateY(16px)}}to{{opacity:1;transform:none}}}}
</style>
<defs>
<filter id="wind" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency="0.004 0.010" numOctaves="2" seed="4" result="n"><animate attributeName="baseFrequency" values="0.004 0.010;0.007 0.014;0.004 0.010" dur="16s" repeatCount="indefinite"/></feTurbulence><feDisplacementMap in="SourceGraphic" in2="n" scale="14" xChannelSelector="R" yChannelSelector="G"/></filter>
<linearGradient id="l" x1="0" x2="1"><stop offset="0" stop-color="{NAVY}" stop-opacity=".94"/><stop offset=".52" stop-color="{NAVY}" stop-opacity=".62"/><stop offset="1" stop-color="{NAVY}" stop-opacity=".05"/></linearGradient>
<linearGradient id="b" x1="0" y1="0" x2="0" y2="1"><stop offset=".62" stop-color="{NAVY}" stop-opacity="0"/><stop offset="1" stop-color="{NAVY}" stop-opacity=".9"/></linearGradient>
<clipPath id="f"><rect width="{W}" height="{H}" rx="16"/></clipPath></defs>
<g clip-path="url(#f)">
<rect width="{W}" height="{H}" fill="{NAVY}"/>
<g filter="url(#wind)"><image href="data:image/jpeg;base64,{img}" x="-40" y="-60" width="1360" height="{H+140}" preserveAspectRatio="xMidYMid slice"><animateTransform attributeName="transform" type="translate" values="0 0;-26 8;0 0" dur="30s" repeatCount="indefinite"/></image></g>
<rect width="{W}" height="{H}" fill="url(#l)"/><rect width="{W}" height="{H}" fill="url(#b)"/>
{snow(W,H,64)}
<g><animateMotion path="{koi_path}" dur="34s" repeatCount="indefinite" rotate="auto"/>{koi(1.7)}</g>
{torn(W,H-34)}
<g class="t" style="animation-delay:.15s"><rect x="64" y="86" width="34" height="3" rx="1.5" fill="{GOLD}"/><text x="108" y="92" font-family="{MONO}" font-weight="500" font-size="15" letter-spacing="2.2" fill="{GOLD}">01 · TRIVANDRUM, KERALA</text></g>
<text class="t" style="animation-delay:.35s" x="62" y="196" font-family="{SERIF}" font-size="104" fill="{CREAM}" letter-spacing="-1.5">{title}.</text>
<text class="t" style="animation-delay:.6s" x="66" y="252" font-family="{SERIF}" font-style="italic" font-size="44" fill="{GOLD}">{sub}</text>
<text class="t" style="animation-delay:.85s" x="66" y="300" font-family="{SANS}" font-size="22" fill="{CREAM}" opacity=".92">{line}</text>
<g transform="translate(1136 70) rotate(6)"><rect width="74" height="74" rx="9" fill="{VERM}"><animate attributeName="opacity" values="1;.86;1" dur="4s" repeatCount="indefinite"/></rect><rect x="5" y="5" width="64" height="64" rx="6" fill="none" stroke="{CREAM}" stroke-opacity=".7" stroke-width="2"/><text x="37" y="55" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-size="50" fill="{CREAM}">S</text></g>
</g>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="15" fill="none" stroke="{CREAM}" stroke-opacity=".25" stroke-width="2"/></svg>'''
    write('hero.svg',svg)

# ---------- PILLS (site hover: lift, hard shadow, colour rises)
def pill(name,label,world,start):
    css=font_css('Instrument Sans','InstrumentSans-normal-600.ttf',label+'→',600)
    w=int(len(label)*10.4+78); h=44; r=h/2
    a=start/3; kt=f'0;{a:.3f};{a+.06:.3f};{a+.20:.3f};{a+.26:.3f};1'
    kt=';'.join(f'{min(float(x),1):.3f}' for x in kt.split(';'))
    # keep keyTimes monotonic and within [0,1]
    a=min(a,.70); kt=f'0;{a:.3f};{a+.07:.3f};{a+.22:.3f};{a+.29:.3f};1'
    svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w+6}" height="{h+10}" viewBox="-3 -3 {w+6} {h+10}" role="img" aria-label="{esc(label)}">
<style>{css}</style><defs><clipPath id="c"><rect width="{w}" height="{h}" rx="{r}"/></clipPath></defs>
<rect x="0" y="4" width="{w}" height="{h}" rx="{r}" fill="{INK}" opacity="0"><animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="{kt}" dur="6s" repeatCount="indefinite"/></rect>
<g><animateTransform attributeName="transform" type="translate" values="0 2;0 2;0 -2;0 -2;0 2;0 2" keyTimes="{kt}" dur="6s" repeatCount="indefinite"/>
<g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="#f6edd5"/><circle cx="{w/2}" cy="{h*1.9}" r="{w*0.72}" fill="{world}"><animate attributeName="cy" values="{h*1.9};{h*1.9};{h*0.5};{h*0.5};{h*1.9};{h*1.9}" keyTimes="{kt}" dur="6s" repeatCount="indefinite" calcMode="spline" keySplines="0 0 1 1;.7 0 .2 1;0 0 1 1;.7 0 .2 1;0 0 1 1"/></circle></g>
<rect x=".75" y=".75" width="{w-1.5}" height="{h-1.5}" rx="{r-.75}" fill="none" stroke="{INK}" stroke-width="1.6"/>
<text x="{w/2}" y="{h/2+6}" text-anchor="middle" font-family="{SANS}" font-weight="600" font-size="17.5" fill="{INK}">{esc(label)} →</text></g></svg>'''
    write(name,svg)

# ---------- SECTION HEADINGS
def heading(name,label,text):
    css=font_css('Instrument Serif','InstrumentSerif-normal-400.ttf',text)+font_css('IBM Plex Mono','IBMPlexMono-normal-500.ttf',label.upper(),500)
    svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="128" viewBox="0 0 900 128" role="img" aria-label="{esc(text)}"><style>{css}</style>
<defs><clipPath id="c"><rect width="900" height="128" rx="14"/></clipPath><linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="{NAVY}"/><stop offset="1" stop-color="{NAVY2}"/></linearGradient></defs>
<g clip-path="url(#c)"><rect width="900" height="128" fill="url(#g)"/>
<path d="M0 128 L0 112 Q 112 96 225 112 T 450 112 T 675 112 T 900 112 L900 128 Z" fill="{ORANGE}" opacity=".9"><animateTransform attributeName="transform" type="translate" from="0 0" to="-225 0" dur="7s" repeatCount="indefinite"/></path>
<path d="M-225 128 L-225 116 Q -112 104 0 116 T 225 116 T 450 116 T 675 116 T 900 116 T 1125 116 L1125 128 Z" fill="{GOLD}" opacity=".85"><animateTransform attributeName="transform" type="translate" from="0 0" to="225 0" dur="10s" repeatCount="indefinite"/></path>
<rect x="36" y="30" width="0" height="3" rx="1.5" fill="{GOLD}"><animate attributeName="width" values="0;34;34" keyTimes="0;.12;1" dur="7s" repeatCount="indefinite"/></rect>
<text x="82" y="36" font-family="{MONO}" font-weight="500" font-size="14" letter-spacing="2.4" fill="{GOLD}">{esc(label.upper())}</text>
<text x="34" y="96" font-family="{SERIF}" font-size="62" fill="{CREAM}" letter-spacing="-.6">{esc(text)}</text></g>
<rect x="1" y="1" width="898" height="126" rx="13" fill="none" stroke="{CREAM}" stroke-opacity=".25" stroke-width="2"/></svg>'''
    write(name,svg)

# ---------- PROJECT CARDS
def card(name,art,kanji,meta,title,desc,steps,delay,tsize=34):
    W,H=640,452
    img,(iw,ih)=jpeg(f'{G}/art/{art}.jpg',700,70)
    css=font_css('Instrument Serif','InstrumentSerif-normal-400.ttf',title)+font_css('Instrument Serif','InstrumentSerif-italic-400.ttf',kanji,'400','italic')+font_css('Instrument Sans','InstrumentSans-normal-400.ttf',meta+' '.join(desc)+'0123456789/',400)
    ky=f'{delay/6:.3f}'; k=float(ky); kt=f'0;{k:.3f};{k+.06:.3f};{k+.22:.3f};{k+.3:.3f};1'
    kt=';'.join(x for x in kt.split(';'))
    d1=''.join(f'<text x="24" y="{402+i*0}" font-size="0"></text>' for i in range(0))
    lines=''.join(f'<text x="24" y="{372+i*24}" font-family="{SANS}" font-size="17" fill="#c9cde8">{esc(l)}</text>' for i,l in enumerate(desc))
    svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W+16}" height="{H+16}" viewBox="-4 -8 {W+16} {H+16}" role="img" aria-label="{esc(title)}. {esc(meta)}">
<style>{css}</style><defs><clipPath id="a"><rect x="24" y="24" width="{W-48}" height="236" rx="5"/></clipPath><clipPath id="sw"><rect x="24" y="24" width="{W-48}" height="236"/></clipPath>
<linearGradient id="s" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".26"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>
<rect x="9" y="9" width="{W-2}" height="{H-2}" rx="12" fill="#05081f" opacity=".5"><animate attributeName="x" values="9;9;15;15;9;9" keyTimes="{kt}" dur="6s" repeatCount="indefinite"/><animate attributeName="y" values="9;9;15;15;9;9" keyTimes="{kt}" dur="6s" repeatCount="indefinite"/></rect>
<g><animateTransform attributeName="transform" type="translate" values="0 0;0 0;-3 -4;-3 -4;0 0;0 0" keyTimes="{kt}" dur="6s" repeatCount="indefinite"/>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="11" fill="{NAVY2}" stroke="#f3efe0" stroke-opacity=".92" stroke-width="2"/>
<g clip-path="url(#a)"><image href="data:image/jpeg;base64,{img}" x="24" y="24" width="{W-48}" height="236" preserveAspectRatio="xMidYMid slice"><animateTransform attributeName="transform" type="scale" values="1;1.06;1" dur="14s" repeatCount="indefinite" additive="sum"/></image>
<g clip-path="url(#sw)"><g transform="skewX(-18)"><rect x="-200" y="20" width="110" height="260" fill="url(#s)"><animate attributeName="x" values="-200;760;760" keyTimes="0;.5;1" dur="7s" begin="{delay}s" repeatCount="indefinite"/></rect></g></g></g>
<g transform="translate({W-88} 38) rotate(-5)"><rect width="52" height="52" rx="8" fill="{VERM}" stroke="{CREAM}" stroke-width="2"><animate attributeName="opacity" values="1;.88;1" dur="3.6s" repeatCount="indefinite"/></rect><text x="26" y="40" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-size="38" fill="{CREAM}">{esc(kanji)}</text></g>
<text x="24" y="296" font-family="{SANS}" font-size="15.5" fill="#aab1d6">{esc(meta)}</text>
<text x="24" y="338" font-family="{SERIF}" font-size="{tsize}" fill="{CREAM}">{esc(title)}</text>
{lines}
<rect x="24" y="414" width="{W-110}" height="7" rx="3.5" fill="none" stroke="#aab1d6" stroke-opacity=".6" stroke-width="1.5"/><rect x="26" y="416" width="0" height="3" rx="1.5" fill="{GOLD}"><animate attributeName="width" values="0;{(W-114)*0.62:.0f};0" dur="9s" begin="{delay}s" repeatCount="indefinite"/></rect>
<text x="{W-24}" y="423" text-anchor="end" font-family="{SANS}" font-size="15" fill="#aab1d6">0/{steps}</text></g></svg>'''
    write(name,svg)

# ---------- NEURAL NETWORK (orange = positive, blue = negative, like the lesson)
def neural():
    W,H=900,470
    css=font_css('Instrument Serif','InstrumentSerif-normal-400.ttf','A neural network, learning live.')+font_css('Instrument Sans','InstrumentSans-normal-400.ttf','Orange lines are positive weights, blue are negative. Open the lesson and pick the spiral.',400)+font_css('IBM Plex Mono','IBMPlexMono-normal-500.ttf','LOSS STEPS 0123456789.',500)
    layers=[5,8,8,1]; xs=[150,340,530,720]; ys=lambda n,i:(300+(i-(n-1)/2)*(235/max(n-1,1))*(1 if n>1 else 0))
    random.seed(21)
    nodes=[[(xs[li],ys(n,i)) for i in range(n)] for li,n in enumerate(layers)]
    edges=''; k=0
    for li in range(len(layers)-1):
        for a in nodes[li]:
            for b in nodes[li+1]:
                pos=random.random()>0.45; col='#ff7a35' if pos else '#5f8cff'; wdt=random.uniform(.6,2.6)
                dur=random.uniform(1.6,3.8); off=-random.uniform(0,dur)
                edges+=f'<line x1="{a[0]}" y1="{a[1]:.0f}" x2="{b[0]}" y2="{b[1]:.0f}" stroke="{col}" stroke-width="{wdt:.1f}" stroke-opacity=".5" stroke-dasharray="6 9"><animate attributeName="stroke-dashoffset" from="{30 if pos else -30}" to="0" dur="{dur:.1f}s" begin="{off:.1f}s" repeatCount="indefinite"/><animate attributeName="stroke-opacity" values=".25;.8;.25" dur="{dur*1.7:.1f}s" begin="{off:.1f}s" repeatCount="indefinite"/></line>'
    dots=''
    for li,layer in enumerate(nodes):
        for i,(x,y) in enumerate(layer):
            ph=random.uniform(0,3)
            dots+=f'<circle cx="{x}" cy="{y:.0f}" r="9" fill="#ffd9a0" opacity=".2"><animate attributeName="r" values="9;17;9" dur="2.8s" begin="{-ph:.1f}s" repeatCount="indefinite"/><animate attributeName="opacity" values=".35;0;.35" dur="2.8s" begin="{-ph:.1f}s" repeatCount="indefinite"/></circle><circle cx="{x}" cy="{y:.0f}" r="7.5" fill="#fff4dc" stroke="{GOLD}" stroke-width="2"/>'
    # spiral map
    sp=''
    for arm,col in ((0,'#ff7a35'),(1,'#5f8cff')):
        for t in range(0,34):
            r=6+t*2.5; ang=t*0.28+arm*math.pi
            sp+=f'<circle cx="{820+r*math.cos(ang)*0.9:.1f}" cy="{171+r*math.sin(ang)*0.9:.1f}" r="3" fill="{col}" stroke="#101a45" stroke-width=".8"/>'
    lossd='M690 380 C 720 330, 745 395, 770 360 S 810 372, 832 352 S 860 355, 880 350'
    svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="A small neural network learning live: orange lines are positive weights, blue are negative.">
<style>{css}</style><defs><clipPath id="r"><rect width="{W}" height="{H}" rx="16"/></clipPath>
<radialGradient id="m" cx=".5" cy=".5" r=".6"><stop offset="0" stop-color="#e98a45"/><stop offset=".5" stop-color="#7a76c0"/><stop offset="1" stop-color="#3f63d8"/></radialGradient></defs>
<g clip-path="url(#r)"><rect width="{W}" height="{H}" fill="{NAVY}"/><rect width="{W}" height="{H}" fill="{NAVY2}" opacity=".5"/>
<g><path d="M0 {H} L0 {H-40} Q 225 {H-80} 450 {H-40} T 900 {H-40} L900 {H} Z" fill="#05081f" opacity=".35"><animate attributeName="d" values="M0 {H} L0 {H-40} Q 225 {H-80} 450 {H-40} T 900 {H-40} L900 {H} Z;M0 {H} L0 {H-50} Q 225 {H-20} 450 {H-52} T 900 {H-44} L900 {H} Z;M0 {H} L0 {H-40} Q 225 {H-80} 450 {H-40} T 900 {H-40} L900 {H} Z" dur="7s" repeatCount="indefinite"/></path></g>
<text x="40" y="74" font-family="{SERIF}" font-size="46" fill="{CREAM}">A neural network, learning live.</text>
<text x="42" y="104" font-family="{SANS}" font-size="16" fill="#aab1d6">Orange lines are positive weights, blue are negative. Open the lesson and pick the spiral.</text>
{edges}{dots}
<g transform="translate(0 0)"><rect x="672" y="126" width="190" height="94" fill="url(#m)" rx="6" opacity=".92"/>{sp.replace('cy="150','cy="151')}</g>
<g><rect x="672" y="236" width="190" height="130" rx="6" fill="{NAVY}" opacity=".55"/><text x="684" y="258" font-family="{MONO}" font-weight="500" font-size="12" letter-spacing="2" fill="{GOLD}">LOSS</text>
<path d="M684 346 C 710 284, 735 334, 760 302 S 800 310, 826 286 S 850 288, 852 282" fill="none" stroke="#ff7a35" stroke-width="2.4" stroke-linecap="round" stroke-dasharray="320" stroke-dashoffset="320"><animate attributeName="stroke-dashoffset" values="320;0;0;320" keyTimes="0;.55;.9;1" dur="8s" repeatCount="indefinite"/></path></g>
</g><rect x="1" y="1" width="{W-2}" height="{H-2}" rx="15" fill="none" stroke="{CREAM}" stroke-opacity=".25" stroke-width="2"/></svg>'''
    write('neural.svg',svg)

# ---------- TORKVIK YARD (real 3D screenshot, kenburns + scan light)
def yard():
    W,H=900,470
    img,_=jpeg(f'{G}/torkvik.png',1000,66,crop=(430,215,1280,690))
    css=font_css('Instrument Serif','InstrumentSerif-italic-400.ttf','Gate to dock, on the cameras you already have.','400','italic')+font_css('IBM Plex Mono','IBMPlexMono-normal-500.ttf','TORKVIK · 3D YARD · LIVE ON THE WEB',500)
    svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Torkvik's 3D truck yard, seen from above.">
<style>{css}</style><defs><clipPath id="r"><rect width="{W}" height="{H}" rx="16"/></clipPath>
<linearGradient id="d" x1="0" y1="0" x2="0" y2="1"><stop offset=".45" stop-color="{NAVY}" stop-opacity="0"/><stop offset="1" stop-color="{NAVY}" stop-opacity=".92"/></linearGradient>
<linearGradient id="s" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".22"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>
<g clip-path="url(#r)"><image href="data:image/jpeg;base64,{img}" x="-30" y="-20" width="{W+60}" height="{H+40}" preserveAspectRatio="xMidYMid slice"><animateTransform attributeName="transform" type="translate" values="0 0;-22 -10;0 0" dur="22s" repeatCount="indefinite"/></image>
<rect width="{W}" height="{H}" fill="url(#d)"/>
<g transform="skewX(-16)"><rect x="-200" y="0" width="130" height="{H}" fill="url(#s)"><animate attributeName="x" values="-200;1000;1000" keyTimes="0;.5;1" dur="9s" repeatCount="indefinite"/></rect></g>
<rect x="40" y="368" width="34" height="3" rx="1.5" fill="{GOLD}"/><text x="86" y="374" font-family="{MONO}" font-weight="500" font-size="13" letter-spacing="2.2" fill="{GOLD}">TORKVIK · 3D YARD · LIVE ON THE WEB</text>
<text x="40" y="424" font-family="{SERIF}" font-style="italic" font-size="44" fill="{CREAM}">Gate to dock, on the cameras you already have.</text></g>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="15" fill="none" stroke="{CREAM}" stroke-opacity=".25" stroke-width="2"/></svg>'''
    write('yard.svg',svg)

# ---------- COMMIT SEA
def contrib():
    import subprocess
    q='query{user(login:"sxrxvxnn"){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}'
    r=subprocess.run(['gh','api','graphql','-f','query='+q],capture_output=True,text=True,check=True).stdout
    return json.loads(r)['data']['user']['contributionsCollection']['contributionCalendar']

def commits():
    d=contrib(); days=[x for w in d['weeks'] for x in w['contributionDays']]
    W,H=1100,400; n=len(days); left=40; right=40; bw=(W-left-right)/n
    mx=max(x['contributionCount'] for x in days)
    css=font_css('Instrument Serif','InstrumentSerif-normal-400.ttf','0123456789,')+font_css('Instrument Sans','InstrumentSans-normal-400.ttf','contributions in the last year',400)+font_css('IBM Plex Mono','IBMPlexMono-normal-500.ttf','JANFEBMARAPRMAYJUNJULAUGSEPOCTNOVDEC ',500)
    base=300; bars=''
    weeks=d['weeks']; nw=len(weeks); bw=(W-left-right)/nw
    tot=[sum(x['contributionCount'] for x in w['contributionDays']) for w in weeks]; mxw=max(tot)
    for i,(w,c) in enumerate(zip(weeks,tot)):
        px=left+i*bw; hgt=6 if c==0 else 14+(c/mxw)**0.65*186
        t=c/mxw; col=GOLD if t>.6 else (ORANGE if t>.28 else ('#7d8bd6' if c>0 else '#3a4a9f'))
        ph=-(i%26)/26*4
        bars+=f'<rect x="{px+1.5:.1f}" y="{base-hgt:.1f}" width="{bw-3:.1f}" height="{hgt:.1f}" rx="{(bw-3)/2:.1f}" fill="{col}" opacity="{1 if c else .5}" style="transform-box:fill-box;transform-origin:50% 100%"><animateTransform attributeName="transform" type="scale" values="1 1;1 {1.10 if c else 1.0};1 1" dur="4s" begin="{ph:.2f}s" repeatCount="indefinite" additive="sum"/></rect>'
    # months
    months=''
    last=None
    for i,w in enumerate(weeks):
        x=w['contributionDays'][0]; m=x['date'][5:7]
        if m!=last:
            months+=f'<text x="{left+i*bw:.0f}" y="{base+34}" font-family="{MONO}" font-weight="500" font-size="12" letter-spacing="1.6" fill="#aab1d6">{["JAN","FEB","MAR","APR","MAY","JUN","JUL","AUG","SEP","OCT","NOV","DEC"][int(m)-1]}</text>'
        last=m
    def wave(y,amp,per,col,op,dur,rev=False):
        k=int(W/per)+4; dd=f'M{-per*2} {y}'+(f' q {per/4:.1f} {-amp} {per/2:.1f} 0 t {per/2:.1f} 0'*k)+f' V {H} H{-per*2} Z'
        a,b=(per,0) if rev else (0,per)
        return f'<path d="{dd}" fill="{col}" opacity="{op}"><animateTransform attributeName="transform" type="translate" from="{a} 0" to="{b} 0" dur="{dur}s" repeatCount="indefinite"/></path>'
    total=f"{d['totalContributions']:,}"
    koi_path=f'M-120 {base+12} C 250 {base-30}, 500 {base+40}, 760 {base-6} S 1150 {base+30}, 1300 {base+6} C 1000 {base+60}, 600 {base-20}, 300 {base+30} S -60 {base+50}, -120 {base+12}'
    svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{total} contributions in the last year, drawn as a sea of ink bars with a koi swimming through.">
<style>{css}</style><defs><clipPath id="r"><rect width="{W}" height="{H}" rx="16"/></clipPath><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{NAVY}"/><stop offset="1" stop-color="#1b2672"/></linearGradient></defs>
<g clip-path="url(#r)"><rect width="{W}" height="{H}" fill="url(#g)"/>
{snow(W,H,40,seed=9)}
<text x="40" y="72" font-family="{SERIF}" font-size="76" fill="{CREAM}">{total}</text>
<text x="{40+len(total)*34+18}" y="72" font-family="{SANS}" font-size="20" fill="#c9cde8">contributions in the last year</text>
{bars}
{wave(base+6,10,120,'#27379a',.9,11)}
<g><animateMotion path="{koi_path}" dur="26s" repeatCount="indefinite" rotate="auto"/>{koi(0.9)}</g>
{wave(base+22,12,160,INK,.96,15,True)}
{months}
</g><rect x="1" y="1" width="{W-2}" height="{H-2}" rx="15" fill="none" stroke="{CREAM}" stroke-opacity=".25" stroke-width="2"/></svg>'''
    write('commits.svg',svg)

if __name__=='__main__':
    commits()
