"""매장 평면도를 SVG로 만든다. 4안 = 실제 도면(2026-11-26 레이아웃).

좌표는 reference/actual/daejeon_3d_261126.html 의 2층 데이터를 그대로 옮긴 actual-2f.json 에서 읽는다.
원본은 원점이 도면 좌하단이고 y가 위쪽이다. SVG는 y가 아래쪽이라 Y = TOP - y 로 뒤집는다.
2층에서 고객 구역은 왼쪽 약 16.5m(VIP 라운지와 관리실)뿐이고 오른쪽은 사무 구역이다. 이 도면은 고객 구역을 그린다.

1~3안은 _old/ 폴더에 있다. 앱(src/lib/views.ts)이 이 SVG를 줄 단위로 읽으므로 요소를 한 줄에 하나씩 쓴다.
"""
import json, os, re, sys
VARIANT = sys.argv[1] if len(sys.argv) > 1 else 'cafe'   # cafe = 카페 라운지, sales = 판매 라운지
HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, 'actual-2f.json'), encoding='utf-8'))
TOP = 17.45
XMAX = 19.9          # 고객 구역 + 경계 너머 사무 구역 한 줄까지만 그린다
# 2026-11-27 실측: 관리실 1~3 깊이 3.7m, 복도 1.2m, 복도에서 EV 홀 벽까지 5.8m(관리실 문 벽부터 7.0m).
# 받은 도면(3.47 / 1.21 / 7.17)을 구간별로 늘이고 줄인다. EV 홀 벽 아래(남쪽)는 1.15m 위로 당긴다.
def F(v):
    if v <= 3.47: return round(v * 3.7 / 3.47, 3)
    if v <= 4.68: return round(3.7 + (v - 3.47) * 1.2 / 1.21, 3)
    if v <= 11.85: return round(4.9 + (v - 4.68) * 5.8 / 7.17, 3)
    return round(v - 1.15, 3)
def Y(y): return F(TOP - y)
o = []
a = o.append
VB = (-1.6, -2.4, 25.2, 23.6)
a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{VB[0]} {VB[1]} {VB[2]} {VB[3]}" width="1512" height="1416" font-family="\'Apple SD Gothic Neo\',\'Noto Sans KR\',\'Malgun Gothic\',sans-serif">')
a(f'<rect x="-1.6" y="-2.4" width="{VB[2]}" height="{VB[3]}" fill="#ffffff"/>')
a('<text x="0" y="-1.5" font-size="0.6" font-weight="700" fill="#2b2622">토마톡 대전 2층 매장 평면도 (실제 도면)</text>')
a('<text x="0" y="-0.85" font-size="0.36" fill="#7a7068">2026-11-26 레이아웃을 2026-11-27 실측(관리실 3.7m, 복도 1.2m, 그 아래 5.8m)에 맞추고 손 스케치를 반영했다. 왼쪽이 고객 구역, 오른쪽은 사무 구역이다.</text>')

FILL = {'skin': '#efe3d3', 'path': '#f1ece4', 'wc': '#e3e9ee', 'circ': '#e2e2e2', 'core': '#e4e4e4',
        'office': '#e6eaf0', 'meeting': '#e6eaf0', 'void': '#eef1ee'}
CUR = 'fill="none" stroke="#b08d57" stroke-width="0.07" stroke-dasharray="0.18 0.12"'
FUR = 'fill="#fff" stroke="#8a7d70" stroke-width="0.04"'
DSP = 'fill="#f3d9a8" stroke="#a9812f" stroke-width="0.04"'

# 발마사지·커피바·TV·좌석을 넣으려고 실제 도면에서 빼거나 옮기는 것 (2026-11-26 제안)
REMOVE = {'아일랜드 매대1', '아일랜드 매대2', '윈도 진열대', '테스터 바', '결제 카운터', '대기 소파'}
if VARIANT == 'sales':   # 판매 라운지: 받은 도면의 아일랜드 매대와 테스터 바를 그대로 둔다
    REMOVE = {'윈도 진열대', '결제 카운터', '대기 소파'}
# 2026-11-27 손 스케치 반영: 관리동(린넨·소독·재고)은 왼쪽 아래 그대로, 서쪽 끝에 세탁실. 파우더룸은 같은 자리에서 1.6 × 2.4m.
# 발마사지를 빼고 결제·상담 데스크를 둔다. 자동문은 1.0m로 줄이고 나머지는 벽. 관리실 4는 그대로, 문만 동쪽 끝으로.
REMOVE |= {'파우더룸', '벽면 진열장', '발코니'}   # 받은 도면의 벽면 진열장(D450) 대신 아래에서 복도 벽을 새로 그린다
zones = [z for z in D['zones'] if z['x'] < XMAX and z['n'] not in REMOVE]
# 관리실 1~3: 문을 복도 쪽 벽 가운데로 옮기고 미닫이로 한다. 방 안 가구는 아래에서 새로 그린다(손 스케치)
zones = [z for z in zones if not re.match(r'(베드|미용기기|매니저 의자)[1-4]-|(세면대|커튼)[1-4]$', z['n'])]
for z in zones:
    if z['n'] in ('관리실1', '관리실2', '관리실3'):
        z['doors'] = [{'side': 'S', 'at': 0.5, 'slide': True}]
    if z['n'] == '행정실':   # 2026-12-04 현장: 사무 구역 쪽 끝방은 벽과 문이 없어졌다. 관리동으로 쓴다(외곽선·문을 그리지 않는다)
        z['n'], z['g'], z['h'], z['doors'] = '관리동', 'skin', 0.06, []
    if z['n'] == '관리실4':   # 관리실 4도 문을 체험 대기 쪽 벽 가운데 미닫이로
        z['doors'] = [{'side': 'N', 'at': 0.5, 'slide': True}]
    if z['n'] == '린넨·소독·재고창고':   # 2026-12-03 현장 확인: 창고 벽이 파우더룸 벽과 한 줄이다 → 깊이 1.5m에서 2.4m로. 길이 5.4m
        z['y'], z['d'], z['w'], z['doors'] = TOP - 11.85, (11.85 - 9.995) * 2.4 / 1.5, 5.4, [{'side': 'N', 'at': 0.02}]   # 변환 후 깊이 1.5m   # 문은 받은 도면대로 서쪽 끝(x 0.1~1.0)
def rect(z, extra=''):
    w = min(z['w'], XMAX - z['x'])
    t, b = Y(z["y"] + z["d"]), Y(z["y"])
    return f'<rect x="{z["x"]}" y="{t}" width="{round(w,3)}" height="{round(b - t, 3)}" {extra}/>'
def poly(pts): return ' '.join(f'{min(x, XMAX)},{Y(y)}' for x, y in pts)

a('<defs><g id="cam"><path d="M0 0 L-0.5 -0.95 L0.5 -0.95 Z" fill="#e2622b" opacity="0.28"/><circle r="0.3" fill="#e2622b"/></g></defs>')

# 바닥: 고객 구역 슬래브
a(f'<polygon points="{poly(D["slab"])}" fill="#f6f1ea"/>')
lounge = next(z for z in zones if z['n'].startswith('VIP 라운지'))
a(f'<polygon points="{poly(lounge["poly"])}" fill="#f1e3cb"/>')   # 2026-12-04: 매장 바닥은 우드
for z in zones:
    if z['g'] in ('furn', 'outlet') or z['n'].startswith(('커튼', 'VIP 라운지', '구획벽', '유리 자동문', '윈도 진열대', '체험 대기', '파우더룸', '업무 라운지')):
        continue
    if 'poly' in z:
        a(f'<polygon points="{poly(z["poly"])}" fill="{FILL.get(z["g"], "#eee")}"/>')
    else:
        a(rect(z, f'fill="{"#f1e3cb" if z["n"].startswith("관리실 복도") else FILL.get(z["g"], "#eee")}"'))   # 복도도 매장과 같은 우드 바닥
a('<rect x="11.09" y="5.4" width="5.4" height="4.64" fill="#f1e3cb"/>')   # 체험 대기 (실측 좌표)
a('<rect x="5.4" y="8.3" width="1.6" height="2.4" fill="#f1e1e3"/>')

# 상담 테이블 2개는 뺀다. 체험 대기는 소파 위주로 채운다
zones = [z for z in zones if not z['n'].startswith('상담')]

# 가구
for z in zones:
    if z['n'].startswith('커튼'):
        a(f'<line x1="{z["x"]}" y1="{Y(z["y"])}" x2="{z["x"]}" y2="{Y(z["y"] + z["d"])}" {CUR}/>')
    elif z['g'] == 'furn':
        style = DSP if z['n'] in ('벽면 진열장', '윈도 진열대', '결제 카운터', '테스터 바') or z['n'].startswith('아일랜드') else FUR
        if z['n'].startswith('세면대'):
            style = 'fill="#d6e4ea" stroke="#5f7f8c" stroke-width="0.04"'
        rx = 0.2 if '의자' in z['n'] else 0.06
        if z['n'].startswith(('상담 테이블', '상담 의자')):
            rx = z['w'] / 2   # 상담 테이블과 의자는 원형
        a(rect(z, f'rx="{rx}" {style}'))

# ── 추가 제안: 실제 도면에 없던 것. 좌표는 SVG 기준(y 아래쪽) ──
ADD = 'stroke="#2f6b4f" stroke-width="0.05"'
a('<g id="proposed">')
# 복도 벽(2026-12-03): 두께를 0.45m에서 절반인 0.225m로 줄인다. 복도 쪽 면(y 4.9)은 그대로 두고 라운지가 0.225m 넓어진다.
# x 1.2~10.2, y 4.9~5.125. 서쪽 끝과 창 사이 1.15m를 막던 가림막은 없애 복도 서쪽 끝이 라운지로 열린다. 동쪽 끝(x 10.2~)도 복도 입구로 열려 있다
# 창가 벤치와 커피머신은 뺐다. 커피 칸이던 자리는 벽으로 잇는다
WALL_F = 5.125   # 복도 벽의 라운지 쪽 면
a(f'<rect x="1.2" y="4.9" width="9.0" height="0.225" {DSP}/>')
# TV 85인치: 복도 벽 앞면에 건다
a(f'<rect x="2.25" y="{WALL_F}" width="1.9" height="0.08" fill="#2b2622"/>')
# 창가 박스(2026-12-03 현장 확인): 라운지 서쪽 창 앞에 무릎 높이(약 0.45m), 깊이 0.3m의 기존 박스가 창을 따라 있다
a(f'<rect x="0.05" y="{WALL_F + 0.08}" width="0.3" height="{8.3 - WALL_F - 0.08:.3f}" fill="#d9d0c2" stroke="#8a8178" stroke-width="0.04"/>')
a(f'<text x="0.2" y="6.75" font-size="0.16" fill="#5a4f45" text-anchor="middle" transform="rotate(-90 0.2 6.75)">창가 박스 (높이 0.45 · 깊이 0.3)</text>')
# 셀프 발마사지 4석: 관리동 벽(2026-12-03부터 y 8.3, 파우더룸 벽과 한 줄)에 등을 대고 TV를 본다. 발마사지기 0.5 + 얇은 의자 0.5. 앞은 비워 둔다(소파는 뺐다)
for i in range(4):
    x = 1.1 + 1.12 * i
    # 2026-12-03: 발마사지기는 발밑에만 두는 기계. 의자는 팔걸이 있는 얇은 의자(폭 0.69 × 깊이 0.65, 등받이는 벽 쪽)
    a(f'<rect x="{x + 0.08:.2f}" y="7.4" width="0.69" height="0.65" rx="0.1" fill="#fff" {ADD}/>')
    a(f'<rect x="{x + 0.15:.2f}" y="7.4" width="0.55" height="0.55" rx="0.05" fill="#fff" stroke="#2f6b4f" stroke-width="0.03"/>')
    a(f'<rect x="{x + 0.2:.2f}" y="6.95" width="0.45" height="0.5" rx="0.08" fill="#cfdcc4" {ADD}/>')
# 체험 대기(쉬는 공간): 관리실 4 벽 앞(y 8.6~10.04)은 1.4m 비워 문까지 가는 길로 쓴다
# 2026-12-03: 소파를 늘린다. 쉬는 공간은 3인 + 2인 2개가 TV 쪽으로 열린 ㄷ자(7석), 라운지 가운데(입구 정면)에는 소파를 두지 않는다
def psofa(x, y, w, d, face, seats):   # y: 윗변(SVG). face: 앉아서 보는 쪽 E/W/N/S(N은 화면 위)
    a(f'<rect x="{x}" y="{y}" width="{w}" height="{d}" rx="0.12" fill="#fff" {ADD}/>')
    bx, by, bw, bh = {'E': (x, y, 0.2, d), 'W': (x + w - 0.2, y, 0.2, d), 'S': (x, y, w, 0.2), 'N': (x, y + d - 0.2, w, 0.2)}[face]
    a(f'<rect x="{bx:.2f}" y="{by:.2f}" width="{bw}" height="{bh}" rx="0.08" fill="#e9e1d6" {ADD}/>')
    for k in range(1, seats):
        if face in 'EW': a(f'<line x1="{x + 0.25:.2f}" y1="{y + d * k / seats:.2f}" x2="{x + w - 0.25:.2f}" y2="{y + d * k / seats:.2f}" stroke="#2f6b4f" stroke-width="0.03"/>')
        else: a(f'<line x1="{x + w * k / seats:.2f}" y1="{y + 0.25:.2f}" x2="{x + w * k / seats:.2f}" y2="{y + d - 0.25:.2f}" stroke="#2f6b4f" stroke-width="0.03"/>')
# 2026-12-03: 쉬는 공간은 참고 사진의 소파 구조를 반시계로 90도 돌려 놓는다. 서쪽(라운지 쪽)에 조명 플랜터 턱과 그 앞 3인 소파(TV 정면),
# 북쪽과 남쪽에 3인 소파가 마주 보고, 가운데 둥근 테이블. 동쪽 TV 벽 쪽이 열린다. 9석. 플랜터 양 끝의 큰 화분은 뺐다(2026-12-07)
a('<rect x="11.3" y="5.7" width="0.4" height="2.6" rx="0.04" fill="#9db88f" stroke="#4f7a4a" stroke-width="0.05"/>')
for k in range(7):
    a(f'<circle cx="11.5" cy="{5.9 + 0.37 * k:.2f}" r="0.16" fill="#6f9a62" stroke="#4f7a4a" stroke-width="0.03"/>')
psofa(11.7, 5.9, 0.85, 2.2, 'E', 3)    # 서쪽 3인: 플랜터에 등을 대고 TV를 정면으로 본다
psofa(12.9, 5.4, 2.0, 0.85, 'S', 3)    # 북쪽 3인
psofa(12.9, 7.85, 2.0, 0.85, 'N', 3)   # 남쪽 3인
a(f'<circle cx="13.9" cy="7.0" r="0.4" fill="#e9e1d6" {ADD}/>')   # 둥근 테이블
# 브랜드 월(아트월): 2026-12-03 전체 폭 1.8m × 높이 2.5m(기둥·아치 포함)로 확정. 복도 벽 x 6.6~8.4. 유리 자동문(x 7.0~8.0)의 중심 7.5와 한 줄이다. 앞의 낮은 벤치는 뺐다
a(f'<rect x="6.6" y="4.93" width="1.8" height="0.17" fill="#8d4b32" {ADD}/>')
# 화장품 진열대: 브랜드 월 양옆에 1.225m씩(2026-12-03: 1.75m에서 30% 줄임)
for dx in (5.375, 8.4):
    a(f'<rect x="{dx}" y="4.93" width="1.225" height="0.17" fill="#f6e2b8" {ADD}/>')
# 아트월 스케치(2026-12-03 받음) 가안: 기둥 2개로 나눈 3칸. 치수는 스케치에 150(상인방)만 있어 나머지는 우리가 잡았다
# 맨 아래는 바닥에 놓는 전폭 스틸 플랜터(깊이 0.3, 높이 0.2). 2026-12-04: 투명이 아니라 스틸이라 속이 안 보인다. 초록 잎사귀 조화(꽃은 넣지 않는다)와 조명은 윗면 위로 올린다. 양옆 칸은 둘 다 진열 선반 3단뿐이다
a(f'<rect x="5.375" y="{WALL_F}" width="4.25" height="0.3" fill="#a9afb4" stroke="#5c6166" stroke-width="0.04"/>')
a(f'<rect x="5.425" y="{WALL_F + 0.04}" width="4.15" height="0.22" rx="0.08" fill="#9db88f" stroke="#4f7a4a" stroke-width="0.03"/>')
for px in (6.6, 8.25):
    a(f'<rect x="{px}" y="{WALL_F}" width="0.15" height="0.15" fill="#6b4e2e"/>')
a('<line x1="7.5" y1="5.5" x2="7.5" y2="10.1" stroke="#8d4b32" stroke-width="0.04" stroke-dasharray="0.12 0.16"/>')
# 커피존 위치 시안 3곳(2026-12-04): 아직 고르지 않아 점선 상자로만 표시한다. 3D(tomatok-3d.html)의 버튼 1안·2안·3안과 같은 자리
# 1안 관리실 3 모서리·동쪽 벽(0.55 × 1.8, 프론트 옆 EV홀 벽 안은 안 된다고 해서 뺐다), 2안 쉬는 공간 동쪽 벽(0.55 × 1.8), 3안 서쪽 창가 박스 위(0.6 × 1.5)
# 확정(2026-12-04): 관리실 4 앞, 쉬는 공간 동쪽 벽. 1안·3안은 뺐다
for cx_, cy_, cw_, ch_, tx_, ty_, lab in ((15.935, 8.2, 0.55, 1.8, 15.5, 10.0, '커피존'),):
    a(f'<rect x="{cx_}" y="{cy_}" width="{cw_}" height="{ch_}" rx="0.04" fill="#d8c3a5" stroke="#7a4a1e" stroke-width="0.04"/>')
    a(f'<text x="{tx_}" y="{ty_}" font-size="0.2" font-weight="700" fill="#7a4a1e" text-anchor="middle">{lab}</text>')
# 결제·상담 카운터: 자동문 오른쪽, EV 홀 벽에서 북쪽으로 짧게 뺀다(0.65 × 1.52m). 둥글게 길게 빼지 않는다
# 손님은 자동문 쪽(서쪽)에서, 직원은 동쪽에서 선다
# 결제·상담 프론트: 관리실 4 서쪽 벽 선(x 11.0)을 따라 EV 홀 벽에서 북쪽으로 1.4m 뒷벽을 세우고,
# 그 앞에 카운터(0.6 × 1.2)를 둔다. 직원은 카운터와 뒷벽 사이(0.8m)에 서고 북쪽으로 드나든다.
# 손님은 입구 쪽(서쪽)에서 응대받는다. 자동문 길(x 7~8)에서 1.6m 떨어진다
a('<rect x="11.0" y="9.3" width="0.1" height="1.4" fill="#2b2622"/>')
a(f'<rect x="9.6" y="9.4" width="0.6" height="1.2" rx="0.06" {DSP}/>')
# 상품권 확인 PC(2026-12-07): 카운터 위에 컴퓨터 1대. 모니터는 손님 쪽(서쪽) 가장자리, 화면은 직원 쪽. 3D와 같은 자리
a('<rect x="9.71" y="9.91" width="0.05" height="0.54" fill="#20262b"/>')
a('<rect x="9.95" y="9.97" width="0.14" height="0.42" rx="0.02" fill="#fff" stroke="#30363b" stroke-width="0.025"/>')
# 데스크 서쪽 변은 x 10.2~10.8로 0.6m 들여서 끝을 관리실 4의 모서리에 붙인다. 직원은 오른쪽 끝으로 드나든다
# 파우더룸 1.6 × 2.4m (같은 자리, 크기 확정): 자동문 왼쪽. 동쪽은 창살 대신 벽으로 가리고(2026-12-03),
# 벽이 ㄱ자로 꺾여 라운지 쪽 입구(폭 1.6m)의 20%(0.32m)까지 이어진다. 벽에 화장대를 붙인다
a('<rect x="6.95" y="8.3" width="0.1" height="2.4" fill="#2b2622"/>')
a('<rect x="6.68" y="8.3" width="0.27" height="0.1" fill="#2b2622"/>')
a(f'<rect x="6.45" y="8.5" width="0.5" height="2.1" fill="#fff" stroke="#a06f78" stroke-width="0.045"/>')
for cy in (8.9, 9.55, 10.2):
    a(f'<circle cx="6.15" cy="{cy}" r="0.2" fill="#fff" stroke="#a06f78" stroke-width="0.035"/>')
# 관리동 안 세탁실: 서쪽 끝 1.6m. 세탁기, 온수기 100L
a('<rect x="1.6" y="8.3" width="0.08" height="1.55" fill="#2b2622"/>')   # 칸막이 남쪽 0.85m는 린넨 쪽으로 열어 둔다
a('<rect x="0.15" y="9.9" width="0.7" height="0.7" fill="#fff" stroke="#8a7d70" stroke-width="0.04"/>')
a('<circle cx="1.2" cy="9.6" r="0.28" fill="#fff" stroke="#8a7d70" stroke-width="0.04"/>')
# 관리실 1~3 (손 스케치 2026-11-27): 문은 복도 쪽 벽 가운데 미닫이. 들어서면 두 베드 사이 통로이고,
# 가운데 커튼으로 베드를 나눈다. 세면대는 북쪽 벽 가운데, 북쪽 두 모서리는 곡선 커튼 탈의 칸, 문 양옆 구석에 옷장과 수납
# 관리실 4는 문이 북쪽이라 같은 배치를 위아래로 뒤집는다(머리는 남쪽 벽)
def room(x0, w, top, depth, flip, lo=0.0, ro=0.0, booth='LR'):   # booth: 탈의 칸 자리. 'R1' 관리실 1(오른쪽 모서리 하나, 옷장 문까지 감싼다), 'L' 관리실 2·3·4(왼쪽 모서리 하나), 'LR' 양쪽   # lo/ro: 칸막이 띠(옷장·기둥) 때문에 탈의 커튼을 안쪽으로 미는 폭
    def yy(v, h=0):   # 북쪽 벽에서 v 떨어진 높이 h짜리 물건의 윗변
        return round(top + depth - v - h, 2) if flip else round(top + v, 2)
    m = x0 + w / 2
    for bx, cx in ((m - 1.7, m - 0.95), (m + 1.0, m + 0.45)):   # 베드 0.7 × 1.9, 머리는 문 반대쪽 벽. 미용기기 카트는 베드 안쪽(가운데 커튼 쪽). 바깥쪽 벽은 옷장·수납 자리
        a(f'<rect x="{bx:.2f}" y="{yy(0.6, 1.9)}" width="0.7" height="1.9" rx="0.06" {FUR}/>')
        a(f'<circle cx="{bx + 0.35:.2f}" cy="{yy(0.32)}" r="0.2" {FUR}/>')
        a(f'<rect x="{cx:.2f}" y="{yy(1.1, 0.5)}" width="0.5" height="0.5" rx="0.05" {FUR}/>')
    wall = -1 if flip else 1; wy = round(top + depth - 0.06, 2) if flip else round(top + 0.06, 2)   # 세면대: 벽에 붙은 반원(폭 0.6, 내밀기 0.45), 안에 타원 볼, 벽 쪽에 수전
    a(f'<path d="M{m - 0.3:.2f} {wy} A0.3 0.45 0 0 {1 if flip else 0} {m + 0.3:.2f} {wy} Z" fill="#d6e4ea" stroke="#5f7f8c" stroke-width="0.04"/>')
    a(f'<ellipse cx="{m:.2f}" cy="{wy + wall * 0.22:.2f}" rx="0.18" ry="0.14" fill="#fff" stroke="#5f7f8c" stroke-width="0.03"/>')
    a(f'<circle cx="{m:.2f}" cy="{wy + wall * 0.22:.2f}" r="0.025" fill="#5f7f8c"/>')
    a(f'<rect x="{m - 0.02:.2f}" y="{wy + (0.0 if not flip else -0.1):.2f}" width="0.04" height="0.1" fill="#5f7f8c"/>')
    # 베드 커튼(2026-12-04): 일자가 아니라 베드마다 ㄱ자로 친다. 통로 쪽(가운데에서 0.4m) → 발치(머리맡 벽에서 2.7m, 베드 바깥까지).
    # U자형·T자형은 검토 끝에 뺐다. 바깥쪽 변은 벽과 그 베드 손님의 탈의 칸뿐이라 치지 않는다. 일자형(가운데만)도 뺐고 ㄱ자형으로 확정했다
    for sd in (-1, 1):
        xi, xo, r = m + sd * 0.4, m + sd * 1.85, 0.25
        a(f'<path d="M{xi:.2f} {yy(0.1)} L{xi:.2f} {yy(2.7 - r)} Q{xi:.2f} {yy(2.7)} {xi + sd * r:.2f} {yy(2.7)} L{xo:.2f} {yy(2.7)}" fill="none" stroke="#b08d57" stroke-width="0.05" stroke-dasharray="0.14 0.07"/>')
    # 탈의 커튼: 머리맡 쪽 두 모서리에 반지름 0.95m 곡선 레일 커튼(손 스케치)
    sw = 1 if flip else 0
    L0, R0 = x0 + lo, x0 + w - ro
    if 'L' in booth:
        a(f'<path d="M{L0 + 0.06:.2f} {yy(0.95)} A0.95 0.95 0 0 {sw} {L0 + 0.95:.2f} {yy(0.06)}" {CUR}/>')
    if 'R' in booth:
        a(f'<path d="M{R0 - 0.95:.2f} {yy(0.06)} A0.95 0.95 0 0 {sw} {R0 - 0.06:.2f} {yy(0.95)}" {CUR}/>')
    for tx in ([L0 + 0.4] if 'L' in booth else []) + ([R0 - 0.4] if 'R' in booth else []):
        a(f'<text x="{tx:.2f}" y="{yy(0.42) if not flip else yy(0.42) + 0.07}" font-size="0.2" fill="#5a4f45" text-anchor="middle">탈의</text>')
    if not flip: return   # 관리실 1~3의 옷장·수납은 방 사이 칸막이(기둥 양옆)에 짜 넣는다. 아래 BAND 참고
    # 관리실 4 (2026-12-03): 왼쪽(서쪽) 벽에 안쪽(남)부터 옷장, 문 쪽(북)에 수건 넣는 진열장. 탈의 칸은 옷장 앞 모서리 하나
    # 옷장·수건 진열장은 아래에서 서쪽 벽 속에 넣어 그린다
for x0, w, lo, ro in ((0.05, 5.64, 0.35, 0.35), (5.69, 5.4, 0.35, 0.35), (11.09, 5.4, 0.35, 0.0)):
    room(x0, w, 0.0, 3.7, False, lo, ro, booth='LR')   # 2026-12-04: 관리실 1도 왼쪽에 옷장과 탈의 칸을 넣어 세 방 모두 양쪽 모서리
room(11.09, 5.4, F(11.03), F(14.61) - F(11.03), True, lo=0.55, booth='L')
# 관리실 1 정면(북쪽) 벽: 흰 벽돌 마감. 왼쪽 끝에서 오른쪽 1/4 지점(x 4.02)까지 이어서 시공한다 (2026-12-03 현장)
a('<rect x="0.11" y="0.06" width="3.91" height="0.07" fill="#fff" stroke="#8a7d70" stroke-width="0.02"/>')
for k in range(1, 20):
    a(f'<line x1="{0.11 + 0.2 * k:.2f}" y1="0.06" x2="{0.11 + 0.2 * k:.2f}" y2="0.13" stroke="#8a7d70" stroke-width="0.015"/>')
a('<text x="2.1" y="0.36" font-size="0.17" fill="#5a4f45" text-anchor="middle">흰 벽돌 벽</text>')
# 관리실 사이 칸막이(손 스케치 11/27): 폭 0.6m 띠 하나에 북쪽부터 오른쪽 방 옷장, 왼쪽 방 옷장, 기둥, 수납, 수납(복도 끝)
BAND = lambda c: [('옷장', c - 0.3, 0.13, 0.6, 0.65, 1), ('옷장', c - 0.3, 0.95, 0.6, 0.62, -1), ('기둥', c - 0.35, 1.65, 0.7, 0.78, 0),
                  ('수납', c - 0.3, 2.57, 0.6, 0.47, 1), ('수납', c - 0.3, 3.13, 0.6, 0.52, 0)]
# 2026-12-03: 장은 칸막이 벽 속에 매립이라 방으로 튀어나오지 않는다. 쓰는 방 쪽 벽면에 문짝만 보인다
def door_leaf(face, by, bd, side, t):   # face: 문짝이 붙는 벽면 x, side: 문이 열리는 방 쪽(+1 동, -1 서)
    a(f'<rect x="{face - (0.07 if side > 0 else 0):.2f}" y="{by}" width="0.07" height="{bd}" fill="#c8a47e" stroke="#2f6b4f" stroke-width="0.03"/>')
    a(f'<text x="{face - side * 0.17:.2f}" y="{by + bd / 2 + 0.05:.2f}" font-size="0.13" fill="#5a4f45" text-anchor="middle">{t}</text>')
    a(f'<path d="M{face:.2f} {by:.2f} l{side * 0.4:.2f} 0" stroke="#2b2622" stroke-width="0.03"/>')
    a(f'<path d="M{face + side * 0.4:.2f} {by:.2f} A0.4 0.4 0 0 {1 if side > 0 else 0} {face:.2f} {by + 0.4:.2f}" fill="none" stroke="#2b2622" stroke-width="0.025"/>')
def niche(face, by, side, bd=1.15):   # 벽을 0.3m 파낸 진열장. 위 칸은 가운데 가림막 없이 통으로 뚫려 있다
    x = min(face, face - side * 0.3)
    a(f'<rect x="{x:.2f}" y="{by:.2f}" width="0.3" height="{bd}" fill="#fff" stroke="#2f6b4f" stroke-width="0.03"/>')
    a(f'<text x="{x + 0.15:.2f}" y="{by + bd / 4 + 0.05:.2f}" font-size="0.13" fill="#5a4f45" text-anchor="middle">수건</text>')
for c in (5.69, 11.09):
    a(f'<rect x="{c - 0.35:.2f}" y="0.06" width="0.7" height="3.64" fill="#e3dccf" stroke="#2b2622" stroke-width="0.04"/>')
    for k, (t, bx, by, bw, bd, side) in enumerate(BAND(c)):
        if t == '기둥':
            a(f'<rect x="{bx:.2f}" y="{by}" width="{bw}" height="{bd}" fill="#2b2622"/>'); continue
        if k >= 3: t = '수건'   # 문 쪽 칸은 수건 넣는 진열장(위는 열린 니치, 아래는 문짝)
        if k == 4: side = -1
        face = c + side * 0.35   # 벽 두께 = 기둥 두께(0.7m). 장과 진열장은 벽 속에 완전히 들어간다
        if k >= 3:   # 수건 진열장: 기둥에서 복도 벽까지 폭 1.15m. 위는 뚫린 선반, 아래는 보관함(문 2짝). 양쪽 방에 하나씩 등을 맞댄다
            if k == 3:
                for sd in (1, -1): niche(c + sd * 0.35, 2.5, sd)
            continue
        door_leaf(face, by, bd, side, t)
# 관리실 3 오른쪽(동쪽) 벽: 안쪽(북)에 옷장만 있다
door_leaf(16.49, 0.13, 0.65, -1, '옷장')
# 관리실 4 서쪽 벽(2026-12-03): 벽을 0.55m로 두껍게 해서 안쪽(남)에 옷장, 문 쪽(북)에 수건 진열장 니치를 벽 속에 넣는다
T4, D4 = F(11.03), F(14.61) - F(11.03)
a(f'<rect x="11.09" y="{T4:.2f}" width="0.55" height="{D4:.2f}" fill="#e3dccf" stroke="#2b2622" stroke-width="0.04"/>')
door_leaf(11.64, round(T4 + D4 - 0.8, 2), 0.65, 1, '옷장')
niche(11.64, T4 + 0.1, 1)
# 관리실 1 왼쪽(서쪽) 벽(2026-12-04): 벽을 보강해 두껍게 하고(가안 0.35m) 안쪽(북)에 옷장을 넣는다. 그 앞 모서리가 탈의 칸
a('<rect x="0.05" y="0.06" width="0.35" height="3.64" fill="#e3dccf" stroke="#2b2622" stroke-width="0.04"/>')
door_leaf(0.40, 0.13, 0.65, 1, '옷장')
# 소파 뒤 낮은 플랜터(0.35 × 2.0): 라운지 쪽에서 소파 등을 가린다. 서쪽에 복도 가는 길 1.0m가 남는다
# 2026-12-03: 소파 뒤 세로 플랜터는 없앴다. 플랜터는 쉬는 공간 북쪽 턱으로 옮겼다
# 2026-12-03: 플랜트 박스 서쪽(입구·데크 쪽)의 뒤 소파는 뺐다
# 결제·상담 카운터 아일랜드 스툴 2개: 카운터 서쪽에 붙여 손님이 앉아 상담·결제한다. 직원은 카운터 동쪽에 선다.
# 자동문 길(x 7~8)에서 1.3m 떨어져 입구를 막지 않는다

# 플랜터 양 끝의 큰 화분 2개는 뺐다(2026-12-07). 플랜트 박스만 남긴다
# 대기 소파 위 TV: 체험 대기의 동쪽 벽(안내데스크와 관리실 3 사이). 보른 소파와 테스터 스툴에서 본다
a('<rect x="16.36" y="6.35" width="0.1" height="1.5" fill="#2b2622"/>')   # TV 75인치: 동쪽 벽, 소파 정면
a('<text x="16.15" y="7.1" font-size="0.26" fill="#5a4f45" text-anchor="middle" transform="rotate(-90 16.15 7.1)">TV 75"</text>')
# 2026-12-04: 매장 바닥은 우드로 하고, 입구에서 신발을 갈아 신고 올라서는 이 자리만 블랙 타일로 마감한다(우드 데코타일 안은 접었다). 범위와 모양은 그대로
# 2026-12-03 시공 의견: 신발장 앞 바닥은 들 수 없다(자동문 입구에 턱이 생긴다). 데크 대신 바닥에 3mm 데코타일로 마감한다. 범위와 모양은 아래 그대로.
# 매장과 같은 우드 데코타일이라 EV 홀의 기존 검정 타일과 자연스럽게 구분된다.
# (이전 데크 안) 화장실 쪽까지 길게 깔지 않는다. 신발장 앞에서 자동문 앞까지만, 서쪽 끝은 둥글게(반지름 1.3m) 돌린다. 높이 한 뼘(0.2m)
# 데크는 신발장 밑과 앞 전체(승강기 옆까지, ㄱ자)로 이어져 맨바닥을 밟지 않고 신발장에 닿는다
# 승강기에서 내려 오른쪽 신발장에서 신발을 벗고 데크에 올라 슬리퍼로 자동문에 들어간다
a('<path d="M11.09 10.75 L11.09 13.24 L9.75 13.24 L9.75 12.45 A0.4 0.4 0 0 0 9.35 12.05 L7.6 12.05 A1.3 1.3 0 0 1 6.3 10.75 Z" fill="#2b2b2b" stroke="#111" stroke-width="0.04"/>')
# 타일 위는 자동문·EV 홀 글자로 이미 차서 이름표는 범례에만 둔다
# 슬리퍼 (2026-12-03): 화장실 앞(홀 서쪽 끝)에 화장실 슬리퍼. 데크 위 일반 슬리퍼 선반은 뺐다
a('<rect x="2.87" y="11.45" width="0.3" height="0.8" fill="#c8a47e" stroke="#2f6b4f" stroke-width="0.04"/>')
a('<text x="4.0" y="11.92" font-size="0.18" fill="#5a4f45" text-anchor="middle">화장실 슬리퍼</text>')
# EV 홀 벽 (2026-12-03 손 표시): 화장실 쪽은 뻥 뚫려 있지 않다. x 5.4에 홀을 가로지르는 벽(가운데 문 0.9m), 승강기 양옆 남쪽도 벽
for wx, wy, ww, wh in ((5.4, 10.75, 0.1, 0.8), (5.4, 12.45, 0.1, 0.79), (5.4, 13.24, 1.63, 0.1), (9.55, 13.24, 1.54, 0.1)):
    a(f'<rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" fill="#2b2622"/>')
a('<path d="M5.45 12.45 L4.55 12.45 A0.9 0.9 0 0 1 5.45 11.55" fill="none" stroke="#2b2622" stroke-width="0.03"/>')
# 신발장 (2026-12-03): 승강기에서 내려 오른쪽(동쪽) 끝 벽. 깊이 0.35 × 길이 2.4m, 2열 선반
a('<rect x="10.74" y="10.79" width="0.35" height="2.4" fill="#c8a47e" stroke="#2f6b4f" stroke-width="0.04"/>')
a('<line x1="10.74" y1="11.99" x2="11.09" y2="11.99" stroke="#2f6b4f" stroke-width="0.03"/>')
a('<text x="10.5" y="12.0" font-size="0.24" fill="#ffffff" text-anchor="middle" transform="rotate(-90 10.5 12.0)">신발장</text>')
# 호출 안내 화면: 체험 대기에서 보이는 복도 쪽

a('</g>')

# 벽: 닫힌 방의 외곽선
a('<g fill="none" stroke="#2b2622" stroke-width="0.12" stroke-linejoin="miter">')
for z in zones:
    if z['g'] in ('furn', 'outlet') or z['h'] < 2.0 or z['n'].startswith(('커튼', '구획벽', '유리 자동문', '윈도 진열대')):
        continue
    a(f'<polygon points="{poly(z["poly"])}"/>' if 'poly' in z else rect(z))
a('</g>')
a(f'<polygon points="{poly(D["slab"])}" fill="none" stroke="#2b2622" stroke-width="0.2"/>')
# 고객 구역과 사무 구역 경계(유리 파티션), 유리 자동문
part = next(z for z in zones if z['n'] == '구획벽')
a(rect(part, 'fill="#9fb6c4" stroke="#2b2622" stroke-width="0.05"'))
gd = next(z for z in zones if z['n'] == '유리 자동문')
a(rect(gd, 'fill="#bcd6e6" stroke="#5f7f8c" stroke-width="0.05"'))
# 2026-11-27: EV 홀 쪽은 벽, 유리 자동문은 x 7.0~8.0(폭 1.0m) 한 짝. 오른쪽으로 밀려 열린다
yg = Y(gd["y"] + gd["d"])
a(f'<rect x="2.83" y="{yg - 0.02}" width="8.26" height="{gd["d"] + 0.04}" fill="#2b2622"/>')
a(f'<rect x="7.0" y="{yg - 0.03}" width="1.0" height="{gd["d"] + 0.06}" fill="#bcd6e6" stroke="#5f7f8c" stroke-width="0.05"/>')
a(f'<path d="M7.5 {Y(gd["y"]) + 0.42} h1.1 m0 0 l-0.25 -0.13 m0.25 0.13 l-0.25 0.13" fill="none" stroke="#5f7f8c" stroke-width="0.05"/>')


# 관리실 유리벽(2026-12-04): 관리실 문 쪽 벽은 유리, 문은 나무 미닫이. 유리 가운데(바닥에서 0.3~2.1m)에 그라데이션 화이트 시트지를 붙이고 안쪽에 쉬폰 커튼을 친다(2026-12-07 확정, 블라인드에서 바꿈. 점선으로 표시). 방 사이 칸막이(옷장 벽)는 막힌 벽 그대로
for gy, segs in ((3.7, ((0.40, 2.37), (3.37, 5.34), (6.04, 7.89), (8.89, 10.74), (11.44, 13.29), (14.29, 16.49))), (round(F(11.03), 2), ((11.64, 13.29), (14.29, 16.49)))):
    for gx1, gx2 in segs:
        a(f'<rect x="{gx1}" y="{gy - 0.06:.2f}" width="{gx2 - gx1:.2f}" height="0.12" fill="#bcd6e6" stroke="#5f7f8c" stroke-width="0.03"/>')
        cyv = gy - 0.16 if gy < 5 else gy + 0.16   # 벽 커튼: 유리 안쪽(방 쪽)
        a(f'<line x1="{gx1 + 0.05:.2f}" y1="{cyv:.2f}" x2="{gx2 - 0.05:.2f}" y2="{cyv:.2f}" {CUR}/>')
# 문: 방의 한 변에서 at 비율 위치에 폭 0.9m
a('<g>')
for z in zones:
    for dr in z.get('doors', []):
        if z['n'] in ('구획벽',) or z['g'] in ('circ',) or z['x'] > 16.5:
            continue
        s, t = dr['side'], dr['at']
        if s in ('N', 'S'):
            cx = z['x'] + t * z['w']; yy = Y(z['y'] + z['d']) if s == 'N' else Y(z['y'])
            dw = 1.0 if dr.get('slide') else 0.9   # 관리실 미닫이 문은 폭 1.0m (실측)
            x1 = max(z['x'] + 0.1, min(cx - dw / 2, z['x'] + z['w'] - 1.0)); x2 = x1 + dw
            a(f'<line x1="{x1:.2f}" y1="{yy}" x2="{x2:.2f}" y2="{yy}" stroke="#f6f1ea" stroke-width="0.2"/>')
            inward = 1 if s == 'N' else -1      # 방 안쪽으로 열리는 방향(SVG y)
            if dr.get('slide'):   # 미닫이: 문짝이 방 바깥쪽 벽면에 달려 동쪽으로 밀린다
                ly = yy - inward * 0.12
                a(f'<line x1="{x1 + 0.45:.2f}" y1="{ly:.2f}" x2="{x2 + 0.45:.2f}" y2="{ly:.2f}" stroke="#5c4030" stroke-width="0.1"/>')   # 나무 미닫이문
                a(f'<path d="M{x1 + 0.1:.2f} {ly - inward * 0.18:.2f} h0.5 l-0.12 -0.08 m0.12 0.08 l-0.12 0.08" fill="none" stroke="#2b2622" stroke-width="0.03"/>')
                continue
            a(f'<path d="M{x2:.2f} {yy} L{x2:.2f} {yy + inward * 0.9:.2f} A0.9 0.9 0 0 {1 if inward < 0 else 0} {x1:.2f} {yy}" fill="none" stroke="#2b2622" stroke-width="0.04"/>')
        else:
            cy = z['y'] + t * z['d']; xx = z['x'] + z['w'] if s == 'E' else z['x']
            y1 = Y(cy + 0.45); y2 = y1 + 0.9
            a(f'<line x1="{xx}" y1="{y1:.2f}" x2="{xx}" y2="{y2:.2f}" stroke="#f6f1ea" stroke-width="0.2"/>')
a('</g>')
# 경계벽의 문(관리실 복도 끝 → 사무 구역)
py = Y(part['y'] + 0.713 * part['d'])
# (복도 오른쪽 끝의 사무 구역 문은 없앤다. 벽으로 막는다)

# 이름
ONTILE = ' fill="#ffffff"'   # 블랙 타일 위에 놓이는 글자는 흰색으로
a('<g font-size="0.42" font-weight="700" fill="#2b2622" text-anchor="middle">')
for x, y, t in ((2.87, 14.55, '관리실 1'), (8.39, 14.55, '관리실 2'), (13.79, 14.55, '관리실 3'), (13.8, 5.2, '관리실 4'),
                (8.3, 13.25, '관리실 복도'), (9.3, 9.7, 'VIP 라운지'), 
                (3.9, 6.15, '린넨·소독·재고'), (9.15, 4.55, 'EV 홀'),
                (18.4, 10.0, '사무 구역'), (1.35, 4.3, '남 화장실'), (1.25, 1.5, '여 화장실'), (5.35, 1.6, '계단'), (8.3, 1.3, '승강기')):
    a(f'<text x="{x}" y="{Y(y)}"{ONTILE if t == "EV 홀" else ""}>{t}</text>')
a('</g>')
a('<g font-size="0.3" fill="#5a4f45" text-anchor="middle">')
for x, y, t in (
                (7.5, 4.95, '유리 자동문 1.0m'), (9.15, 4.1, '고객 출입'), (18.4, 9.45, '(별도 구역)'), (18.4, 15.8, '관리동'), (18.4, 15.35, '(벽·문 없음)'),
                (2.87, 16.5, '세면대')):
    a(f'<text x="{x}" y="{Y(y)}"{ONTILE if t in ("유리 자동문 1.0m", "고객 출입") else ""}>{t}</text>')
for x, y, t in ((3.2, 5.6, 'TV 85"'), (3.0, 6.75, '셀프 발마사지 4석'),
                (5.95, 5.78, '화장품 진열'), (7.5, 5.78, '아트월'), (9.05, 5.78, '화장품 진열'), (10.3, 9.15, '결제·상담 프론트(상품권 확인 PC)'), (14.25, 9.45, '관리실 4 가는 길'), (15.2, 8.3, '쉬는 공간 9석'),  (6.2, 8.1, '파우더룸 1.6 × 2.4m')):   # 실측 좌표(SVG)
    a(f'<text x="{x}" y="{y}">{t}</text>')
a('<text x="14.0" y="5.35" font-size="0.42" font-weight="700" fill="#2b2622" text-anchor="middle">체험 대기</text>')
a('<text x="1.2" y="10.5" font-size="0.36" font-weight="700" fill="#2b2622" text-anchor="middle">세탁</text>')

a('</g>')

# 카메라 (아직 이미지 없음)
cams = ((7.5, 6.3, 0), (6.2, 8.6, 190), (15.9, 9.3, 300), (9.0, 14.4, 30))
a('<g id="cameras">')
for x, y, h in cams:
    a(f'<use href="#cam" transform="translate({x},{Y(y)}) rotate({h})"/>')
a('<g font-size="0.34" font-weight="700" fill="#fff" text-anchor="middle">')
for i, (x, y, h) in enumerate(cams, 1):
    a(f'<text x="{x}" y="{Y(y) + 0.12:.2f}">{i}</text>')
a('</g></g>')

# 치수선
a('<g stroke="#9a8f85" stroke-width="0.03" fill="#7a7068" font-size="0.32" text-anchor="middle">')
a('<line x1="0" y1="-0.35" x2="16.49" y2="-0.35"/>')
for x in (0, 5.69, 11.09, 16.49):
    a(f'<line x1="{x}" y1="-0.5" x2="{x}" y2="-0.2"/>')
for x, t in ((2.85, '5.64m'), (8.39, '5.40m'), (13.79, '5.40m')):
    a(f'<text x="{x}" y="-0.5" stroke="none">{t}</text>')
a('<line x1="-0.4" y1="0" x2="-0.4" y2="14.61"/>')
for y in (17.45, 13.98, 12.77, 5.6, 2.84):
    a(f'<line x1="-0.55" y1="{Y(y)}" x2="-0.25" y2="{Y(y)}"/>')
for y, t in ((15.7, '3700'), (13.4, '1200'), (9.2, '5800'), (4.2, '2.76')):
    a(f'<text x="-0.95" y="{Y(y) + 0.1:.2f}" stroke="none">{t}</text>')
a('<line x1="0" y1="18.2" x2="16.49" y2="18.2"/><line x1="0" y1="18.05" x2="0" y2="18.35"/><line x1="16.49" y1="18.05" x2="16.49" y2="18.35"/>')
a('<text x="8.25" y="18.7" stroke="none">고객 구역 폭 16.49m</text>')
a('</g>')

# 범례
a('<g id="legend" font-size="0.32" fill="#5a4f45">')
a('<circle cx="0.3" cy="19.6" r="0.22" fill="#e2622b"/>')
a('<text x="0.7" y="19.7">카메라 1 입구에서 라운지 · 2 판매 라운지 · 3 체험 대기 · 4 관리실</text>')
a(f'<line x1="0.1" y1="20.3" x2="0.5" y2="20.3" {CUR}/>')
a('<text x="0.7" y="20.4">커튼</text>')
a(f'<rect x="2.2" y="20.12" width="0.4" height="0.32" {DSP}/>')
a('<text x="2.8" y="20.4">진열·매대·카운터</text>')
a('<rect x="6.6" y="20.12" width="0.4" height="0.32" fill="#bcd6e6" stroke="#5f7f8c" stroke-width="0.04"/>')
a('<text x="7.2" y="20.4">유리</text>')
a('<line x1="11.6" y1="20.88" x2="12.0" y2="20.88" stroke="#5c4030" stroke-width="0.1"/>')
a('<text x="12.2" y="21.0">어두운 우드 미닫이문</text>')
a('<rect x="8.6" y="20.12" width="0.4" height="0.32" fill="#fff" stroke="#2f6b4f" stroke-width="0.05"/>')
a('<text x="9.2" y="20.4">초록 테두리 = 실제 도면에 없던 추가 제안</text>')
a('<rect x="0.1" y="20.72" width="0.4" height="0.32" fill="#f1e3cb" stroke="#8a6a3f" stroke-width="0.04"/>')
a('<text x="0.7" y="21.0">매장 바닥 우드</text>')
a('<rect x="3.6" y="20.72" width="0.4" height="0.32" fill="#2b2b2b"/>')
a('<text x="4.2" y="21.0">블랙 타일(입구 신발 갈아 신는 자리)</text>')
a('</g>')
a('</svg>')
if VARIANT == 'sales':
    o = [l.replace('>카페 테이블<', '>아일랜드 매대<') for l in o]
open(os.path.join(HERE, f'floor-plan-{VARIANT}.svg'), 'w', encoding='utf-8').write('\n'.join(o) + '\n')
if VARIANT == 'cafe':
    open(os.path.join(HERE, 'floor-plan-medical.svg'), 'w', encoding='utf-8').write('\n'.join(o) + '\n')   # 두 컨셉은 배치가 같다
    open(os.path.join(HERE, 'floor-plan-draft.svg'), 'w', encoding='utf-8').write('\n'.join(o) + '\n')
