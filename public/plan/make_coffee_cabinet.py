"""서울 라운지 커피장 제작도(2026-12-09): 정면도 · 단면도 · 평면도를 한 장의 SVG로 그린다.
치수는 make_seoul.py의 커피장(통로 쪽을 보는 방향)과 같다. 단위 mm.
실행: python3 public/plan/make_coffee_cabinet.py → public/download/coffee-cabinet.svg (PNG는 Chrome 헤드리스로 만든다)"""
from pathlib import Path

S = 0.3                      # 1mm = 0.3px
W, H = 1640, 1290
out = []
a = out.append
FONT = "font-family=\"'Apple SD Gothic Neo','Noto Sans KR',sans-serif\""
LINE = 'fill="none" stroke="#2b2622" stroke-width="1.6"'
THIN = 'fill="none" stroke="#2b2622" stroke-width="0.9"'
DASH = 'fill="none" stroke="#6b6259" stroke-width="1" stroke-dasharray="6 4"'
WOOD, BODY, TOP, COLF = '#d8b48a', '#efe9df', '#fbf8f2', '#c9c2b6'


def t(x, y, s, size=13, anchor='middle', weight='400', fill='#2b2622', rot=None):
    r = f' transform="rotate({rot} {x:.1f} {y:.1f})"' if rot else ''
    a(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" fill="{fill}" {FONT}{r}>{s}</text>')


def nofill(style): return style.replace('fill="none" ', '')


def box(x, y, w, h, fill='none', style=LINE, extra=''):
    a(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}" {nofill(style)} {extra}/>')


def dimh(x1, x2, y, label, off=0):
    """가로 치수선"""
    a(f'<line x1="{x1:.1f}" y1="{y:.1f}" x2="{x2:.1f}" y2="{y:.1f}" stroke="#2f6b4f" stroke-width="0.9"/>')
    for x in (x1, x2):
        a(f'<line x1="{x:.1f}" y1="{y - 6:.1f}" x2="{x:.1f}" y2="{y + 6:.1f}" stroke="#2f6b4f" stroke-width="0.9"/>')
        a(f'<line x1="{x - 4:.1f}" y1="{y + 4:.1f}" x2="{x + 4:.1f}" y2="{y - 4:.1f}" stroke="#2f6b4f" stroke-width="1.4"/>')
    t((x1 + x2) / 2, y - 5 + off, label, 12, fill='#2f6b4f', weight='600')


def dimv(x, y1, y2, label, side=-1):
    """세로 치수선. side -1: 글자를 선 왼쪽에"""
    a(f'<line x1="{x:.1f}" y1="{y1:.1f}" x2="{x:.1f}" y2="{y2:.1f}" stroke="#2f6b4f" stroke-width="0.9"/>')
    for y in (y1, y2):
        a(f'<line x1="{x - 6:.1f}" y1="{y:.1f}" x2="{x + 6:.1f}" y2="{y:.1f}" stroke="#2f6b4f" stroke-width="0.9"/>')
        a(f'<line x1="{x - 4:.1f}" y1="{y + 4:.1f}" x2="{x + 4:.1f}" y2="{y - 4:.1f}" stroke="#2f6b4f" stroke-width="1.4"/>')
    t(x + side * 6, (y1 + y2) / 2 + 4, label, 12, anchor='end' if side < 0 else 'start', fill='#2f6b4f', weight='600')


a(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
a(f'<rect width="{W}" height="{H}" fill="#ffffff"/>')
a('<defs><pattern id="hatch" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
  '<line x1="0" y1="0" x2="0" y2="8" stroke="#8a8178" stroke-width="1.2"/></pattern></defs>')
t(40, 46, '서울 라운지 커피장 제작도', 26, 'start', '700')
t(40, 74, '단위 mm · 천장 2,400 기준 · 2026-12-09 · 현장 실측 후 확정', 14, 'start', fill='#6b6259')

# ── 1. 정면도: 통로(동쪽)에서 본 모습. 왼쪽이 기둥(남), 오른쪽이 기둥과 유리벽 사이 틈(북) ──
X0, Y0 = 130, 150                       # 정면도 왼쪽 위(천장 선)
FL = Y0 + 2400 * S                      # 바닥 선
def ex(mm): return X0 + mm * S
def ez(mm): return FL - mm * S
t(X0 + 550 * S, Y0 - 34, '① 정면도 (통로 쪽에서 봄)', 17, weight='700')
a(f'<line x1="{X0 - 40}" y1="{FL:.1f}" x2="{ex(1100) + 40:.1f}" y2="{FL:.1f}" stroke="#2b2622" stroke-width="2.4"/>')
a(f'<line x1="{X0 - 40}" y1="{Y0:.1f}" x2="{ex(1100) + 40:.1f}" y2="{Y0:.1f}" stroke="#8a8178" stroke-width="1" stroke-dasharray="10 5"/>')
t(ex(1100) + 44, Y0 + 4, '천장', 12, 'start', fill='#6b6259')
# 기둥 마감판(상판 위 ~ 천장)
box(ex(0), ez(2400), 600 * S, 1500 * S, COLF)
t(ex(300), ez(2150), '기둥 마감판 (두께 20)', 12, fill='#4a433c')
# 사인 46 × 13cm, 가운데 높이 1,550
box(ex(300 - 230), ez(1550 + 65), 460 * S, 130 * S, '#3a2a20', THIN)
t(ex(300), ez(1550) + 4, 'COFFEE &amp; TEA', 12, weight='700', fill='#d9b46a')
# 오른쪽: 상부장, 니치, 하부장
box(ex(600), ez(2400), 500 * S, 600 * S, BODY)
t(ex(850), ez(2100), '상부장', 14, weight='600')
t(ex(850), ez(2100) + 18, '문 1짝', 12, fill='#6b6259')
a(f'<circle cx="{ex(640):.1f}" cy="{ez(1860):.1f}" r="2.5" fill="#2b2622"/>')
box(ex(600), ez(1800), 500 * S, 900 * S, WOOD)
t(ex(850), ez(1750), '머신 니치 (뒤판 우드)', 12, weight='600')
box(ex(680), ez(1500), 340 * S, 600 * S, 'none', DASH)                       # 머신 자리(예시)
t(ex(850), ez(1200), '커피머신', 12, fill='#6b6259')
t(ex(850), ez(1200) + 16, '폭 약 340', 11, fill='#6b6259')
t(ex(850), ez(1200) + 32, '물통·원두 직접 채움', 11, fill='#6b6259')

# 상판, 하부장, 걸레받이
box(ex(0), ez(900), 1100 * S, 30 * S, TOP)
box(ex(0), ez(870), 600 * S, 770 * S, BODY)
box(ex(600), ez(870), 500 * S, 770 * S, BODY)
for cx in (560, 640):
    a(f'<line x1="{ex(cx):.1f}" y1="{ez(820):.1f}" x2="{ex(cx):.1f}" y2="{ez(700):.1f}" stroke="#2b2622" stroke-width="2.4"/>')
t(ex(300), ez(470), '하부장', 14, weight='600')
t(ex(300), ez(470) + 18, '문 1짝 · 깊이 300', 12, fill='#6b6259')
t(ex(850), ez(470), '하부장', 14, weight='600')
t(ex(850), ez(470) + 18, '문 1짝 · 깊이 900', 12, fill='#6b6259')
box(ex(10), ez(100), 1080 * S, 100 * S, '#b9ad9c', THIN)
# 치수
dimh(ex(0), ex(600), Y0 - 12, '600 (기둥 앞)')
dimh(ex(600), ex(1100), Y0 - 12, '500')
dimh(ex(0), ex(1100), FL + 34, '1,100', 30)
R = ex(1100) + 26
dimv(R, ez(100), ez(0), '100 걸레받이', 1)
dimv(R, ez(870), ez(100), '770', 1)
dimv(R + 56, ez(900), ez(0), '900 상판 높이', 1)
dimv(R, ez(1800), ez(900), '900 니치', 1)
dimv(R, ez(2400), ez(1800), '600 상부장', 1)
dimv(X0 - 26, ez(1550), ez(0), '1,550 사인 가운데')

# ── 2. 단면도 A-A: 니치 칸을 남쪽에서 자른 모습. 왼쪽(서)이 뒤, 오른쪽(동)이 통로 ──
SX, SY = 720, 150
SF = SY + 2400 * S
def sx(mm): return SX + mm * S          # 0 = 뒤쪽 끝(기둥 서쪽 면 선), 900 = 상판 앞선
def sz(mm): return SF - mm * S
t(sx(450), SY - 34, '② 단면도 A-A (깊이)', 17, weight='700')
a(f'<line x1="{sx(-60):.1f}" y1="{SF:.1f}" x2="{sx(1000):.1f}" y2="{SF:.1f}" stroke="#2b2622" stroke-width="2.4"/>')
a(f'<line x1="{sx(-60):.1f}" y1="{SY:.1f}" x2="{sx(1000):.1f}" y2="{SY:.1f}" stroke="#8a8178" stroke-width="1" stroke-dasharray="10 5"/>')
box(sx(0), sz(1000), 300 * S, 130 * S, 'url(#hatch)', THIN)                   # 니치 뒤 870~1,000: 막음
box(sx(0), sz(2400), 300 * S, 1400 * S, '#f3e6d2', THIN)                      # 니치 뒤 위: 양말 수납장(서쪽에서 엶)
for zz in (1470, 1940):
    a(f'<line x1="{sx(0):.1f}" y1="{sz(zz):.1f}" x2="{sx(300):.1f}" y2="{sz(zz):.1f}" stroke="#8a6a3f" stroke-width="1"/>')
t(sx(150), sz(1720), '수납장', 12, weight='600', fill='#8a6a3f')
t(sx(150), sz(1720) + 16, '부직포 양말', 11, fill='#8a6a3f')
t(sx(150), sz(1720) + 32, '(서쪽에서 엶)', 11, fill='#8a6a3f')
dimv(sx(-110), sz(2400), sz(1000), '1,400')
box(sx(300), sz(2400), 320 * S, 600 * S, BODY)                                # 상부장
t(sx(460), sz(2100) + 4, '상부장', 12, weight='600')
box(sx(300), sz(1800), 6, 900 * S, WOOD, THIN)                                # 니치 뒤판
box(sx(330), sz(1500), 400 * S, 600 * S, 'none', DASH)                        # 머신(예시)
t(sx(530), sz(1200), '머신', 12, fill='#6b6259')
box(sx(300), sz(900), 600 * S, 30 * S, TOP)
a(f'<rect x="{sx(330):.1f}" y="{sz(900):.1f}" width="{60 * S:.1f}" height="{30 * S:.1f}" fill="#2b2622"/>')   # 전선 구멍 Ø60
t(sx(410), sz(900) - 8, '전선 구멍 Ø60', 11, 'start', fill='#c8553d', weight='600')
box(sx(0), sz(870), 900 * S, 770 * S, BODY)
a(f'<line x1="{sx(0):.1f}" y1="{sz(480):.1f}" x2="{sx(900):.1f}" y2="{sz(480):.1f}" stroke="#2b2622" stroke-width="1"/>')   # 선반
box(sx(0), sz(100), 840 * S, 100 * S, '#b9ad9c', THIN)
t(sx(450), sz(680), '하부장 (깊이 900)', 13, weight='600')
t(sx(450), sz(680) + 16, '문 1짝 · 선반 1단 · 종이컵 줄', 11, fill='#6b6259')
a(f'<line x1="{sx(600):.1f}" y1="{SY - 6:.1f}" x2="{sx(600):.1f}" y2="{SF + 6:.1f}" stroke="#c8553d" stroke-width="1" stroke-dasharray="5 4"/>')
t(sx(600) + 4, SF + 22, '기둥 동쪽 면', 11, 'start', fill='#c8553d')
t(sx(950), sz(1200), '통로 →', 13, 'start', fill='#6b6259')
dimh(sx(0), sx(300), SY - 12, '300')
dimh(sx(300), sx(620), SY - 12, '320')
dimh(sx(300), sx(900), SF + 50, '600 니치 깊이')
dimh(sx(0), sx(900), SF + 80, '900 오른쪽 하부장 깊이', 30)
dimh(sx(840), sx(900), sz(50) + 4, '60', 0)

# ── 3. 평면도: 위가 북(관리 1 유리벽) ──
PX, PY = 1130, 170
def px(mm): return PX + mm * S          # 0 = 기둥 서쪽 면
def py(mm): return PY + mm * S          # 0 = 유리벽
t(px(450), PY - 54, '③ 평면도 (위에서 봄)', 17, weight='700')
a(f'<rect x="{px(-200):.1f}" y="{py(-40):.1f}" width="{1300 * S:.1f}" height="{40 * S:.1f}" fill="#dff1f7" stroke="#7fb2c4"/>')
t(px(450), py(-40) - 6, '관리 1 유리벽', 12, fill='#4c7f91')
box(px(0), py(550), 600 * S, 600 * S, 'url(#hatch)')                           # 기둥
t(px(300), py(870), '기둥', 14, weight='700')
t(px(300), py(870) + 16, '600 × 600', 11, fill='#4a433c')
box(px(0), py(50), 300 * S, 500 * S, 'url(#hatch)', THIN)                      # 막음
box(px(300), py(50), 600 * S, 500 * S, TOP)                                   # 오른쪽 칸 상판
a(f'<path d="M{px(600):.1f} {py(550):.1f} H{px(900):.1f} V{py(1050):.1f} A{100 * S:.1f} {100 * S:.1f} 0 0 1 {px(800):.1f} {py(1150):.1f} H{px(600):.1f} Z" fill="{TOP}" {nofill(LINE)}/>')
box(px(300), py(50), 320 * S, 500 * S, 'none', DASH)                           # 상부장(위)
t(px(460), py(300), '상부장(위)', 11, fill='#6b6259')
t(px(150), py(170), '양말 수납(위)', 11, fill='#8a6a3f', weight='600')
t(px(150), py(170) + 15, '← 서쪽에서 엶', 10, fill='#8a6a3f')
t(px(760), py(330), '니치', 12, weight='600')
a(f'<circle cx="{px(360):.1f}" cy="{py(110):.1f}" r="{30 * S:.1f}" fill="#2b2622"/>')   # 전선 구멍 Ø60(상판 뒤 구석)
t(px(400), py(118), 'Ø60', 10, 'start', fill='#c8553d', weight='600')
t(px(750), py(870), '상판', 12, weight='600')
t(px(905) + 10, py(1080), 'R100', 11, 'start', fill='#2f6b4f', weight='600')
a(f'<line x1="{px(1000):.1f}" y1="{py(600):.1f}" x2="{px(930):.1f}" y2="{py(600):.1f}" stroke="#2b2622" stroke-width="1.4" marker-end="url(#ar)"/>')
a('<defs><marker id="ar" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8 Z" fill="#2b2622"/></marker></defs>')
t(px(1000) + 4, py(600) + 4, '정면도', 11, 'start')
a(f'<line x1="{px(-100):.1f}" y1="{py(300):.1f}" x2="{px(1000):.1f}" y2="{py(300):.1f}" stroke="#c8553d" stroke-width="1" stroke-dasharray="8 4 2 4"/>')
t(px(1000) + 6, py(300) + 5, 'A', 14, 'start', '700', '#c8553d')
dimh(px(0), px(300), py(1150) + 34, '300')
dimh(px(300), px(600), py(1150) + 34, '300')
dimh(px(600), px(900), py(1150) + 34, '300')
dimh(px(0), px(900), py(1150) + 64, '900 (기둥 서쪽 면 ~ 상판 앞선)')
dimv(px(-40), py(0), py(50), '50')
dimv(px(-40), py(50), py(550), '500')
dimv(px(-40), py(550), py(1150), '600')

# ── 메모 ──
NX, NY = 1100, 620
box(NX, NY, 500, 640, '#faf7f1', 'fill="none" stroke="#c9c2b6" stroke-width="1"')
notes = [
    ('마감·재질', 700),
    ('· 문·몸통: 베이지 무광 도장 (참고 사진)', 400),
    ('· 상판: 인조대리석 또는 세라믹 30T, 남쪽 앞 모서리 R100', 400),
    ('· 니치 뒤판: 우드', 400),
    ('· 니치 안쪽 폭 최대한 넓게, 옆판은 얇게 (슬림 정수기 자리)', 400),
    ('· 기둥 동쪽 면: 상판 위~천장 마감판 20T', 400),
    ('· 기둥 남쪽(홀)·서쪽(발마사지) 면: 바닥~천장 마감판만, 비워 둠', 400),
    ('설비', 700),
    ('· 머신: 전자동, 물통·원두 직접 채움 (급수·배수 공사 없음)', 400),
    ('· 콘센트 2구: 오른쪽 하부장 안 뒤쪽', 400),
    ('· 전기선 인입 구멍 Ø50: 뒤판 또는 바닥판 뒤 구석 (전기 기사와 맞춤)', 400),
    ('· 오른쪽 하부장 뒤판은 나사 고정 (나중에 정수기 배관용으로 떼기)', 400),
    ('· 상판 뒤 구석 전선 구멍 Ø60 + 마감 캡 → 코드를 장 안으로', 400),
    ('· 머신 자리 아래 칸막이판으로 받침 (머신 약 20kg)', 400),
    ('현장 실측 후 확정', 700),
    ('· 기둥 ~ 유리벽 실제 폭 (도면 550, 장 500)', 400),
    ('· 천장 높이 (도면 2,400)', 400),
    ('· 커피머신 기종 크기 → 니치 높이·깊이 조정', 400),
    ('니치 뒤 수납장 (발마사지 쪽에서 엶)', 700),
    ('· 폭 500 × 깊이 300 × 높이 1,400 (바닥에서 1,000~2,400)', 400),
    ('· 문 1짝(500), 경첩은 유리벽 쪽 · 선반 2단 · 부직포 양말 보관', 400),
    ('· 아래는 통로 쪽 하부장이 깊이 900으로 뒤까지 들어옴 (문 1짝, 선반 1단)', 400),
]
yy = NY + 32
for s_, w_ in notes:
    if w_ == 700 and yy > NY + 40:
        yy += 8
    t(NX + 20, yy, s_, 15 if w_ == 700 else 13, 'start', str(w_))
    yy += 26

a('</svg>')
dst = Path(__file__).resolve().parents[1] / 'download' / 'coffee-cabinet.svg'
dst.write_text('\n'.join(out), encoding='utf-8')
print(dst)
