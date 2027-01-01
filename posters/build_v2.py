import math
rays=''
for i in range(40):
    a=i*9+(i%3)*1.6; w=1.2+(i*7%5)*.55; r0=430+(i*53%170)
    c=lambda r,d:f"{540+r*math.cos(math.radians(d)):.0f},{520+r*math.sin(math.radians(d)):.0f}"
    rays+=f'<polygon points="{c(r0,a)} {c(1300,a-w)} {c(1300,a+w)}"/>'
def person(x,suit,dark,hair,item):
    return f'''<g transform="translate({x},0)">
<path d="M-88 330V226q0-46 46-56l42-10 42 10q46 10 46 56V330z" fill="{suit}"/>
<path d="M-24 164 0 206 24 164 20 140H-20z" fill="#fff"/><path d="M-17 128h34v34q-17 18-34 0z" fill="#EFB592"/>
<path d="M-24 162-40 176-10 232 0 206zM24 162 40 176 10 232 0 206z" fill="{dark}"/>
{hair}{item}</g>'''
face='''<circle cx="-50" cy="92" r="11" fill="#F8C9A8"/><circle cx="50" cy="92" r="11" fill="#F8C9A8"/>
<path d="M-50 70q0-42 50-42t50 42v24q0 50-50 50t-50-50z" fill="#F8C9A8"/>
<circle cx="-19" cy="92" r="5.5" fill="#2A2350"/><circle cx="19" cy="92" r="5.5" fill="#2A2350"/>
<path d="M-28 77q9-6 18 0M10 77q9-6 18 0" stroke="#2A2350" stroke-width="4" fill="none" stroke-linecap="round"/>
<path d="M-15 112q15 17 30 0z" fill="#fff" stroke="#B4533F" stroke-width="3" stroke-linejoin="round"/>
<circle cx="-33" cy="107" r="7" fill="#F49C86" opacity=".55"/><circle cx="33" cy="107" r="7" fill="#F49C86" opacity=".55"/>'''
h1='<path d="M-58 176q-16-60-8-112Q-58 8 0 8t66 56q8 52-8 112z" fill="#3A2A5E"/><path d="M-17 128h34v36q-17 18-34 0z" fill="#EFB592"/>'+face+'<path d="M-54 82q0-60 54-60t54 60q-20-6-30-30-26 26-78 30z" fill="#3A2A5E"/>'
h2=face+'<path d="M-55 84Q-64 12-4 10q66-4 59 74-10-10-12-28-44 6-62-10-18 10-26 10-2 18-10 28z" fill="#2A2350"/>'
laptop='''<rect x="-62" y="238" width="124" height="82" rx="9" fill="#E9ECFF" stroke="#2A2350" stroke-width="5"/>
<path d="M-14 264-30 279-14 294M14 264 30 279 14 294M5 260-5 298" stroke="#4F46C8" stroke-width="6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
<circle cx="-62" cy="290" r="15" fill="#F8C9A8"/><circle cx="62" cy="290" r="15" fill="#F8C9A8"/>'''
remote='''<path d="M-26 250V222M26 250V222" stroke="#2A2350" stroke-width="5" stroke-linecap="round"/><rect x="-52" y="248" width="104" height="56" rx="16" fill="#2A2350"/>
<circle cx="-24" cy="274" r="11" fill="#FFCB2E"/><circle cx="24" cy="274" r="11" fill="#FFCB2E"/><circle cx="-56" cy="280" r="15" fill="#F8C9A8"/><circle cx="56" cy="280" r="15" fill="#F8C9A8"/>'''
people=person(95,'#FFCB2E','#E3A800',h1,laptop)+person(283,'#8FB4FF','#5F8AE8',h2,remote)
drone='''<svg class="drone" viewBox="0 0 220 110"><g stroke="#2A2350" stroke-linecap="round" stroke-linejoin="round" fill="none"><path d="M38 34 88 56M182 34 132 56" stroke-width="10"/><path d="M38 34V22M182 34V22" stroke-width="8"/><path d="M4 20H72M148 20H216" stroke-width="7" stroke="#6C7BE0"/><path d="M88 80 74 102M132 80 146 102M62 102H86M134 102H158" stroke-width="6"/></g><rect x="74" y="42" width="72" height="42" rx="18" fill="#FFCB2E" stroke="#2A2350" stroke-width="6"/><circle cx="110" cy="64" r="11" fill="#2A2350"/><circle cx="114" cy="60" r="3.5" fill="#fff"/></svg>'''
sh=','.join(f'{i*.55:.1f}px {i}px 0 #2E2788' for i in range(1,23))
html=f'''<!DOCTYPE html><html lang="ko"><meta charset="utf-8"><title>2027 방과후 강사 모집</title><style>
@font-face{{font-family:P;src:url(../fonts/PretendardVariable.woff2);font-weight:100 900}}
*{{box-sizing:border-box;margin:0}}
body{{width:1080px;height:1350px;position:relative;overflow:hidden;font-family:P;color:#231D5C;word-break:keep-all;background:radial-gradient(circle at 540px 520px,#fff 0 22%,#D9E2FF 62%,#B9C5FB)}}
body>*{{position:absolute}}
.rays{{inset:0;fill:#8E9BF0;opacity:.5}}
.brand{{top:52px;width:100%;text-align:center;font-size:36px;font-weight:800;letter-spacing:-.02em}}
.brand i{{display:inline-block;width:3px;height:28px;background:#231D5C;opacity:.35;margin:0 18px -2px}}
.sub{{top:122px;width:100%;text-align:center;font-size:88px;font-weight:900;letter-spacing:-.045em;line-height:1.2}}
.g{{font-size:335px;line-height:1;font-weight:900;color:#5B50E0;text-shadow:{sh};width:335px;text-align:center}}
.people{{left:365px;top:597px;width:350px;height:306px}}
.drone{{left:842px;top:262px;width:196px;transform:rotate(8deg)}}
.panel{{left:48px;right:48px;top:902px;height:324px;background:#fff;border-radius:32px;padding:36px 44px;box-shadow:0 10px 0 #A9B4F2}}
.chips{{display:grid;grid-template-columns:repeat(4,1fr);gap:16px}}
.chips b{{background:#5B50E0;color:#fff;border-radius:18px;font-size:48px;font-weight:800;letter-spacing:-.02em;height:96px;display:grid;place-items:center}}
dl{{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:34px;text-align:center;line-height:1.25}}dl div+div{{border-left:3px solid #D5DAFA}}
dt{{font-size:34px;font-weight:700;color:#5B50E0}}dd{{font-size:56px;font-weight:900;letter-spacing:-.03em}}
.cta{{left:0;right:0;bottom:0;height:88px;background:#2E2788;color:#fff;display:grid;place-items:center;font-size:40px;font-weight:700;letter-spacing:-.02em}}
</style>
<svg class="rays" viewBox="0 0 1080 1350">{rays}</svg>
<div class="brand">한국엑스퍼트교육원<i></i>강사잇다</div>
<div class="sub">2027년 방과후 강사님을</div>
<div class="g" style="left:198px;top:238px">찾</div><div class="g" style="left:520px;top:238px">습</div>
<div class="g" style="left:40px;top:576px">니</div><div class="g" style="left:692px;top:576px">다</div>
{drone}
<svg class="people" viewBox="0 0 378 330">{people}</svg>
<div class="panel"><div class="chips"><b>AI</b><b>코딩</b><b>컴퓨터</b><b>드론</b></div>
<dl><div><dt>활동 지역</dt><dd>부산·경남</dd></div><div><dt>모집 기간</dt><dd>상시 모집</dd></div></dl></div>
<div class="cta">지원은 본문의 구글폼 링크에서</div></html>'''
open(__file__.replace('build_v2.py','threads-2027-afterschool-v2.html'),'w').write(html)
