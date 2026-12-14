# Draws assets/card.svg (dark) and assets/card-light.svg from the contribution data. Run by .github/workflows/commits.yml.
import os
D = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(D, "card_template.py")).read()
def make(light):
    s = src
    hdr = "TXT=%s; ACC=%s; OUTNAME=%s\n" % (("INK", "'#d4440f'", "'card-light.svg'") if light else ("CREAM", "GOLD", "'card.svg'"))
    s = s.replace("W=1000; H=1086", hdr + "W=1000; H=1086")
    s = s.replace('font-size="32" fill="{CREAM}">S</text>', 'font-size="32" fill="#f3ecd8">S</text>').replace('font-size="24" fill="{CREAM}">{k}</text>', 'font-size="24" fill="#f3ecd8">{k}</text>')
    s = s.replace('<rect width="46" height="46" rx="7" fill="{VERM}" stroke="{CREAM}"', '<rect width="46" height="46" rx="7" fill="{VERM}" stroke="#f3ecd8"')
    s = s.replace("else CREAM", "else TXT").replace("{CREAM}", "{TXT}").replace("{GOLD}", "{ACC}")
    s = s.replace("open(f'{OUT}/card.svg','w')", "open(f'{OUT}/'+OUTNAME,'w')")
    if light:
        s = s.replace("EMPTY='#1e2868'", "EMPTY='#ddd1b3'")
        s = s.replace('<stop offset="0" stop-color="#121a52"/><stop offset="1" stop-color="{NAVY}"/>', '<stop offset="0" stop-color="#f6eed9"/><stop offset="1" stop-color="#eadfc4"/>')
        s = s.replace('stop-color="#02030f" stop-opacity=".45"', 'stop-color="#7a5a20" stop-opacity=".14"').replace('fill="#04061a" opacity=".65"', 'fill="#101a45" opacity=".9"')
        s = s.replace('filter="url(#gr)" opacity=".07"', 'filter="url(#gr)" opacity=".05"').replace('stroke-opacity=".92" stroke-width="2"/>', 'stroke-opacity=".95" stroke-width="2.5"/>')
        s = s.replace('<feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 1.2 -.1"/>', '<feColorMatrix values="0 0 0 0 .2  0 0 0 0 .15  0 0 0 0 .05  0 0 0 1.2 -.1"/>')
    return s
for light in (False, True):
    exec(compile(make(light), "card", "exec"), {"__name__": "card", "__file__": os.path.join(D, "card_template.py")})
