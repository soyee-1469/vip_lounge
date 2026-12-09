#!/usr/bin/env python3
"""서울사무소 배치 도면(1차). 2026-12-03 받은 손 스케치 사진의 치수로 그린다.

좌표: m, 원점은 서쪽 벽 안쪽 면과 북쪽 벽 안쪽 면, y는 아래로.
스케치에 적힌 치수는 그대로 쓰고, 적히지 않은 곳은 사진 비율로 잡았다(EST 표시).
실행: python3 public/plan/make_seoul.py  ->  public/seoul-plan.html
"""
import math
from pathlib import Path

out = []
a = out.append

WALL = 'fill="#3a3632"'                 # 기존 벽
NEW = 'fill="#c8553d"'                  # 스케치에 붉게 칠한 벽(새로 세우거나 확인할 벽)
PART = 'fill="#3d5a99"'                 # 스케치에 파란 펜으로 그린 칸막이
GLASS = 'fill="#dff1f7" stroke="#7fb2c4" stroke-width="0.02"'   # 투명 유리 + 가운데(0.3~2.1m) 그라데이션 화이트 시트지
ART = 'fill="#d8b3a2"'                  # 아트월(더스티 테라코타 핑크, 대전 브랜드 월과 같은 색)
PANEL = 'fill="#e9e2d6"'                # 진열대 뒤 막힌 벽(크림)
FUR = 'fill="#fff" stroke="#2f6b4f" stroke-width="0.04"'
T = 'font-family="system-ui,sans-serif"'

# ── 스케치에 적힌 치수 ─────────────────────────────────────────
R1_W, R1_D = 3.4, 4.1        # 관리 1: 3400 × 4100
COR_W = 1.2                  # 관리 1 옆 복도 1200
TOP_D = 2.3                  # 북서쪽 위 칸 깊이(2323)
TOP_X = R1_W - 2.7           # 위 칸은 폭 2700 → 서쪽 벽이 0.7m 들어가 있다
HALL_D = 4.5                 # 홀 깊이 4500
COL = (2.0, 0.6)             # 기둥 600 × 600, 서쪽 벽에서 2000
R2_W = 6.0                   # 관리 2 폭 ≒6000
BOT_D = 3.1                  # 아래 방 깊이 3100
BOT = [('상담실', 3.36), ('관리 3', 2.68), ('관리 4', 2.8)]

# ── 사진 비율로 잡은 값(EST) ───────────────────────────────────
CORE_X = R1_W + COR_W + 0.15                 # 계단·화장실 덩어리의 서쪽 벽 안쪽 면 4.75
EAST = CORE_X + R2_W                         # 동쪽 벽 10.75
Y1 = TOP_D                                   # 관리 1 윗변 2.3
Y2 = Y1 + R1_D                               # 관리 1 아랫변 = 홀 윗변 6.4
Y3 = Y2 + HALL_D                             # 아래 방 윗변 10.9
Y4 = Y3 + BOT_D                              # 남쪽 벽 14.0
LOBBY_Y = 4.7                                # 전실 아랫변 = 화장실 윗변
WC_Y = 7.3                                   # 화장실 아랫변 = 관리 2 윗변
R2_D = 2.6                                   # 관리 2 깊이(스케치의 3300은 지워져 있어 사진 비율로)
NOOK = (1.1, 1.5)                            # 남서쪽 기계실(항상 닫힌 쇠문)
COL_Y = Y2 + 0.55                            # 기둥 윗변(550)


# 3D용 기록: 2D를 그리면서 같은 치수를 모아 둔다
WALLS3, GAPS3, BOX3, FLOOR3, LABEL3, LOGO3, TEXT3 = [], [], [], [], [], [], []
PLATE3 = []   # 문 위 이름표(2026-12-08): 문 위 벽(바닥에서 2.2~2.34m)에 붙이는 짙은 우드 판 + 무광 골드 글자. 대전 관리실 스카시와 같은 색


SIGN3 = []   # 사인·POP·액자(2026-12-08 가안). kind: frame 액자(우드 틀 + 크림 포스터), plate 짙은 판 + 골드 글자, logo 이미지


def sign3(x, y, face, w, h, z, kind, lines=(), img=None, note=''):
    """(x, y): 벽 면 위 판 가운데, z: 판 가운데 높이, lines: [(글자, 크기 비율), ...]"""
    SIGN3.append(dict(x=round(x, 3), y=round(y, 3), face=face, w=w, h=h, z=z, kind=kind, lines=list(lines), img=img, note=note))


def plate3(x, y, face, en, ko='', **kw):
    """이름표 판 하나. (x, y): 판 가운데(벽 바깥 면 앞), face: 판이 바라보는 쪽 N/S/E/W.
    kw: z 높이(기본 2.27, 문 위), style 'door'(문짝 스카시: 판 없이 금색 글자), st 문 상태(closed/open, 문짝과 함께 보인다)"""
    PLATE3.append(dict(x=round(x, 3), y=round(y, 3), face=face, en=en, ko=ko, **kw))


BLADE3 = []   # 돌출 사인(2026-12-08 사용자: 옆에서도 보이는 룸 번호). 벽에서 직각으로 튀어나온 양면 판
H3 = None            # 가구 높이. 정해 두면 그 뒤의 rect가 그 높이의 상자로 기록된다
WALL_H = 2.4
ZONE_FILL = {'#f4e3d3', '#dedad3', '#d5e3ea', '#e5e0d6', '#e6efdc'}


def fill_of(style):
    return style.split('fill="')[1].split('"')[0]


def rect(x, y, w, h, style, extra=''):
    c = fill_of(style)
    if style in (WALL, NEW, PART, ART, PANEL):
        WALLS3.append([x, y, w, h, c])
    elif style == GLASS:
        WALLS3.append([x, y, w, h, 'glass'])
    elif style == 'fill="#f6f1e8"':
        GAPS3.append((x, y, w, h))
    elif c in ZONE_FILL and 'stroke' not in style:
        FLOOR3.append(dict(x=x, y=y, w=w, d=h, c=c))
    elif c == '#9ccf6a':
        BOX3.append(dict(x=x, y=y, w=w, d=h, h=1.3, z=0.9, c='#bfe3f2', o=0.55))
    elif c in ('#c8553d', '#c9c4bb', '#bdb7ad'):
        BOX3.append(dict(x=x, y=y, w=w, d=h, h=WALL_H, z=0, c=c))
    elif H3:
        BOX3.append(dict(x=x, y=y, w=w, d=h, h=H3, z=0, c='#f4efe6' if c == '#fff' else c))
    a(f'<rect x="{x:.3f}" y="{y:.3f}" width="{w:.3f}" height="{h:.3f}" {style} {extra}/>')


def text(x, y, s, size=0.24, fill='#2b2622', anchor='middle', weight='400'):
    a(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}" {T}>{s}</text>')
    if weight in ('600', '700'):
        LABEL3.append(dict(x=x, y=y, s=s))


def sheer(p1, p2, pos, horizontal):
    """쉬폰 커튼(2026-12-07 확정, 블라인드에서 바꿈): 흰색 비치는 천, 천장 레일에서 바닥까지. 도면에는 가는 물결선으로 그린다. pos: 유리에서 0.14m 안쪽 선"""
    c1, c2 = p1 + 0.02, p2 - 0.02
    n = max(8, int((c2 - c1) / 0.01))
    wave = lambda k: 0.045 * math.sin((c2 - c1) * k / n / 0.16 * 2 * math.pi)
    if horizontal:
        pts = ' '.join(f'{c1 + (c2 - c1) * k / n:.3f},{pos + wave(k):.3f}' for k in range(n + 1))
        BOX3.append(dict(x=c1, y=pos - 0.02, w=c2 - c1, d=0.04, h=WALL_H, z=0, c='#fbf8f1', curtain=1, cc='#fbf8f1', o=0.62, wl=0.16))
        BOX3.append(dict(x=c1, y=pos - 0.02, w=c2 - c1, d=0.04, h=0.04, z=WALL_H - 0.08, c='#8a8178'))   # 레일
    else:
        pts = ' '.join(f'{pos + wave(k):.3f},{c1 + (c2 - c1) * k / n:.3f}' for k in range(n + 1))
        BOX3.append(dict(x=pos - 0.02, y=c1, w=0.04, d=c2 - c1, h=WALL_H, z=0, c='#fbf8f1', curtain=1, cc='#fbf8f1', o=0.62, wl=0.16))
        BOX3.append(dict(x=pos - 0.02, y=c1, w=0.04, d=c2 - c1, h=0.04, z=WALL_H - 0.08, c='#8a8178'))
    a(f'<polyline points="{pts}" fill="none" stroke="#a8946f" stroke-width="0.025"/>')


def glass(x, y, w, h, inside, skip=None, curtain=True, letter=False, name=None):
    """관리실 유리벽: 투명 유리 가운데(바닥에서 0.3~2.1m)에 그라데이션 화이트 시트지(2026-12-07: 커튼이 바닥까지 내려와서 아래가 아니라 가운데 띠로), 안쪽(inside: N/S/E/W)에 쉬폰 커튼(2026-12-07 확정, 대전과 같게).
    skip: 문 자리 (시작, 끝). 2026-12-03: 문 위에는 유리를 두지 않는다. curtain=False: 커튼 없이 유리와 시트지만(상담실).
    2026-12-07: 문은 목재 슬라이딩으로 확정. 닫힌 모습과 열린 모습을 다 그려 두고 화면의 '문 상태' 버튼으로 바꿔 본다."""
    rect(x, y, w, h, GLASS)
    horizontal = w >= h
    off = 0.14
    full = (x, x + w) if horizontal else (y, y + h)
    runs = [full]
    if skip:
        runs = [(runs[0][0], skip[0]), (skip[1], runs[0][1])]
    pos = (y - off if inside == 'N' else y + h + off) if horizontal else (x - off if inside == 'W' else x + w + off)
    if letter:   # 유리 레터링(2026-12-08 사용자 렌더): 문 양옆 유리에 나눠서, 밖에서 볼 때 왼쪽 TOMATOK VIP LOUNGE · 오른쪽 PRIVATE CARE ROOM.
        # 세리프 대문자, 자간 넓게, 짙은 브라운. 높이는 그라데이션 시트지(0.3~2.1m) 한가운데 1.2m
        so = (1 if inside == 'N' else -1) if horizontal else (1 if inside == 'W' else -1)
        lr = sorted([r for r in runs if r[1] - r[0] >= 0.8])
        if horizontal and so < 0 or not horizontal and so > 0:   # 밖에서 보면 좌표가 커지는 쪽이 왼쪽
            lr = lr[::-1]
        if len(lr) == 1 and lr[0][1] - lr[0][0] >= 2.0:   # 서울은 문이 벽 끝에 있어 유리가 한 장: 반씩 나눠 두 문구를 넣는다
            m_ = (lr[0][0] + lr[0][1]) / 2
            lr = [(lr[0][0], m_), (m_, lr[0][1])]
            if horizontal and so < 0 or not horizontal and so > 0:
                lr = lr[::-1]
        if len(lr) >= 2:
            items = [(lr[0], 'TOMATOK VIP LOUNGE', 1.2), (lr[1], 'PRIVATE CARE ROOM', 1.2)]
        elif lr:   # 유리가 짧으면(관리 3·4) 한 장에 두 줄로 쌓는다
            items = [(lr[0], 'TOMATOK VIP LOUNGE', 1.25), (lr[0], 'PRIVATE CARE ROOM', 1.15)]
        else:
            items = []
        for (l1, l2), word, zz in items:
            tw = min(1.1, (l2 - l1) - 0.2)
            if horizontal:
                TEXT3.append(dict(x=(l1 + l2) / 2, y=(y + h if so > 0 else y) + so * 0.008, w=tw, h=tw / 22, z=zz, ry=0 if so > 0 else math.pi, s=word, serif=1))
            else:
                TEXT3.append(dict(x=(x + w if so > 0 else x) + so * 0.008, y=(l1 + l2) / 2, w=tw, h=tw / 22, z=zz, ry=math.pi / 2 * so, s=word, serif=1))
    # 유리 프레임(2026-12-08 사용자 렌더): 유리 구간마다 가는 브론즈 틀(위·아래·양 끝, 3cm)
    FR_C = '#a8875a'
    for f1, f2 in runs:
        if f2 - f1 < 0.2:
            continue
        for zz, hh in ((0, 0.03), (WALL_H - 0.03, 0.03)):
            BOX3.append(dict(x=f1, y=y, w=f2 - f1, d=h, h=hh, z=zz, c=FR_C) if horizontal else dict(x=x, y=f1, w=w, d=f2 - f1, h=hh, z=zz, c=FR_C))
        for e in (f1, f2 - 0.03):
            BOX3.append(dict(x=e, y=y, w=0.03, d=h, h=WALL_H, z=0, c=FR_C) if horizontal else dict(x=x, y=e, w=w, d=0.03, h=WALL_H, z=0, c=FR_C))
    for p1, p2 in runs:
        if p2 - p1 < 0.2 or not curtain:
            continue
        sheer(p1, p2, pos, horizontal)
    if skip:   # 문 자리(2026-12-07 확정): 목재 슬라이딩 문. 닫힌 모습과 열린 모습을 다 만들어 두고 화면에서 바꿔 본다(st 꼬리표)
        p1, p2 = skip
        sd = -1 if p1 - full[0] >= full[1] - p2 else 1               # 여는 방향: 유리벽이 긴 쪽
        # 목재 슬라이딩 문(대전과 같은 월넛 우드(2026-12-08)): 문짝 폭 1.0m, 방 바깥쪽 벽면에 달고 유리벽 앞으로 민다. 열면 문 자리 0.9m가 다 비고, 여닫이처럼 휘두르는 자리가 필요 없다
        l1, l2 = p1 - 0.05, p2 + 0.05                                 # 문짝(문 자리보다 양쪽 5cm 넓게)
        r1, r2 = (l1 - 1.0, l2) if sd < 0 else (l1, l2 + 1.0)         # 레일
        if horizontal:
            s_out = 1 if inside == 'N' else -1                        # 방 바깥쪽 방향
            lc = (y + h if inside == 'N' else y) + s_out * 0.03
            ln = lambda u1, u2, st, sty: f'<line class="door-slide {st}" x1="{u1:.3f}" y1="{lc:.3f}" x2="{u2:.3f}" y2="{lc:.3f}" {sty}/>'
            bx3 = lambda u1, u2, t, hh, z, c, **kw: dict(x=u1, y=lc - t / 2, w=u2 - u1, d=t, h=hh, z=z, c=c, door='slide', **kw)
            knob = lambda u, **kw: dict(x=u, y=lc + (0.02 if s_out > 0 else -0.04), w=0.035, d=0.02, h=0.45, z=0.85, c='#c9a86a', door='slide', **kw)
        else:
            s_out = 1 if inside == 'W' else -1
            lc = (x + w if inside == 'W' else x) + s_out * 0.03
            ln = lambda u1, u2, st, sty: f'<line class="door-slide {st}" x1="{lc:.3f}" y1="{u1:.3f}" x2="{lc:.3f}" y2="{u2:.3f}" {sty}/>'
            bx3 = lambda u1, u2, t, hh, z, c, **kw: dict(x=lc - t / 2, y=u1, w=t, d=u2 - u1, h=hh, z=z, c=c, door='slide', **kw)
            knob = lambda u, **kw: dict(x=lc + (0.02 if s_out > 0 else -0.04), y=u, w=0.02, d=0.035, h=0.45, z=0.85, c='#c9a86a', door='slide', **kw)
        hk = l2 - 0.12 if sd < 0 else l1 + 0.09                       # 손잡이: 닫히는 쪽 끝
        SOLID, DASH = 'stroke="#6e4a30" stroke-width="0.09"', 'stroke="#6e4a30" stroke-width="0.04" stroke-dasharray="0.1 0.07"'
        a(ln(l1, l2, 'st-closed', SOLID))
        a(ln(l1 + sd, l2 + sd, 'st-closed', DASH))                    # 닫힌 모습: 점선은 문짝이 밀려 갈 자리
        a(ln(l1 + sd, l2 + sd, 'st-open', SOLID))                     # 열린 모습: 문 자리가 다 빈다
        if name:   # 관리실 번호(2026-12-08 사용자 렌더): 문짝 위쪽(1.7m)에 금색 세리프 '03'과 아래 작은 자간 넓은 CARE ROOM. 열면 문짝과 같이 밀린다
            face = ('S' if inside == 'N' else 'N') if horizontal else ('E' if inside == 'W' else 'W')
            outer = lc + s_out * 0.021
            for st, sh in (('closed', 0), ('open', sd)):
                u = (l1 + l2) / 2 + sh
                plate3(u if horizontal else outer, outer if horizontal else u, face, name[0].split()[-1].zfill(2), 'CARE ROOM', z=1.7, style='door', st=st)
            # 돌출 룸 번호(렌더): 문짝이 밀려 가는 반대쪽 문설주 위, 천장 틀 바로 아래에서 직각으로 나온 짙은 우드 상자(양면 '03', 아래에 LED 간접조명)
            u = p2 + 0.08 if sd < 0 else p1 - 0.08
            gap = 0
            if (full[1] - p2 if sd < 0 else p1 - full[0]) < 0.25:
                # 2026-12-09 관리 2: 문설주 옆이 바로 벽 모서리라 사인이 벽에 묻혔다. 문 자리 끝 위 천장에 달고 벽면에서 0.1m 띄워 문짝이 그 아래로 지나가게 한다
                u, gap = (p2 - 0.12 if sd < 0 else p1 + 0.12), 0.1
            BLADE3.append(dict(x=round(u if horizontal else outer, 3), y=round(outer if horizontal else u, 3), out=face, num=name[0].split()[-1].zfill(2), gap=gap))
        for st, sh in (('closed', 0), ('open', sd)):
            BOX3.append(bx3(l1 + sh, l2 + sh, 0.04, WALL_H - 0.06, 0, '#6e4a30', st=st))   # 문짝: 월넛, 유리 틀 높이까지(2026-12-08 렌더)
            BOX3.append(knob(hk + sh, st=st))
        BOX3.append(bx3(r1, r2, 0.06, 0.06, WALL_H - 0.06, '#a8875a'))   # 위 레일(브론즈, 유리 틀과 같은 색)


def bed_curtain(cx, y1, y2):
    """베드 사이 커튼(2026-12-03): 베드와 베드 사이를 세로로 가른다. 봉 + 주름 천."""
    n = max(8, int((y2 - y1) / 0.02))
    pts = ' '.join(f'{cx + 0.06 * math.sin((y2 - y1) * k / n / 0.28 * 2 * math.pi):.3f},{y1 + (y2 - y1) * k / n:.3f}' for k in range(n + 1))
    a(f'<line x1="{cx:.3f}" y1="{y1:.3f}" x2="{cx:.3f}" y2="{y2:.3f}" stroke="#8a8178" stroke-width="0.025"/>')
    a(f'<polyline points="{pts}" fill="none" stroke="#b08968" stroke-width="0.03"/>')
    BOX3.append(dict(x=cx - 0.02, y=y1, w=0.04, d=y2 - y1, h=0.04, z=WALL_H - 0.08, c='#8a8178'))
    BOX3.append(dict(x=cx - 0.02, y=y1, w=0.04, d=y2 - y1, h=WALL_H - 0.25, z=0.25, c='#f6efe2', curtain=1, cc='#f6efe2', amp=0.09, wl=0.22, o=0.93))   # 천 커튼(2026-12-08): 바닥에서 25cm 띄우고 깊은 주름, 살짝 비친다


def sink(cx, wall_y, d, w=0.44):
    """세면대(2026-12-03): 베드와 베드 사이, 머리맡 벽에 붙인 반원 세면대. d: 방이 벽에서 뻗는 방향(+1 아래, -1 위)."""
    r = w / 2
    dep = min(0.26, r + 0.04)
    a(f'<path d="M{cx - r:.3f} {wall_y:.3f} L{cx - r:.3f} {wall_y + d * (dep - r):.3f} A{r:.3f} {r:.3f} 0 0 {0 if d > 0 else 1} {cx + r:.3f} {wall_y + d * (dep - r):.3f} L{cx + r:.3f} {wall_y:.3f} Z" fill="#fff" stroke="#2f6b4f" stroke-width="0.03"/>')
    a(f'<ellipse cx="{cx:.3f}" cy="{wall_y + d * dep * 0.5:.3f}" rx="{r * 0.6:.3f}" ry="{dep * 0.3:.3f}" fill="#d5e3ea" stroke="#5f7f8c" stroke-width="0.02"/>')
    y0 = wall_y if d > 0 else wall_y - dep
    # 3D(2026-12-09 사용자: 네모 상자라 서랍장과 헷갈린다): 벽걸이 상판 + 위에 올린 둥근 볼 + 꺾인 수전 + 아래 배수관 + 위 거울. 바닥까지 막힌 상자가 아니다
    BOX3.append(dict(x=cx - r, y=y0, w=w, d=dep, h=0.06, z=0.76, c='#e9e1d6'))                       # 상판(벽에 붙은 선반)
    BOX3.append(dict(cyl=1, x=cx - 0.15, y=y0 + dep / 2 - 0.15 + d * 0.02, w=0.3, d=0.3, h=0.13, z=0.82, c='#ffffff'))   # 둥근 볼
    BOX3.append(dict(cyl=1, x=cx - 0.09, y=y0 + dep / 2 - 0.09 + d * 0.02, w=0.18, d=0.18, h=0.01, z=0.945, c='#b9cdd6'))  # 볼 안쪽 물
    fy = wall_y + (0.02 if d > 0 else -0.05)
    BOX3.append(dict(x=cx - 0.02, y=fy, w=0.04, d=0.04, h=0.3, z=0.82, c='#6f777c'))                 # 수전 기둥
    BOX3.append(dict(x=cx - 0.015, y=min(fy, fy + d * 0.12), w=0.03, d=0.15, h=0.03, z=1.09, c='#8e979c'))   # 수전 꺾인 토출구
    BOX3.append(dict(cyl=1, x=cx - 0.02, y=fy, w=0.04, d=0.04, h=0.46, z=0.3, c='#b8bcbf'))            # 배수관
    BOX3.append(dict(x=cx - 0.22, y=wall_y + (0.005 if d > 0 else -0.015), w=0.44, d=0.02, h=0.6, z=1.2, c='#8fb0c0'))   # 거울


def bed(x, y, vertical=True, head=-1):   # head: 머리(베개) 쪽. -1 북(위), +1 남(아래)
    global H3
    w, d = (0.75, 1.9) if vertical else (1.9, 0.75)
    H3 = 0.6
    rect(x, y, w, d, FUR, 'rx="0.08"')
    H3 = 0.68
    if vertical:
        rect(x + 0.12, y + (0.08 if head < 0 else d - 0.4), w - 0.24, 0.32, 'fill="#e9e1d6" stroke="#2f6b4f" stroke-width="0.02"', 'rx="0.06"')
    else:
        rect(x + 0.08, y + 0.12, 0.32, d - 0.24, 'fill="#e9e1d6" stroke="#2f6b4f" stroke-width="0.02"', 'rx="0.06"')
    H3 = None


def bed_set(bx, by, aisle, head, gap, busy=True, side_seat=False, ext=None, curtain=True, mid=False, drawn=None, dev=None):
    """대전지사와 같은 관리실 구성(2026-12-04): 베드마다 ㄱ자 커튼(세로 변 + 발치), 미용기기 1대, 관리사 의자.
    bx, by: 베드 왼쪽 위. aisle: 세로 커튼을 치는 쪽(+1 동, -1 서). 보통 옆 베드 쪽이지만, 문이 옆에 있으면 문 쪽에 친다. head: 머리 쪽(-1 북, +1 남). gap: 두 베드 사이 간격.
    busy: 관리 중이면 커튼을 펼치고 손님·관리사를 둔다. 아니면 커튼을 레일 끝으로 젖히고 사람이 없다(대전과 같은 규칙).
    side_seat: 머리맡이 좁은 방(관리 2)은 관리사가 베드 바깥쪽 옆, 머리 가까이에 앉는다.
    2026-12-07: 커튼은 가운데만 막는다 — 발치 커튼을 없애고 세로 한 장만. 2인실은 두 베드 사이 한가운데 한 장(mid=True인 베드가 그리고, 옆 베드는 curtain=False), 1인실은 커튼 없음(2026-12-09).
    drawn: 커튼을 친 상태를 따로 정한다(2인실은 한 베드만 관리 중이어도 친다)."""
    out = -aisle                                                     # 바깥쪽 방향
    off = gap / 2 if mid else min(0.12, gap / 2 - 0.03)
    ax = bx + 0.75 + off if aisle > 0 else bx - off                 # 통로 쪽 커튼
    ext = ext or (0.62 if side_seat else 0.33)
    ox = bx - ext if aisle > 0 else bx + 0.75 + ext                 # 발치 커튼의 바깥쪽 끝
    hy = by + 0.05 if head < 0 else by + 1.85                        # 머리 쪽 시작(세면대를 비켜 간다)
    fy = by + 1.9 + 0.18 if head < 0 else by - 0.18                  # 발치
    y1, y2 = min(hy, fy), max(hy, fy)
    x1, x2 = min(ax, ox), max(ax, ox)
    if curtain:
        shut = busy if drawn is None else drawn
        a(f'<line x1="{ax:.3f}" y1="{hy:.3f}" x2="{ax:.3f}" y2="{fy:.3f}" stroke="#8a8178" stroke-width="0.02"/>')   # 레일
        BOX3.append(dict(x=ax - 0.02, y=y1, w=0.04, d=y2 - y1, h=0.04, z=WALL_H - 0.08, c='#8a8178'))
        # 천: 치면 끝까지, 아니면 머리 쪽 끝 0.3m로 모은다
        if shut:
            cy1, cy2 = y1, y2
        else:
            cy1, cy2 = (hy, hy + 0.3) if head < 0 else (hy - 0.3, hy)
        n = max(8, int((cy2 - cy1) / 0.02))
        wv = [0.05 * math.sin((cy2 - cy1) * k / n / (0.24 if shut else 0.08) * 2 * math.pi) for k in range(n + 1)]
        a('<polyline points="' + ' '.join(f'{ax + wv[k]:.3f},{cy1 + (cy2 - cy1) * k / n:.3f}' for k in range(n + 1)) + '" fill="none" stroke="#b08968" stroke-width="0.03"/>')
        BOX3.append(dict(x=ax - 0.02, y=cy1, w=0.04, d=cy2 - cy1, h=WALL_H - 0.25, z=0.25, c='#f6efe2', curtain=1, cc='#f6efe2', amp=0.09, wl=0.22, o=0.93))   # 천 커튼(2026-12-08): 바닥에서 25cm 띄우고 깊은 주름, 살짝 비친다
    # 관리사 의자: 머리맡(벽과 베드 사이) 또는 바깥쪽 옆
    edge = bx if aisle > 0 else bx + 0.75                            # 베드 바깥쪽 변
    if side_seat:
        sx, sy = edge + out * 0.28, (by + 0.3 if head < 0 else by + 1.6)
        look = (-out, 0)                                             # 베드를 본다
    else:
        sx, sy = bx + 0.375, (by - 0.27 if head < 0 else by + 1.9 + 0.27)
        look = (0, -head)
    a(f'<circle cx="{sx:.3f}" cy="{sy:.3f}" r="0.16" fill="#fff" stroke="#2f6b4f" stroke-width="0.03"/>')
    BOX3.append(dict(x=sx - 0.16, y=sy - 0.16, w=0.32, d=0.32, h=0.45, z=0, c='#5f6b73'))
    # 미용기기: 베드 바깥쪽. 받침 + 본체 + 화면
    dout = dev or out                                                # dev: 기기를 놓는 쪽(+1/-1)을 따로 정한다(2026-12-09 관리 1 북쪽 베드: 진열장 앞을 비운다)
    dedge = bx if dout < 0 else bx + 0.75
    mx = dedge + dout * 0.05 - (0.3 if dout < 0 else 0)
    my = (by + (0.85 if side_seat else 0.2)) if head < 0 else (by + 1.9 - (0.85 if side_seat else 0.2) - 0.35)
    a(f'<rect x="{mx:.3f}" y="{my:.3f}" width="0.3" height="0.35" rx="0.04" fill="#dfe3e6" stroke="#5f6b73" stroke-width="0.025"/>')
    # 3D(2026-12-09 사용자: 네모 상자라 헷갈린다): 바퀴 달린 카트 — 바퀴 4개 + 받침 + 기둥 + 회청색 본체 + 위에 큰 검은 화면
    for wx_, wy_ in ((0.04, 0.04), (0.26, 0.04), (0.04, 0.31), (0.26, 0.31)):
        BOX3.append(dict(ball=1, x=mx + wx_, y=my + wy_, z=0.03, r=0.03, c='#2b2622', h=0))       # 바퀴
    BOX3.append(dict(x=mx, y=my, w=0.3, d=0.35, h=0.04, z=0.05, c='#8e979c'))                  # 받침
    BOX3.append(dict(x=mx + 0.13, y=my + 0.155, w=0.04, d=0.04, h=0.4, z=0.09, c='#b8bcbf'))   # 기둥
    BOX3.append(dict(x=mx + 0.03, y=my + 0.04, w=0.24, d=0.27, h=0.36, z=0.49, c='#c9d3da'))   # 본체(회청색)
    BOX3.append(dict(x=mx + 0.135, y=my + 0.045, w=0.03, d=0.26, h=0.22, z=0.87, c='#2b2622'))   # 화면(얇은 판)
    BOX3.append(dict(cyl=1, x=mx + 0.27, y=my + 0.02, w=0.05, d=0.05, h=0.18, z=0.85, c='#e9edf0'))   # 핸드피스 꽂이
    if busy:   # 손님(이불 + 머리)과 관리사(몸 + 머리). 3D에만 그린다
        py = by + 0.24 if head < 0 else by + 1.9 - 0.24              # 베개 위 머리
        BOX3.append(dict(x=bx + 0.09, y=(by + 0.42 if head < 0 else by + 0.1), w=0.57, d=1.38, h=0.13, z=0.6, c='#a9c4b8'))
        BOX3.append(dict(ball=1, x=bx + 0.375, y=py, z=0.8, r=0.1, c='#f0cfa8', h=0))
        BOX3.append(dict(x=sx - 0.18, y=sy - 0.12, w=0.36, d=0.24, h=0.5, z=0.45, c='#6f7b84'))
        BOX3.append(dict(ball=1, x=sx + look[0] * 0.04, y=sy + look[1] * 0.04, z=1.07, r=0.1, c='#f0cfa8', h=0))
        BOX3.append(dict(ball=1, x=sx - look[0] * 0.02, y=sy - look[1] * 0.02, z=1.1, r=0.1, c='#4a3526', h=0))


def transposed(fn):
    """세로 베드용 그리기 함수를 가로 베드에 쓴다: 좌표를 (y, x)로 넘겨 그리게 한 뒤, 그려진 것의 x와 y를 다시 맞바꾼다."""
    n_out, n_box = len(out), len(BOX3)
    fn()
    out[n_out:] = ['<g transform="matrix(0 1 1 0 0 0)">'] + out[n_out:] + ['</g>']
    for b in BOX3[n_box:]:
        b['x'], b['y'] = b['y'], b['x']
        if 'w' in b:
            b['w'], b['d'] = b['d'], b['w']


def door(hx, hy, r, quad):
    """hx, hy: 경첩. quad: 열리는 사분면(E/S 조합). 문짝과 호를 그린다."""
    dx = r if 'E' in quad else -r
    dy = r if 'S' in quad else -r
    sweep = 1 if quad in ('ES', 'WN') else 0
    a(f'<path d="M{hx:.2f} {hy:.2f} L{hx + dx:.2f} {hy:.2f} A{r} {r} 0 0 {sweep} {hx:.2f} {hy + dy:.2f}" fill="#fff" fill-opacity="0.6" stroke="#6b6259" stroke-width="0.03"/>')


def dim(x1, y1, x2, y2, label, off=0.0):
    a(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#2f6b4f" stroke-width="0.025"/>')
    if y1 == y2:
        text((x1 + x2) / 2, y1 - 0.08 + off, label, 0.2, '#2f6b4f')
    else:
        a(f'<text x="{x1 - 0.08 + off:.2f}" y="{(y1 + y2) / 2:.2f}" font-size="0.2" fill="#2f6b4f" text-anchor="middle" transform="rotate(-90 {x1 - 0.08 + off:.2f} {(y1 + y2) / 2:.2f})" {T}>{label}</text>')


# ── 바닥 ──────────────────────────────────────────────────────
# 사무공간(2026-12-07 건축 도면 사진): 관리실 동쪽(D열~E열 8,100)이 니즈퍼샌드 토마톡 사무실이다. 동쪽 끝은 기둥 사이로 내민 곡면 유리(1,500 + 600)
XE = EAST + 8.1                              # E열(동쪽 벽)
XB, BAY_N, BAY_S, BAY_R = XE + 1.4, 1.7, 12.4, 0.6   # 곡면 유리 베이: 양 끝 기둥 사이, 가운데가 0.6m 더 나온다(EST: 도면 비율)
ARC = [(XB + BAY_R * (1 - (2 * k / 16 - 1) ** 2), BAY_N + (BAY_S - BAY_N) * k / 16) for k in range(17)]
floor = [(TOP_X, 0), (XE, 0), (XE, BAY_N)] + ARC + [(XE, BAY_S), (XE, Y4), (NOOK[0], Y4), (NOOK[0], Y3 + NOOK[1]), (0, Y3 + NOOK[1]), (0, Y1), (TOP_X, Y1)]
a('<polygon points="' + ' '.join(f'{x:.2f},{y:.2f}' for x, y in floor) + '" fill="#f6f1e8" stroke="#3a3632" stroke-width="0.24" stroke-linejoin="miter"/>')

# 구역 바탕색
rect(0, Y1, R1_W, R1_D, 'fill="#f4e3d3"')                                  # 관리 1
rect(CORE_X, WC_Y, R2_W, R2_D, 'fill="#f4e3d3"')                           # 관리 2
rect(CORE_X, 0, R2_W, LOBBY_Y, 'fill="#dedad3"')                           # 계단·승강기·전실
rect(CORE_X, LOBBY_Y, R2_W, WC_Y - LOBBY_Y, 'fill="#d5e3ea"')              # 화장실
rect(0, Y3, NOOK[0], NOOK[1], 'fill="#e5e0d6"')                            # 남서쪽 기계실
bx = NOOK[0]
BX = []
for name, w in BOT:
    rect(bx, Y3, w, BOT_D, 'fill="#e6efdc"' if name == '상담실' else 'fill="#f4e3d3"')
    BX.append((name, bx, w))
    bx += w + 0.15

# ── 창(스케치의 초록 표시, 서쪽 벽) ────────────────────────────
for wy, wh in ((Y1 + 1.5, 1.3), (Y2 + 0.1, 1.2), (Y3 - 1.5, 1.5)):
    rect(-0.12, wy, 0.24, wh, 'fill="#9ccf6a"')

# ── 벽 ────────────────────────────────────────────────────────
W = 0.15
rect(CORE_X - W, 0, W, Y2 + 0.9, WALL)                                      # 계단·화장실 덩어리의 서쪽 벽
rect(EAST - 0.12, 0, 0.24, Y4, WALL)                                        # D열 벽: 관리실 / 사무공간(예전에는 바깥벽으로 그렸다)
rect(CORE_X - W, 3.4, W, 1.2, 'fill="#f6f1e8"')                             # 전실 서쪽 문 자리: 문짝 0.9m + 옆 고정창 0.3m(2026-12-07 현장 사진)
rect(CORE_X, LOBBY_Y - W / 2, R2_W, W, WALL)                                # 전실 / 화장실
# 화장실 입구(2026-12-07 현장 사진): 승강기에서 내리면 정면이 화장실 벽이다. 벽에 스테인리스 틀을 두른 입구(폭 약 1.6m)가 있고,
# 그 안 가운데를 흰 가림판(폭 약 1.0m)이 막아서 양옆으로 돌아 들어간다. 사진에서 왼쪽이 남자, 오른쪽이 여자 화장실. 치수는 사진 비율로 잡았다(EST)
WCD_X = CORE_X + 2.9                                                        # 입구 가운데 = 승강기 문 정면
rect(WCD_X - 0.8, LOBBY_Y - W / 2, 1.6, W, 'fill="#f6f1e8"')                # 입구 자리
for jx in (WCD_X - 0.88, WCD_X + 0.8):
    a(f'<rect x="{jx:.2f}" y="{LOBBY_Y - 0.13:.2f}" width="0.08" height="0.26" fill="#b8bcc0" stroke="#7d8388" stroke-width="0.02"/>')
    BOX3.append(dict(x=jx, y=LOBBY_Y - 0.13, w=0.08, d=0.26, h=2.18, z=0, c='#b8bcc0'))           # 스테인리스 틀(세로)
BOX3.append(dict(x=WCD_X - 0.88, y=LOBBY_Y - 0.13, w=1.76, d=0.26, h=0.08, z=2.1, c='#b8bcc0'))   # 스테인리스 틀(위)
a(f'<rect x="{WCD_X - 0.5:.2f}" y="{LOBBY_Y + 0.5:.2f}" width="1.0" height="0.06" fill="#fff" stroke="#6b6259" stroke-width="0.025"/>')
BOX3.append(dict(x=WCD_X - 0.5, y=LOBBY_Y + 0.5, w=1.0, d=0.06, h=2.1, z=0, c='#f4f4f2'))         # 가운데 흰 가림판(지금은 환영 문구가 붙어 있다)
# 가림판 안내 사인(2026-12-07): 계단·승강기에서 내리면 정면으로 보이는 면. TOMATOK VIP LOUNGE 로고 아래에 양쪽 방향 안내를 붙인다. 오른쪽(서)은 토마톡 VIP 라운지, 왼쪽(동)은 니즈퍼샌드 토마톡 사무실
LOGO3.append(dict(x=WCD_X, y=LOBBY_Y + 0.494, w=0.62, h=0.602, z=1.18, ry=math.pi))
TEXT3.append(dict(x=WCD_X, y=LOBBY_Y + 0.494, w=2.0, h=0.09, z=1.02, ry=math.pi, s='토마톡 VIP 라운지  →'))             # 오른쪽(서)
TEXT3.append(dict(x=WCD_X, y=LOBBY_Y + 0.494, w=2.0, h=0.09, z=0.86, ry=math.pi, s='←  니즈퍼샌드 토마톡 사무실'))      # 왼쪽(동)
text(WCD_X, LOBBY_Y + 0.42, '방향 안내 사인', 0.15, '#6b6259')
rect(WCD_X - 0.04, LOBBY_Y + 0.56, 0.08, WC_Y - W / 2 - LOBBY_Y - 0.56, 'fill="#c9c4bb"')         # 남·여 사이 칸막이
for sx_ in (WCD_X - 0.8, WCD_X + 0.74):
    rect(sx_, LOBBY_Y + W / 2, 0.06, 0.95, 'fill="#c9c4bb"')                                      # 입구 안쪽 양옆 벽: 옆으로 돌아 들어가는 길을 만든다
rect(CORE_X - W, WC_Y - W / 2, R2_W + W, W, NEW)                            # 화장실 / 관리 2 (붉은 벽)
rect(CORE_X - W, LOBBY_Y, W, WC_Y - LOBBY_Y, NEW)
# 관리 1 / 린넨창고 벽(2026-12-09 사용자 3D 표시): 관리 1에서 보면 왼쪽(서) 진열장, 가운데 뚫린 입구에 커튼, 오른쪽(동)은 막힌 벽. 여닫이 문은 없다
# 2026-12-09 사용자: 진열장은 현장처럼 서쪽 벽 모서리에 딱 붙인다. 이 구간 뒤는 린넨창고가 아니라서 벽을 뚫지 않고 관리 1 쪽으로 0.3m 나온다
# 2026-12-09 사용자(현장): 장은 서쪽 벽 끝(모서리)에 붙은 매립장이다. 앞면이 벽과 일자, 위 2.1~2.4는 벽. 폭은 넓지 않고 가운데 칸막이 없다
LN_DX, LN_W = 1.85, 0.8                                                     # 커튼 입구 0.8m
DSP_X, DSP_W, DSP_D = 0.12, 0.9, 0.3                                         # 진열장: 서쪽 벽 안쪽 면(0.12)부터 폭 0.9, 깊이 0.3(EST: 현장 실측 전)
rect(TOP_X, Y1 - W / 2, LN_DX - TOP_X, W, NEW)                              # 위 칸 / 관리 1 (붉은 벽)
rect(LN_DX + LN_W, Y1 - W / 2, CORE_X - LN_DX - LN_W, W, NEW)
rect(LN_DX, Y1 - W / 2, LN_W, W, 'fill="#f6f1e8"')                          # 입구 자리
# 2026-12-09 사용자(현장): 진열장 앞면과 벽이 일자다. 진열장 옆 벽과 입구 동쪽 벽(세면대 벽)은 관리 1 쪽으로 0.3m 두꺼워 진열장 앞면과 한 면이 된다
rect(DSP_X + DSP_W, Y1 + W / 2, LN_DX - DSP_X - DSP_W, DSP_D, NEW)        # 진열장 옆 벽(두께 +0.3, 진열장 앞면과 일자)
rect(LN_DX + LN_W, Y1 + W / 2, R1_W - 0.05 - LN_DX - LN_W, DSP_D, NEW)    # 입구 동쪽 벽(두께 +0.3, 세면대가 붙는다)
DSP_B = Y1 + W / 2                                                          # 진열장 뒤판 = 관리 1 쪽 벽면
a(f'<rect x="{DSP_X:.2f}" y="{DSP_B:.2f}" width="{DSP_W}" height="{DSP_D}" fill="#fff" stroke="#8a6a3f" stroke-width="0.03"/>')
BOX3.append(dict(x=DSP_X, y=DSP_B, w=DSP_W, d=0.02, h=2.1, z=0, c='#e3dccf'))                    # 뒤판(벽 쪽)
for sx_ in (DSP_X, DSP_X + DSP_W - 0.02):
    BOX3.append(dict(x=sx_, y=DSP_B, w=0.02, d=DSP_D, h=2.1, z=0, c='#e3dccf'))                  # 옆판(가운데 칸막이 없음)
BOX3.append(dict(x=DSP_X, y=DSP_B, w=DSP_W, d=DSP_D, h=WALL_H - 2.1, z=2.1, c='#f4f1ea'))          # 장 위는 벽(매립)
for zz in (0, 0.4, 0.8, 1.2, 1.6, 2.08):
    BOX3.append(dict(x=DSP_X, y=DSP_B, w=DSP_W, d=DSP_D, h=0.02, z=zz, c='#e3dccf'))             # 선반 5칸
text(DSP_X + DSP_W / 2, DSP_B + 0.2, '진열장', 0.12, '#8a6a3f')
sheer(LN_DX, LN_DX + LN_W, Y1, True)                                        # 입구 커튼(천장 레일에서 바닥까지)
text(LN_DX + LN_W / 2, Y1 + 0.32, '커튼 입구', 0.13, '#8a6a3f')
plate3(LN_DX + LN_W / 2, Y1 + W / 2 + 0.02, 'S', 'STAFF ONLY', '린넨창고')     # 이름표: 관리 1 쪽 입구 위
glass(R1_W - 0.05, Y1, 0.1, R1_D, 'W', (Y2 - 0.95, Y2 - 0.05), name=('CARE ROOM 1', '관리실 1'))              # 관리 1 유리벽(동)
glass(0, Y2 - 0.05, R1_W, 0.1, 'N', letter=True)                                          # 관리 1 유리벽(남)
rect(R1_W - 0.05, Y2 - 0.95, 0.1, 0.9, 'fill="#f6f1e8"')                    # 관리 1 문 자리
glass(CORE_X - W, WC_Y, W, R2_D, 'E')                                        # 관리 2 유리벽(서)
glass(CORE_X - W, WC_Y + R2_D - 0.05, R2_W + W, 0.1, 'N', (EAST - 1.0, EAST - 0.1), letter=True, name=('CARE ROOM 2', '관리실 2'))   # 관리 2 유리벽(남). 문은 동쪽(오른쪽) 끝(2026-12-04 현장 확인)
rect(EAST - 1.0, WC_Y + R2_D - 0.05, 0.9, 0.1, 'fill="#f6f1e8"')              # 관리 2 문 자리
rect(0, Y3 - W / 2, BX[0][1], W, NEW)                                       # 기계실 윗벽
# 상담실 홀 쪽 벽(2026-12-07 사용자 스케치): 문은 홀에서 볼 때 왼쪽(동쪽, 관리 3 옆) 끝. 그 오른쪽에 VIP LOUNGE 아트월, 아트월 오른쪽(서쪽 끝)에 화장품 진열대
# 2026-12-07 수정: 화장품은 아트월 오른쪽으로 옮기고, 진열대는 튀어나오지 않게 벽 두께(0.15m) 안에 넣는다(깊이 0.18m, 홀 쪽으로 3cm만 나온다)
CS_X, CS_E = BX[0][1], BX[0][1] + BX[0][2]
CS_DOOR = CS_E - 1.0                                                        # 문 자리 시작(폭 0.9m, 동쪽 끝에 문설주 0.1m)
AW_W = 1.4                                                                  # 아트월 폭
DS_X, DS_W, DS_D = CS_X, CS_DOOR - CS_X - AW_W, 0.18                        # 화장품 진열대: 서쪽 끝, 폭 0.96m
AW_X = DS_X + DS_W                                                          # 아트월 시작
CS_F = Y3 - W / 2                                                           # 벽의 홀 쪽 면
rect(AW_X, Y3 - W / 2, AW_W, W, ART)                                        # 아트월 벽
glass(CS_DOOR, Y3 - W / 2, 1.0, W, 'S', curtain=False)
plate3(CS_DOOR + 0.45, Y3 - W / 2 - 0.02, 'N', 'CONSULTING ROOM', '상담실')   # 라운지 상담실 문 위 이름표(홀 쪽). 문짝·레일은 방 안쪽이라 벽면에 바로 붙인다                        # 문 둘레는 유리 그대로(기존 유리문). 커튼은 없다
for fx in (AW_X, AW_X + AW_W - 0.1):
    BOX3.append(dict(x=fx, y=CS_F - 0.06, w=0.1, d=0.06, h=WALL_H, z=0, c='#e3d9c8'))             # 아트월 양옆 베이지 기둥
BOX3.append(dict(x=AW_X, y=CS_F - 0.2, w=AW_W, d=0.2, h=0.12, z=WALL_H - 0.12, c='#e3d9c8'))      # 아트월 위 캐노피(간접 조명 자리)
a(f'<rect x="{AW_X:.2f}" y="{CS_F - 0.06:.3f}" width="{AW_W}" height="0.06" fill="#e3d9c8" stroke="#8a8178" stroke-width="0.02"/>')
# 화장품 진열대: 벽 자리에 짜 넣는 매립장. 뒷판은 상담실 쪽 벽면, 앞은 홀 쪽 벽면에서 3cm. 높이 2.1m, 선반 5단, 그 위는 벽
DS_Y = CS_F - 0.03
a(f'<rect x="{DS_X:.2f}" y="{DS_Y:.3f}" width="{DS_W:.2f}" height="{DS_D}" fill="#fff" stroke="#8a6a3f" stroke-width="0.035"/>')
BOX3.append(dict(x=DS_X, y=Y3 + W / 2 - 0.02, w=DS_W, d=0.02, h=WALL_H, z=0, c='#e9e2d6'))        # 뒷판(상담실 쪽 벽면)
BOX3.append(dict(x=DS_X, y=CS_F, w=DS_W, d=W - 0.02, h=WALL_H - 2.1, z=2.1, c='#e9e2d6'))         # 진열대 위 벽
for fx in (DS_X, DS_X + DS_W - 0.03):
    BOX3.append(dict(x=fx, y=DS_Y, w=0.03, d=DS_D - 0.02, h=2.1, z=0, c='#d9d0c2'))               # 옆판
BOX3.append(dict(x=DS_X, y=DS_Y, w=DS_W, d=DS_D - 0.02, h=0.4, z=0, c='#f4efe6'))                 # 하부 수납장
for zz in (0.4, 0.75, 1.1, 1.45, 1.8, 2.07):
    BOX3.append(dict(x=DS_X, y=DS_Y, w=DS_W, d=DS_D - 0.02, h=0.03, z=zz, c='#d9d0c2'))           # 선반, 윗판
    if zz < 2:
        for k in range(5):
            BOX3.append(dict(x=DS_X + 0.1 + 0.17 * k, y=DS_Y + 0.04, w=0.08, d=0.07, h=0.16 if k % 2 else 0.11, z=zz + 0.03, c='#f4f1ea' if (k + int(zz * 10)) % 3 else '#c9a27c'))   # 화장품
rect(BX[0][1] + BX[0][2], Y3 - W / 2, 0.15, W, NEW)
for _k, (name, x0, w) in enumerate(BX[1:]):
    glass(x0, Y3 - W / 2, w, W, 'S', (x0 + 0.1, x0 + 1.0), letter=True, name=(f'CARE ROOM {3 + _k}', f'관리실 {3 + _k}'))                  # 관리 3·4 유리벽(홀 쪽)
    rect(x0 + w, Y3 - W / 2, 0.15, W, NEW)
rect(BX[2][1] + BX[2][2], Y3 - W / 2, EAST - BX[2][1] - BX[2][2], W, NEW)
rect(NOOK[0] - W, Y3, W, BOT_D, NEW)                                        # 상담실 서쪽 벽
for name, x0, w in BX:
    rect(x0 + w, Y3, 0.15, BOT_D, NEW)                                      # 아래 방 사이 벽
LOGO3.append(dict(x=AW_X + AW_W / 2, y=CS_F - 0.012, w=0.9, h=0.874, z=1.0, ry=math.pi, c='#fbf3e4'))   # 아트월 로고: 홀(북쪽)을 본다
text(AW_X + AW_W / 2, CS_F - 0.2, 'VIP LOUNGE 아트월', 0.17)
text(DS_X + DS_W / 2, CS_F - 0.2, '화장품 진열대', 0.17)
# 문 자리: 상담실, 관리 3, 관리 4
# 기계실 문(2026-12-03): 항상 닫혀 있는 쇠문. 벽을 뚫지 않고 닫힌 문짝으로 그린다
a(f'<rect x="0.15" y="{Y3 - W / 2 - 0.02:.3f}" width="0.8" height="{W + 0.04:.2f}" fill="#8e979c" stroke="#4d565b" stroke-width="0.03"/>')
BOX3.append(dict(x=0.15, y=Y3 - W / 2 - 0.02, w=0.8, d=W + 0.04, h=2.1, z=0, c='#8e979c'))
BOX3.append(dict(x=0.82, y=Y3 - W / 2 - 0.06, w=0.04, d=0.04, h=0.12, z=0.95, c='#3a3632'))   # 손잡이
rect(CS_DOOR, Y3 - W / 2, 0.9, W, 'fill="#f6f1e8"')   # 상담실 문은 홀에서 볼 때 왼쪽(동쪽, 관리 3 옆) 끝(2026-12-07 사용자 스케치로 바로잡음. 12-04에는 서쪽 끝으로 잘못 그렸다)
rect(BX[1][1] + 0.1, Y3 - W / 2, 0.9, W, 'fill="#f6f1e8"')
rect(BX[2][1] + 0.1, Y3 - W / 2, 0.9, W, 'fill="#f6f1e8"')
# 기둥 600 × 600
rect(COL[0], COL_Y, COL[1], COL[1], 'fill="#c8553d" stroke="#7d2f20" stroke-width="0.04"')

# ── 계단·승강기·화장실(위치만) ─────────────────────────────────
rect(CORE_X + 0.05, 0.1, 0.5, 3.3, 'fill="#c9c4bb"')                         # 설비 샤프트
rect(CORE_X + 1.9, 1.2, 2.0, 1.9, 'fill="#bdb7ad" stroke="#3a3632" stroke-width="0.06"')
BOX3[-1]['o'] = 0.22                                                          # 승강기 덩어리는 3D에서 반투명(2026-12-07): 뒤의 화장실 입구와 안내 사인이 가려지지 않게
text(CORE_X + 2.9, 2.25, '엘리베이터', 0.26, weight='600')   # 2026-12-08 사용자: 3D 이름 표시에도 나오게
for k in range(7):
    a(f'<line x1="{CORE_X + 0.8:.2f}" y1="{0.45 + 0.35 * k:.2f}" x2="{CORE_X + 1.8:.2f}" y2="{0.45 + 0.35 * k:.2f}" stroke="#8d867b" stroke-width="0.03"/>')
    a(f'<line x1="{CORE_X + 4.0:.2f}" y1="{0.45 + 0.35 * k:.2f}" x2="{CORE_X + 5.6:.2f}" y2="{0.45 + 0.35 * k:.2f}" stroke="#8d867b" stroke-width="0.03"/>')
text(CORE_X + 3.0, 4.05, '전실', 0.3, weight='600')
text(WCD_X + 1.6, 6.3, '화장실(남)', 0.26, weight='600')   # 승강기에서 볼 때 왼쪽(동)
text(WCD_X - 1.6, 6.3, '화장실(여)', 0.26, weight='600')   # 오른쪽(서)
def steel_door(xc, y1, y2, side=None):
    """전실 출입문(2026-12-07 현장 사진): 진회색 철문. 문짝에 큰 불투명 유리, 도어락. side: 옆 고정창 (시작, 끝) — 세로로 긴 유리 3칸. 3D에는 닫힌 모습으로 넣는다."""
    BOX3.append(dict(x=xc - 0.025, y=y1, w=0.05, d=y2 - y1, h=2.1, z=0, c='#4a4d52'))                       # 문짝
    BOX3.append(dict(x=xc - 0.032, y=y1 + 0.2, w=0.064, d=y2 - y1 - 0.4, h=1.6, z=0.3, c='#e6ecee'))        # 불투명 유리
    lock_y = y2 - 0.16 if side and side[0] >= y2 - 0.01 else y1 + 0.08                                      # 도어락: 고정창 쪽(경첩 반대쪽) 끝
    BOX3.append(dict(x=xc - 0.05, y=lock_y, w=0.1, d=0.07, h=0.22, z=0.95, c='#1c1c1c'))
    if side:
        s1, s2 = side
        a(f'<rect x="{xc - 0.035:.3f}" y="{s1:.2f}" width="0.07" height="{s2 - s1:.2f}" fill="#4a4d52"/>')
        BOX3.append(dict(x=xc - 0.025, y=s1, w=0.05, d=s2 - s1, h=2.1, z=0, c='#4a4d52'))                   # 옆 고정창 틀
        for zz in (0.45, 1.0, 1.55):
            BOX3.append(dict(x=xc - 0.032, y=(s1 + s2) / 2 - 0.05, w=0.064, d=0.1, h=0.45, z=zz, c='#e6ecee'))   # 세로 유리 3칸


door(CORE_X - W, 3.4, 0.9, 'WS')                                             # 전실에서 복도로(토마톡 VIP 라운지 입구)
steel_door(CORE_X - W / 2, 3.4, 4.3, (4.3, 4.6))                             # 문짝은 북쪽 0.9m, 고정창은 남쪽 0.3m(사진에서 문을 볼 때 왼쪽)
steel_door(EAST, 3.4, 4.3, (4.3, 4.6))                                       # 동쪽 문(니즈퍼샌드 토마톡 사무실)도 같은 철문 + 옆 고정창(2026-12-07). 마주 보는 문이라 전실에서 보면 좌우가 반대(고정창·손잡이가 오른쪽)
# 전실 동선(2026-12-07 사용자 설명): 계단을 올라오거나 승강기에서 내리면 화장실 입구가 정면이고, 오른쪽(서)으로 가면 토마톡 VIP 라운지, 왼쪽(동)으로 가면 니즈퍼샌드 토마톡 사무실이다
rect(EAST - 0.12, 3.4, 0.24, 1.2, 'fill="#f6f1e8"')                          # 전실 동쪽 문 자리(니즈퍼샌드 토마톡 사무실로). 위치는 서쪽 문과 마주 보게 잡았다(EST)
door(EAST - 0.12, 3.4, 0.9, 'ES')
text(CORE_X + 0.25, 4.3, '← 토마톡 VIP 라운지', 0.2, '#6b6259', 'start')

# ── 문 ────────────────────────────────────────────────────────
# 관리 1~4(2026-12-07 확정): 유리문을 떼고 목재 슬라이딩 문으로 한다(glass()에서 그린다). 여닫이 문짝은 그리지 않는다
# 상담실 문(2026-12-07): 유리 여닫이 대신 관리실과 같은 목재 슬라이딩으로 통일. 홀 쪽은 아트월이라 레일을 방 안쪽 벽면에 달고, 문짝은 아트월 뒤(서쪽)로 밀린다
_lc, _l1, _l2 = Y3 + W / 2 + 0.03, CS_DOOR - 0.05, CS_DOOR + 0.95
_ln = lambda u1, u2, st, sty: f'<line class="door-slide {st}" x1="{u1:.3f}" y1="{_lc:.3f}" x2="{u2:.3f}" y2="{_lc:.3f}" {sty}/>'
a(_ln(_l1, _l2, 'st-closed', 'stroke="#c9a77c" stroke-width="0.09"'))
a(_ln(_l1 - 1.0, _l2 - 1.0, 'st-closed', 'stroke="#c9a77c" stroke-width="0.04" stroke-dasharray="0.1 0.07"'))
a(_ln(_l1 - 1.0, _l2 - 1.0, 'st-open', 'stroke="#c9a77c" stroke-width="0.09"'))
for _st, _sh in (('closed', 0), ('open', -1.0)):
    BOX3.append(dict(x=_l1 + _sh, y=_lc - 0.02, w=_l2 - _l1, d=0.04, h=2.1, z=0, c='#c9a77c', door='slide', st=_st))            # 문짝
    BOX3.append(dict(x=_l2 - 0.12 + _sh, y=_lc + 0.02, w=0.03, d=0.03, h=0.3, z=0.9, c='#2b2622', door='slide', st=_st))        # 손잡이(방 안쪽)
    BOX3.append(dict(x=_l2 - 0.12 + _sh, y=_lc - 0.05, w=0.03, d=0.03, h=0.3, z=0.9, c='#2b2622', door='slide', st=_st))   # 손잡이(홀 쪽 면)
BOX3.append(dict(x=_l1 - 1.0, y=_lc - 0.03, w=_l2 - _l1 + 1.0, d=0.06, h=0.06, z=2.1, c='#3a3632', door='slide'))                 # 위 레일(방 안쪽 벽면)

# ── 1차 배치(제안) ────────────────────────────────────────────
def hanger(x0, y0, face, L=0.6, D=0.3, label=True, bag=False):
    """정면 옷걸이(2026-12-07): 방이 좁아서 옷장 대신, 벽면 패널(폭 0.6 × 높이 2.0m)에 옷 앞면이 보이게 건다. 아래 가방 칸(깊이 0.3 × 높이 0.45m)만 튀어나온다.
    x0, y0: 차지하는 자리의 왼쪽 위. face: 열린 쪽(N/S/E/W). 옷은 뒷판과 나란히 걸려 깊이를 적게 쓴다."""
    horiz = face in 'NS'                                             # 벽을 따라 가로로 놓인다
    def bx(u1, u2, v1, v2, h, z, c):                                 # u: 폭 방향, v: 뒷판에서 열린 쪽으로
        if face == 'E': return dict(x=x0 + v1, y=y0 + u1, w=v2 - v1, d=u2 - u1, h=h, z=z, c=c)
        if face == 'W': return dict(x=x0 + D - v2, y=y0 + u1, w=v2 - v1, d=u2 - u1, h=h, z=z, c=c)
        if face == 'S': return dict(x=x0 + u1, y=y0 + v1, w=u2 - u1, d=v2 - v1, h=h, z=z, c=c)
        return dict(x=x0 + u1, y=y0 + D - v2, w=u2 - u1, d=v2 - v1, h=h, z=z, c=c)
    # 2026-12-07 수정: 벽과 일체형. 벽면에 붙인 우드 패널(두께 2cm)에 옷을 납작하게 걸고, 아래 가방 칸(높이 0.45m)만 0.3m 튀어나온다
    WOOD, EDGE = '#d8c3a5', '#c8a47e'
    BOX3.append(bx(0, L, 0, 0.02, 2.0, 0, WOOD))                     # 벽면 패널
    BOX3.append(bx(L / 2 - 0.2, L / 2 + 0.2, 0.02, 0.05, 0.03, 1.74, '#8a7d70'))             # 걸이(패널에서 3cm)
    BOX3.append(bx(L / 2 - 0.22, L / 2 + 0.22, 0.03, 0.06, 0.72, 1.0, '#f4f1ea'))            # 걸린 옷 1벌(앞면이 보인다)
    if not bag:   # 2026-12-09 사용자: 바닥 가방 칸은 서서 갈아입을 때 발에 걸리고, 베드 옆 바구니는 뜬금없다. 가방은 옷과 같이 — 옷걸이 패널 허리 높이(0.8m)의 얕은 선반(깊이 0.22)에 올린다
        BOX3.append(bx(0, L, 0.02, 0.22, 0.025, 0.8, EDGE))           # 가방 선반(허리 높이라 발밑이 비어 서 있을 자리가 그대로다)
        BOX3.append(bx(L / 2 - 0.15, L / 2 + 0.15, 0.04, 0.2, 0.22, 0.825, '#5c4030'))           # 가방
        r_ = bx(0, L, 0, 0.22, 0, 0, '')
        a(f'<rect x="{r_["x"]:.2f}" y="{r_["y"]:.2f}" width="{r_["w"]:.2f}" height="{r_["d"]:.2f}" fill="#f3e6d2" stroke="#8a6a3f" stroke-width="0.03" stroke-dasharray="0.06 0.04"/>')
        text(r_["x"] + r_["w"] / 2, r_["y"] + r_["d"] / 2 + 0.04, '옷·가방', 0.09, '#8a6a3f')
        return
    BOX3.append(bx(0, L, 0, D, 0.03, 0.42, EDGE))                    # 가방 칸 윗판(앉아서 신발 신는 턱도 된다)
    for u in (0, L - 0.02):
        BOX3.append(bx(u, u + 0.02, 0, D, 0.42, 0, EDGE))            # 가방 칸 옆판
    BOX3.append(bx(L / 2 - 0.17, L / 2 + 0.17, 0.06, 0.22, 0.26, 0, '#5c4030'))              # 가방
    w2, h2 = (L, D) if horiz else (D, L)
    a(f'<rect x="{x0:.2f}" y="{y0:.2f}" width="{w2:.2f}" height="{h2:.2f}" fill="#f3e6d2" stroke="#8a6a3f" stroke-width="0.03"/>')
    if horiz:
        a(f'<line x1="{x0 + L / 2:.2f}" y1="{y0 + 0.04:.2f}" x2="{x0 + L / 2:.2f}" y2="{y0 + D - 0.04:.2f}" stroke="#8a6a3f" stroke-width="0.03"/>')
    else:
        a(f'<line x1="{x0 + 0.04:.2f}" y1="{y0 + L / 2:.2f}" x2="{x0 + D - 0.04:.2f}" y2="{y0 + L / 2:.2f}" stroke="#8a6a3f" stroke-width="0.03"/>')


# 2026-12-03: 방마다 세면대는 베드와 베드 사이 머리맡 벽에, 베드 머리는 세면대 쪽(대전과 같은 방식)
# 2026-12-04: 관리실을 대전지사와 같게 — 베드마다 ㄱ자 커튼과 기기, 유리는 그라데이션 시트지 + 안쪽 쉬폰 커튼, 문은 목재 슬라이딩(2026-12-07 확정)
def booth(segs):
    """탈의 칸 커튼(2026-12-07): 천장 레일을 따라 치는 커튼. segs: (x1, y1, x2, y2, 친 상태). 안 친 변은 시작점 쪽에 0.25m로 모아 둔다."""
    for x1, y1, x2, y2, closed in segs:
        a(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="#8a8178" stroke-width="0.02"/>')
        L = math.hypot(x2 - x1, y2 - y1); ux, uy = (x2 - x1) / L, (y2 - y1) / L
        cl = L if closed else 0.25
        ex, ey = x1 + ux * cl, y1 + uy * cl
        n = max(6, int(cl / 0.02)); wl = 0.24 if closed else 0.08
        pts = ' '.join(f'{x1 + ux * cl * k / n - uy * 0.05 * math.sin(cl * k / n / wl * 2 * math.pi):.3f},{y1 + uy * cl * k / n + ux * 0.05 * math.sin(cl * k / n / wl * 2 * math.pi):.3f}' for k in range(n + 1))
        a(f'<polyline points="{pts}" fill="none" stroke="#b08968" stroke-width="0.03" stroke-dasharray="0.08 0.04"/>')
        if abs(ux) > abs(uy):
            BOX3.append(dict(x=min(x1, x2), y=y1 - 0.02, w=L, d=0.04, h=0.04, z=WALL_H - 0.08, c='#8a8178'))
            BOX3.append(dict(x=min(x1, ex), y=y1 - 0.02, w=cl, d=0.04, h=WALL_H, z=0, c='#efe6d6', curtain=1, wl=wl))
        else:
            BOX3.append(dict(x=x1 - 0.02, y=min(y1, y2), w=0.04, d=L, h=0.04, z=WALL_H - 0.08, c='#8a8178'))
            BOX3.append(dict(x=x1 - 0.02, y=min(y1, ey), w=0.04, d=cl, h=WALL_H, z=0, c='#efe6d6', curtain=1, wl=wl))


def booth_round(cx, cy, r, a1, a2, closed=True):
    """둥근 탈의 커튼(2026-12-07, 대전과 같은 방식): 모서리 (cx, cy)를 중심으로 반지름 r인 원호 레일. a1→a2는 각도(도, 동쪽 0°, 남쪽 90°). 안 친 커튼은 a1 쪽 끝에 모아 둔다."""
    A1, A2 = math.radians(a1), math.radians(a2)
    pt = lambda t, rr=r: (cx + rr * math.cos(t), cy + rr * math.sin(t))
    (sx_, sy_), (ex_, ey_) = pt(A1), pt(A2)
    a(f'<path d="M{sx_:.3f} {sy_:.3f} A{r} {r} 0 0 {1 if a2 > a1 else 0} {ex_:.3f} {ey_:.3f}" fill="none" stroke="#8a8178" stroke-width="0.02"/>')
    f = 1 if closed else 0.25
    n = 60; wl = 0.24 if closed else 0.08
    pts = ' '.join('%.3f,%.3f' % pt(A1 + (A2 - A1) * f * k / n, r + 0.05 * math.sin(r * abs(A2 - A1) * f * k / n / wl * 2 * math.pi)) for k in range(n + 1))
    a(f'<polyline points="{pts}" fill="none" stroke="#b08968" stroke-width="0.03" stroke-dasharray="0.08 0.04"/>')
    BOX3.append(dict(arc=1, x=cx, y=cy, r=r, a1=A1, a2=A2, f=f, wl=wl, w=0.01, d=0.01, h=WALL_H, z=0, c='#efe6d6'))


def bagbin(x, y, w=0.3, d=0.4):
    """가방 바구니(2026-12-09 사용자): 뚜껑 달린 라탄 바구니. 베드 발치 쪽 옆에 베드마다 1개, 손님이 누워서도 자기 가방이 보인다."""
    a(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{d:.2f}" rx="0.04" fill="#ead9bf" stroke="#8a6a3f" stroke-width="0.03"/>')
    text(x + w / 2, y + d / 2 + 0.04, '가방', 0.1, '#8a6a3f')
    BOX3.append(dict(x=x, y=y, w=w, d=d, h=0.4, z=0, c='#c9a87c'))
    BOX3.append(dict(x=x - 0.01, y=y - 0.01, w=w + 0.02, d=d + 0.02, h=0.03, z=0.4, c='#a8875e'))   # 뚜껑


def towel(x, y, w, d, cosme=False):
    """수건장(2026-12-07, 대전과 같은 구성): 아래는 문 달린 보관함(높이 0.6m), 위는 뚫린 선반 2단(1.2m까지)에 수건을 쌓아 둔다.
    cosme: 맨 위 칸(0.9~1.2)에 화장품을 둔다(2026-12-09 관리 3·4, 폭 0.6m로 넓힘)."""
    a(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{d:.2f}" rx="0.02" fill="#fff" stroke="#2f6b4f" stroke-width="0.035"/>')
    text(x + w / 2, y + d / 2 + 0.05, '수건·화장품' if cosme else '수건', 0.1 if cosme else 0.13)
    BOX3.append(dict(x=x, y=y, w=w, d=d, h=0.6, z=0, c='#f4efe6'))
    for zz in (0.6, 0.9, 1.2):
        BOX3.append(dict(x=x, y=y, w=w, d=d, h=0.025, z=zz, c='#c8a47e'))
    lw = w >= d
    for e in (0, (w if lw else d) - 0.02):
        BOX3.append(dict(x=x + e, y=y, w=0.02, d=d, h=0.6, z=0.6, c='#c8a47e') if lw else dict(x=x, y=y + e, w=w, d=0.02, h=0.6, z=0.6, c='#c8a47e'))
    if cosme:   # 화장품 병: 맨 위 칸에 한 줄
        L_ = (w if lw else d) - 0.1
        for k in range(int(L_ / 0.08)):
            hh = 0.12 + 0.05 * (k % 3)
            u_ = 0.07 + 0.08 * k
            BOX3.append(dict(x=x + u_, y=y + d / 2 - 0.03, w=0.05, d=0.05, h=hh, z=0.925, c=('#f2e8dc', '#d9c2a3', '#ffffff')[k % 3]) if lw else dict(x=x + w / 2 - 0.03, y=y + u_, w=0.05, d=0.05, h=hh, z=0.925, c=('#f2e8dc', '#d9c2a3', '#ffffff')[k % 3]))
    for zz in ((0.625,) if cosme else (0.625, 0.925)):
        for k in range(int(((w if lw else d) - 0.1) / 0.26)):
            BOX3.append(dict(x=x + 0.07 + 0.26 * k, y=y + 0.04, w=0.2, d=d - 0.08, h=0.16, z=zz, c='#ffffff') if lw else dict(x=x + 0.04, y=y + 0.07 + 0.26 * k, w=w - 0.08, d=0.2, h=0.16, z=zz, c='#ffffff'))


# 관리 1(2026-12-04): 베드 2대를 가로로 눕힌다. 문(동쪽 벽)으로 들어서면 정면인 서쪽 벽이 머리맡이다. 베드 사이 0.9m, 머리맡 0.55m에 관리사가 앉는다
def r1_beds():   # 세로 베드용 함수에 (y, x)로 넘겨 그린다. transposed()가 다시 맞바꾼다
    for k, aisle in ((0, 1), (1, -1)):
        bed(Y1 + 0.45 + 1.65 * k, 0.55)
        bed_set(Y1 + 0.45 + 1.65 * k, 0.55, aisle, -1, 0.9, curtain=k == 0, mid=True, dev=1 if k == 0 else None)   # 두 베드 관리 중. 커튼은 베드 사이 가운데 한 장. 북쪽 베드 기기는 베드 사이 쪽(진열장 앞을 비운다)
transposed(r1_beds)
sink(R1_W - 0.05 - 0.27, Y1 + W / 2 + DSP_D, 1)                             # 세면대(2026-12-09 사용자 3D 표시): 수도가 북쪽 벽(린넨창고 쪽) 동쪽 끝, 유리벽 모서리에 생겼다. 커튼 입구 동쪽 벽에 단다
# 관리 1 탈의 칸(2026-12-07, 12-09 1개로 줄임): 모서리 탈의 칸(0.95 × 0.87m, ㄱ자 레일 커튼)를 따로 쓴다. 옷걸이도 칸마다 1개
# 북쪽 벽 가운데는 린넨창고 커튼 입구다. 칸 A는 남서쪽 모서리, 칸 B는 남쪽 벽과 문 쪽 옷걸이 뒷판이 만드는 모서리. 두 칸 사이 0.5m를 띄워 커튼도 따로다
# 수건은 바로 붙은 린넨창고에서 꺼낸다(수건장 없음)
# 2026-12-09 사용자: 베드 2대 방은 옷걸이 2개(가방은 베드 옆 바구니). 남서 모서리를 끼고 서쪽 벽과 남쪽 벽에 하나씩, 커튼 반지름 1.0m
# 2026-12-09 사용자: 옷·가방 세트는 탈의 칸 안에 둔다(칸 커튼은 거의 안 치고 열어 둘 것 같다). 가방은 바닥이 아니라 허리 높이 얕은 선반이라 발밑은 빈다
hanger(0.1, Y2 - 0.95, 'E')                                           # 세트 1: 서쪽 벽(칸 안)
hanger(0.4, Y2 - 0.35, 'N')                                           # 세트 2: 남쪽 벽(칸 안)
booth_round(0.1, Y2 - 0.05, 1.0, 0, -90, False)   # 커튼은 남쪽(유리벽) 끝에 모은다: 서쪽 벽 옷걸이와 겹치지 않게(2026-12-09)
# 2026-12-09 사용자: 관리실마다 탈의 칸은 1개. 문(동쪽)에서 먼 칸 A만 남기고 칸 B와 그 옷걸이를 뺐다
text(0.8, Y2 - 0.6, '탈의', 0.15)
# 관리 2: 베드 2대(머리 북쪽), 사이 1.0m. 3대는 너무 좁아 2대로 줄였다(2026-12-03)
for k in range(2):
    bed(CORE_X + 1.75 + 1.75 * k, WC_Y + 0.25)
sink(CORE_X + 1.75 + 0.75 + 0.24, WC_Y + 0.08, 1)                    # 세면대(2026-12-09 사용자 3D 표시): 수도가 서쪽 베드 머리 동쪽 모서리 뒤 벽에 생겼다. 베드 사이 서쪽 베드에 붙여 단다
# 관리 2(2026-12-04): 문이 동쪽 끝에 있어서, 두 베드 모두 세로 커튼을 문 쪽(동)에 친다. 열린 쪽이 문을 보지 않는다. 베드 사이는 서쪽 베드의 커튼이 가른다
bed_set(CORE_X + 3.5, WC_Y + 0.25, 1, -1, 1.0, True, True, 0.88, curtain=False)      # 한 베드만 관리 중. 머리맡이 0.25m라 관리사는 옆에 앉는다
bed_set(CORE_X + 1.75, WC_Y + 0.25, 1, -1, 1.0, False, True, mid=True, drawn=True)   # 베드 사이 가운데 커튼 한 장
# 관리 2 탈의 칸(2026-12-07, 12-09 다시 2칸): 모서리 탈의 칸(0.95 × 0.95m, ㄱ자 레일 커튼). 옷걸이도 칸마다 1개
# 동쪽 베드는 북동쪽 모서리(문으로 들어와 바로 앞), 서쪽 베드는 북서쪽 모서리(그 베드의 열린 쪽). 방의 양 끝이라 서로 안 보인다
T2 = WC_Y + 0.08
# 2026-12-09 사용자(3D 캡처에 표시): 북서쪽 칸 맞은편 북동쪽 모서리(문으로 들어와 바로 앞)에도 탈의 칸을 하나 더 둔다. 베드마다 1칸, 칸마다 옷걸이 1개
hanger(EAST - 0.42, T2 + 0.1, 'W')                                    # 북동 칸 안: 동쪽 벽에 옷·가방 세트
booth_round(EAST - 0.12, T2, 0.95, 180, 90)
text(EAST - 0.72, T2 + 0.6, '탈의', 0.15)
hanger(CORE_X + 0.2, T2, 'S')                                         # 북서 칸 안: 북쪽 벽에 옷·가방 세트(서쪽은 유리벽)
booth_round(CORE_X + 0.05, T2, 0.95, 90, 0, False)   # 커튼은 서쪽(유리벽) 끝에 모은다: 북쪽 벽 옷걸이와 겹치지 않게(2026-12-09)
text(CORE_X + 0.52, T2 + 0.72, '탈의', 0.15)
towel(CORE_X + 0.22, WC_Y + 1.25, 0.3, 0.9, cosme=True)               # 수건·화장품장: 서쪽 유리벽 앞(쉬폰 커튼 안쪽), 탈의 칸 남쪽. 위 칸 화장품
# 관리 3, 4(2026-12-04): 베드 1대씩(머리 남쪽). 문이 북서쪽이라 베드는 동쪽으로 붙인다. 2026-12-09 사용자: 베드 1대인 방은 베드 옆 커튼(가림막)을 없앤다
for name, x0, w in BX[1:]:
    r4 = name == '관리 4'
    # 관리 4(2026-12-09 사용자 3D 표시): 세면대가 남서 모서리로 오면서 탈의 칸이 세면대를 감싸게 됐다. 탈의 칸을 남동 모서리로 옮기고,
    # 그 자리를 비우려고 베드를 서쪽으로 당겨 기기를 베드 서쪽에 둔다(관리 3은 그대로: 베드 동쪽, 기기 동쪽, 탈의 칸 남서)
    bx = x0 + 0.85 if r4 else x0 + w - 0.75 - 0.6                      # 관리 3: 동쪽 벽에서 0.6m(기기 자리)
    bed(bx, Y4 - 2.45, True, 1)                                        # 머리맡 0.55m에 관리사가 앉는다
    # 세면대(2026-12-09 사용자 3D 표시): 수도가 관리 3·4 사이 벽의 남쪽 끝에 생겼다. 관리 3은 남동 모서리, 관리 4는 남서 모서리에 붙여 남쪽 벽에 단다
    sink(x0 + w - 0.27 if name == '관리 3' else x0 + 0.27, Y4 - 0.12, -1)     # 바깥벽은 두께 0.24m 가운데 선이 Y4라 안쪽 면은 Y4 - 0.12
    bed_set(bx, Y4 - 2.45, 1 if r4 else -1, 1, 1.0, r4, False, 0.6, curtain=False)   # 관리 3은 비어 있고 관리 4는 관리 중. 커튼 없음. 기기는 aisle 반대쪽
    towel(x0, Y3 + 1.3, 0.3, 0.6, cosme=True)                          # 수건·화장품장: 폭 0.6m(2026-12-09 넓힘), 위 칸 화장품
    if r4:
        hanger(x0 + w - 0.65, Y4 - 0.42, 'N')                          # 옷·가방 세트: 탈의 칸 안 남쪽 벽(2026-12-09 사용자 3D 표시)
        booth_round(x0 + w, Y4 - 0.02, 0.95, 270, 180, False)          # 탈의 칸: 남동 모서리. 평소 열어 둔다(커튼은 동쪽 벽 쪽으로 모음)
        text(x0 + w - 0.6, Y4 - 0.55, '탈의', 0.15)
    else:
        # 탈의 칸(2026-12-07 사용자 스케치): 남서쪽 모서리에 반지름 1.05m 둥근 레일 커튼. 서쪽 벽에 벽 일체형 옷걸이
        # 문에서 가장 먼 안쪽 구석이라 문을 열어도 안 보인다. 갈아입을 때만 치고 평소에는 벽 쪽으로 젖혀 둔다. 수건장은 서쪽 벽 가운데
        hanger(x0 + 0.15, Y4 - 0.42, 'N')                              # 옷·가방 세트: 탈의 칸 안 남쪽 벽(커튼은 서쪽 벽 끝에 모으니 반대편 벽, 2026-12-09)
        booth_round(x0, Y4 - 0.02, 1.05, -90, 0, False)
        text(x0 + 0.62, Y4 - 0.75, '탈의', 0.15)
# 상담실(2026-12-03): 책상은 서쪽·동쪽 벽에서 1.2m 내밀고 가운데 통로 0.96m. 책상마다 의자 2(상담자·손님)
# 2026-12-07: 문이 동쪽 끝이라 문 바로 앞(북동) 책상은 문이 열리는 자리와 겹친다. 그 책상을 빼서 3개(북서 책상은 아트월 뒤라 되살렸다)
sx, sw = BX[0][1], BX[0][2]
for dx in (sx + 0.02, sx + sw - 1.22):
    for dy in (Y3 + 0.6, Y3 + 2.0):
        if dx > sx + 1 and dy < Y3 + 1:
            continue
        H3 = 0.72
        rect(dx, dy, 1.2, 0.6, FUR, 'rx="0.04"')
        H3 = None
        for cy in (dy - 0.27, dy + 0.87):
            a(f'<circle cx="{dx + 0.6:.2f}" cy="{cy:.2f}" r="0.19" {FUR}/>')
            BOX3.append(dict(x=dx + 0.41, y=cy - 0.19, w=0.38, d=0.38, h=0.45, z=0, c='#e9e1d6'))
# 발 마사지 자리(2026-12-07 사용자 설명): 의자 3개를 둔 곳은 일반 의자에 앉아 발만 마사지 받는 자리다. 안마의자가 아니다. 의자마다 앞에 발 마사지기 1대
# 서쪽 창과 기둥 사이 2.0m에 나란히. 등은 관리 1 쪽, 홀을 보고 앉는다
CH = 0.5
for k in range(3):
    mx, my = 0.15 + (CH + 0.04) * k, Y2 + 0.1
    a(f'<rect x="{mx:.3f}" y="{my:.2f}" width="{CH}" height="{CH}" rx="0.08" {FUR}/>')
    a(f'<rect x="{mx:.3f}" y="{my:.2f}" width="{CH}" height="0.1" rx="0.04" fill="#e9e1d6" stroke="#2f6b4f" stroke-width="0.02"/>')
    BOX3.append(dict(x=mx, y=my + 0.08, w=CH, d=CH - 0.08, h=0.08, z=0.38, c='#e9e1d6'))        # 좌판
    BOX3.append(dict(x=mx, y=my, w=CH, d=0.08, h=0.85, z=0, c='#e9e1d6'))                       # 등받이
    for lx, ly in ((mx + 0.02, my + 0.1), (mx + CH - 0.06, my + 0.1), (mx + 0.02, my + CH - 0.06), (mx + CH - 0.06, my + CH - 0.06)):
        BOX3.append(dict(x=lx, y=ly, w=0.04, d=0.04, h=0.38, z=0, c='#8a8178'))                  # 다리
    fx, fy = mx + 0.05, my + CH + 0.08                                                           # 발 마사지기(0.4 × 0.4 × 0.24m)
    a(f'<rect x="{fx - 0.02:.3f}" y="{fy - 0.01:.2f}" width="0.44" height="0.42" rx="0.1" fill="#ededea" stroke="#6e7378" stroke-width="0.02"/>')
    for hx_ in (fx + 0.1, fx + 0.3):
        a(f'<ellipse cx="{hx_:.3f}" cy="{fy + 0.2:.2f}" rx="0.07" ry="0.15" fill="#3a3d47"/>')
    BOX3.append(dict(foot=1, x=fx + 0.2, y=fy + 0.2, w=0, d=0, h=0.22, z=0, c='#ededea'))       # 발마사지기(2026-12-08 사용자 사진): 흰 둥근 몸체 + 짙은 회색 발 패드 2개
text(0.95, Y2 + 1.25, '의자 3 · 발 마사지', 0.16)
# 화분은 뺐다(2026-12-04). 그 자리(의자와 기둥 사이 0.26m)에 넣었던 인출식 수납장도 뺐다(2026-12-04: 자리가 거기가 아니다). 비워 둔다
# 커피장(2026-12-09 사용자 참고 사진, 같은 날 -90° 돌림): 통로(동쪽)를 본다. 동쪽에서 보면 왼쪽(남)이 기둥 600, 오른쪽(북)이 기둥과 관리 1 유리벽 사이 공간 500 → 폭 1,100
# 상판 높이 900(걸레받이 100 + 몸통 770 + 상판 30), 상판 앞선은 기둥 동쪽 면보다 300 앞. 기둥 앞은 깊이 300 하부장(남쪽 끝 모서리 둥글게)
# 오른쪽 칸: 니치 뒤판은 기둥 면에서 300 안쪽(니치·하부장 깊이 600), 니치 높이 900(900~1,800, 2026-12-09 사용자: 750에서 높임), 상부장 1,800~2,400(높이 600, 깊이 320: 앞면을 기둥 마감면과 맞춤)
# 니치 뒤판 뒤(서쪽 300): 위쪽은 발마사지 쪽에서 여는 양말 수납장, 아래쪽은 막음(아래 참조). 기둥 동쪽 면은 마감판 20 + COFFEE & TEA 사인
CF_FX = COL[0] + COL[1]                                  # 기둥 동쪽 면 2.6
CF_B, CF_F = CF_FX - 0.3, CF_FX + 0.3                    # 니치 뒤판 선 2.3, 상판 앞선 2.9
CF_Y = Y2 + 0.05                                         # 유리벽에서 0.05 띄운 선 = 오른쪽 칸 북쪽 끝
CF_S = COL_Y + COL[1]                                    # 기둥 남쪽 면 = 장 남쪽 끝 7.55
# 니치 뒤 막힌 칸
a(f'<rect x="{COL[0]}" y="{CF_Y:.2f}" width="{CF_B - COL[0]:.2f}" height="{COL_Y - CF_Y:.2f}" fill="#d9d0c2" stroke="#8a8178" stroke-width="0.03"/>')
BOX3.append(dict(x=COL[0], y=CF_Y, w=CF_B - COL[0], d=COL_Y - CF_Y, h=WALL_H - 0.87, z=0.87, c='#d9d0c2'))   # 아래(0~0.87)는 오른쪽 하부장 서랍이 뒤까지 들어온다
# 니치 뒤 칸의 위쪽(1,000~2,400)은 발마사지 쪽(서쪽)에서 여는 수납장(2026-12-09 사용자: 부직포 양말을 넣어 둔다). 선반 2단
# 문은 한 짝(폭 0.48m, 2026-12-09 사용자: 폭이 작아 양문 대신). 경첩은 유리벽 쪽(북)이라 다 열면 유리벽 쪽에 붙는다. 열 때 맨 끝 의자는 비운다
# 문 아래 끝이 1,000이라 의자 등받이(0.85m) 위로 열린다. 아래쪽(0~1,000)은 의자·발마사지기를 치워야 해서 문을 내지 않고 막는다
DR = COL_Y - CF_Y - 0.02
BOX3.append(dict(x=COL[0] - 0.012, y=CF_Y + 0.01, w=0.012, d=DR, h=1.38, z=1.0, c='#e3dccf'))       # 문 1짝(커피장과 같은 베이지)
BOX3.append(dict(x=COL[0] - 0.03, y=COL_Y - 0.08, w=0.02, d=0.02, h=0.14, z=1.15, c='#3a3632'))      # 손잡이(경첩 반대쪽, 남)
a(f'<path d="M{COL[0]:.2f} {CF_Y + 0.01 + DR:.2f} A{DR:.2f} {DR:.2f} 0 0 1 {COL[0] - DR:.2f} {CF_Y + 0.01:.2f} L{COL[0]:.2f} {CF_Y + 0.01:.2f}" fill="none" stroke="#8a6a3f" stroke-width="0.02"/>')
text(COL[0] + 0.15, CF_Y + 0.3, '양말', 0.11, '#8a6a3f')
BOX3.append(dict(x=CF_B, y=CF_Y, w=0.02, d=COL_Y - CF_Y, h=0.9, z=0.9, c='#c8a47e'))                # 니치 뒤판(우드)
# 하부장 + 상판: 기둥 앞(깊이 300)과 오른쪽 칸(깊이 600)이 한 줄
a(f'<path d="M{CF_B:.2f} {CF_Y:.2f} H{CF_F:.2f} V{CF_S - 0.1:.2f} A0.1 0.1 0 0 1 {CF_F - 0.1:.2f} {CF_S:.2f} H{CF_FX:.2f} V{COL_Y:.2f} H{CF_B:.2f} Z" {FUR}/>')
a(f'<rect x="{CF_B + 0.03:.2f}" y="{CF_Y + 0.03:.2f}" width="0.32" height="{COL_Y - CF_Y - 0.06:.2f}" fill="none" stroke="#2f6b4f" stroke-width="0.02" stroke-dasharray="0.06 0.04"/>')   # 상부장(점선)
# 2026-12-09 사용자: 오른쪽 하부장은 니치 뒤 아래까지 깊이 900으로 늘리고 통로 쪽에서 쓴다. 서랍 대신 문 1짝 + 선반 1단(비용). 긴 종이컵 줄을 깊이로 눕혀 넣는다
for x_, y_, w_, d_ in ((CF_FX, COL_Y, 0.3, COL[1]), (COL[0], CF_Y, 0.9, COL_Y - CF_Y)):
    BOX3.append(dict(x=x_, y=y_ + 0.01, w=w_ - 0.06, d=d_ - 0.02, h=0.1, z=0, c='#b9ad9c'))       # 걸레받이(안으로 60 들임)
    BOX3.append(dict(x=x_, y=y_, w=w_, d=d_, h=0.77, z=0.1, c='#e3dccf'))                        # 하부장 몸통
BOX3.append(dict(x=CF_B, y=CF_Y, w=0.6, d=COL_Y - CF_Y, h=0.03, z=0.87, c='#f4efe6'))
BOX3.append(dict(x=CF_F, y=COL_Y - 0.06, w=0.02, d=0.02, h=0.14, z=0.66, c='#3a3632'))          # 오른쪽 하부장 문 손잡이(문 1짝)             # 상판(오른쪽 칸)
BOX3.append(dict(x=CF_FX, y=COL_Y, w=0.3, d=COL[1], h=0.03, z=0.87, c='#f4efe6'))                 # 상판(기둥 앞)
BOX3.append(dict(x=CF_F, y=COL_Y - 0.004, w=0.005, d=0.008, h=0.72, z=0.13, c='#b9ad9c'))         # 하부장 문 나눔선(기둥 앞 1짝, 오른쪽 1짝)
BOX3.append(dict(x=CF_FX, y=COL_Y, w=0.02, d=COL[1], h=WALL_H - 0.9, z=0.9, c='#e3dccf'))          # 기둥 마감판(상판 위)
BOX3.append(dict(x=CF_B, y=CF_Y, w=0.32, d=COL_Y - CF_Y, h=WALL_H - 1.8, z=1.8, c='#e3dccf'))     # 상부장(1짝)
# 니치 안: 커피머신(폭 340 × 깊이 400 × 높이 600). 폭 500이라 정수기는 들어가지 않는다
a(f'<rect x="{CF_B + 0.06:.2f}" y="{CF_Y + 0.08:.2f}" width="0.4" height="0.34" rx="0.04" fill="#3a3632"/>')
BOX3.append(dict(x=CF_B + 0.06, y=CF_Y + 0.08, w=0.4, d=0.34, h=0.6, z=0.9, c='#2b2622'))          # 커피머신
BOX3.append(dict(x=CF_FX + 0.08, y=COL_Y + 0.2, w=0.14, d=0.2, h=0.12, z=0.9, c='#ffffff'))        # 기둥 앞 상판: 컵 트레이
text(CF_F + 0.08, COL_Y + 0.1, '커피장 1,100 (상판 900)', 0.14, anchor='start')
# 기둥 홀 쪽 면의 얕은 선반 2단(제품·잔 진열)은 뺐다(2026-12-07 사용자 표시). 기둥 면은 마감판만 두고 비운다
# 2026-12-09 사용자: 기둥 홀 쪽(남) 면과 발마사지 쪽(서) 면은 커피장과 같은 베이지 마감판만 대고 비운다(선반·액자·안내판 없음)
BOX3.append(dict(x=COL[0], y=COL_Y + COL[1], w=COL[1], d=0.015, h=WALL_H, z=0, c='#e3dccf'))       # 기둥 홀 쪽 마감판(기둥 폭만, 바닥~천장)
BOX3.append(dict(x=CF_FX, y=COL_Y + COL[1], w=0.3, d=0.015, h=0.87, z=0, c='#e3dccf'))             # 기둥 앞 하부장 옆면(상판 아래까지만, 2026-12-09 위로 튀어나온 판 정리)
BOX3.append(dict(x=COL[0] - 0.015, y=COL_Y, w=0.015, d=COL[1], h=WALL_H, z=0, c='#e3dccf'))         # 기둥 발마사지 쪽 마감판
# 신발장(2026-12-03): 전실 문으로 들어와 오른쪽(북쪽) 복도 끝, 붉은 벽에 붙인다(사용자가 3D에 표시한 자리)
SH_Y = Y1 + 0.08
a(f'<rect x="{R1_W + 0.07:.2f}" y="{SH_Y}" width="{COR_W - 0.04:.2f}" height="0.4" rx="0.03" fill="#e2c9a4" stroke="#8a6a3f" stroke-width="0.04"/>')
# 양문(문 2짝)이 달린 닫힌 장. 천장까지 닿는다. 문은 남쪽(들어오는 쪽)을 본다
SH_W = COR_W - 0.04
a(f'<line x1="{R1_W + 0.07 + SH_W / 2:.2f}" y1="{SH_Y + 0.28}" x2="{R1_W + 0.07 + SH_W / 2:.2f}" y2="{SH_Y + 0.4}" stroke="#8a6a3f" stroke-width="0.03"/>')
a(f'<line x1="{R1_W + 0.07:.2f}" y1="{SH_Y + 0.36}" x2="{R1_W + 0.07 + SH_W:.2f}" y2="{SH_Y + 0.36}" stroke="#8a6a3f" stroke-width="0.025"/>')
text(R1_W + COR_W / 2 + 0.05, SH_Y + 0.62, '신발장(양문·천장까지)', 0.17)
BOX3.append(dict(x=R1_W + 0.07, y=SH_Y, w=SH_W, d=0.37, h=WALL_H, z=0, c='#c8a47e'))                             # 몸통
for k in (0, 1):
    BOX3.append(dict(x=R1_W + 0.075 + (SH_W / 2) * k, y=SH_Y + 0.37, w=SH_W / 2 - 0.01, d=0.03, h=WALL_H - 0.04, z=0.02, c='#d9bc8f'))   # 문짝(천장까지)
    BOX3.append(dict(x=R1_W + 0.07 + SH_W / 2 + (0.04 if k else -0.07), y=SH_Y + 0.4, w=0.03, d=0.03, h=0.3, z=0.95, c='#6b4e2e'))   # 손잡이
# VIP LOUNGE 로고(2026-12-03): 입구(전실 문) 정면. 그 자리의 유리문은 막고(막힌 벽 1.2m), 그 위에 조명 없는 글자를 붙인다
LG_Y1, LG_Y2 = 3.4, 4.6
LOGO3.append(dict(x=R1_W + 0.105, y=4.0, w=0.7, h=0.68, z=1.21))   # ry가 없으면 동쪽을 본다
a(f'<rect x="{R1_W - 0.07:.2f}" y="{LG_Y1}" width="0.16" height="{LG_Y2 - LG_Y1:.2f}" fill="#d9d0c2" stroke="#8a8178" stroke-width="0.03"/>')
BOX3.append(dict(x=R1_W - 0.07, y=LG_Y1, w=0.16, d=LG_Y2 - LG_Y1, h=WALL_H, z=0, c='#e9e2d6'))
a(f'<rect x="{R1_W + 0.09:.2f}" y="3.65" width="0.04" height="0.7" fill="#5a4632"/>')
text(R1_W - 0.12, 4.02, 'VIP LOUNGE 로고', 0.15, '#5a4632', 'end')

# 홀 러그(2026-12-08): TV와 소파 사이를 한 덩어리로 묶는 2.5 × 2.3m 러그. 대전 고객 대기 러그와 같은 색. 소파 앞다리가 올라선다
RG_X, RG_Y, RG_W, RG_D = 0.55, Y2 + 1.1, 2.5, 2.3
a(f'<rect x="{RG_X}" y="{RG_Y:.2f}" width="{RG_W}" height="{RG_D}" rx="0.05" fill="#ece4d6" stroke="#b9ab94" stroke-width="0.02"/>')
BOX3.append(dict(x=RG_X, y=RG_Y, w=RG_W, d=RG_D, h=0.012, z=0, c='#d9d0c0'))
# 홀(2026-12-03): 서쪽 창 앞에 가로 1900 TV, 그 앞에 소파(TV를 본다). 소파 뒤(동쪽)는 입구에서 상담실까지 가는 통로. 안내 데스크는 없다
TV_Y = Y2 + 1.3
rect(0.14, TV_Y, 0.08, 1.9, 'fill="#2b2622"')
BOX3.append(dict(x=0.14, y=TV_Y, w=0.08, d=1.9, h=1.07, z=0.75, c='#1f1c1a'))
BOX3.append(dict(x=0.14, y=TV_Y + 0.75, w=0.3, d=0.4, h=0.75, z=0, c='#5a524a'))     # TV 스탠드
text(0.72, TV_Y + 0.35, 'TV 1900', 0.17)
SF_X, SF_Y, SF_L = 2.1, Y2 + 1.35, 1.8
# 소파(2026-12-07 사용자가 고른 제품 사진): 크림색 가죽 3인 소파. 등쿠션 3개, 네모난 팔걸이, 가는 크롬 다리. 도면은 그대로, 3D만 부품으로 그린다
a(f'<rect x="{SF_X}" y="{SF_Y}" width="0.85" height="{SF_L}" rx="0.06" fill="#f4eedf" stroke="#2f6b4f" stroke-width="0.03"/>')
a(f'<rect x="{SF_X + 0.67}" y="{SF_Y}" width="0.18" height="{SF_L}" rx="0.04" fill="#eadfc8" stroke="#2f6b4f" stroke-width="0.02"/>')
_cw = (SF_L - 0.3) / 3
for _lx in (SF_X + 0.03, SF_X + 0.79):
    for _ly in (SF_Y + 0.03, SF_Y + SF_L - 0.06):
        BOX3.append(dict(x=_lx, y=_ly, w=0.03, d=0.03, h=0.17, z=0, c='#c9cdd1'))                       # 크롬 다리
BOX3.append(dict(x=SF_X, y=SF_Y + 0.14, w=0.67, d=SF_L - 0.28, h=0.16, z=0.17, c='#eadfc8'))           # 몸통
BOX3.append(dict(x=SF_X + 0.67, y=SF_Y, w=0.18, d=SF_L, h=0.5, z=0.17, c='#eadfc8'))                   # 등판 틀
for _ay in (SF_Y, SF_Y + SF_L - 0.14):
    BOX3.append(dict(x=SF_X, y=_ay, w=0.67, d=0.14, h=0.43, z=0.17, c='#eadfc8'))                      # 팔걸이
for _k in range(3):
    BOX3.append(dict(x=SF_X + 0.01, y=SF_Y + 0.15 + _k * _cw, w=0.65, d=_cw - 0.02, h=0.12, z=0.33, c='#f4eedf'))   # 방석
    BOX3.append(dict(x=SF_X + 0.53, y=SF_Y + 0.16 + _k * _cw, w=0.14, d=_cw - 0.04, h=0.38, z=0.45, c='#f4eedf'))   # 등쿠션
    a(f'<line x1="{SF_X + 0.02}" y1="{SF_Y + 0.15 + _k * _cw:.3f}" x2="{SF_X + 0.67}" y2="{SF_Y + 0.15 + _k * _cw:.3f}" stroke="#2f6b4f" stroke-width="0.012"/>')
text(SF_X + 0.35, SF_Y + SF_L / 2 + 0.06, '소파', 0.17)
a(f'<circle cx="1.3" cy="{SF_Y + SF_L / 2:.2f}" r="0.3" {FUR}/>')
# 비정형 테이블(2026-12-08 사용자 요청): 둥근 테이블 대신 조약돌 모양 낮은 테이블. 긴 쪽 1.0m를 소파와 나란히, 폭 0.62m
# 월넛 상판(관리실 문과 같은 색, 두께 4cm) + 같은 모양을 0.7배로 줄인 검은 받침. 소파 앞과 0.5m, TV 스탠드와 0.6m 띄운다
def pebble(cx, cy, a_, b_, k=1.0, n=48):
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        r = 1 + 0.07 * math.sin(2 * t + 0.7) + 0.04 * math.sin(3 * t + 2.1)   # 한쪽이 살짝 부푼 조약돌
        pts.append([round(cx + a_ * k * r * math.cos(t), 3), round(cy + b_ * k * r * math.sin(t), 3)])
    return pts
_tc = (1.3, SF_Y + SF_L / 2)
_top = pebble(*_tc, 0.31, 0.5)
a('<path d="M' + ' L'.join(f'{x} {y}' for x, y in _top) + f' Z" {FUR}/>')
BOX3.append(dict(blob=_top, x=_tc[0], y=_tc[1], w=0, d=0, h=0.04, z=0.34, c='#5c4030'))           # 상판
BOX3.append(dict(blob=pebble(*_tc, 0.31, 0.5, 0.7), x=_tc[0], y=_tc[1], w=0, d=0, h=0.34, z=0, c='#2b2622'))   # 받침
# 화분은 넣지 않는다(2026-12-08 사용자: 서울 화분 빼기)
# 통로: 복도 끝에서 상담실 문까지
a(f'<path d="M4.15 {Y2 + 0.3:.2f} L4.08 {Y3 - 0.75:.2f} L{BX[0][1] + 0.55:.2f} {Y3 - 0.3:.2f}" fill="none" stroke="#b08968" stroke-width="0.05" stroke-dasharray="0.18 0.14"/>')
text(3.5, Y2 + 2.4, '통로', 0.2, '#8a6a45')
text(3.5, Y2 + 2.68, '입구 → 상담실', 0.15, '#8a6a45')

# ── 방 이름 ───────────────────────────────────────────────────
text(R1_W / 2 + 0.6, Y1 + 3.58, '관리 1', 0.34, weight='700')
text(R1_W / 2 + 0.6, Y1 + 3.85, '3.4 × 4.1m · 베드 2', 0.19, '#6b6259')
# 관리 2 이름은 서쪽 빈 자리에 둔다(2026-12-04): 남쪽 벽 앞에 두면 발치 커튼·쉬폰 커튼 선과 겹쳐 ㄱ자 커튼이 안 읽힌다
text(CORE_X + 0.72, WC_Y + 1.25, '관리 2', 0.34, weight='700')
text(CORE_X + 0.72, WC_Y + 1.52, '6.0 × 2.6m · 베드 2', 0.16, '#6b6259')
text(1.6, Y2 + 3.75, '홀 (대기)', 0.3, weight='700')
text(R1_W + COR_W / 2 + 0.05, Y1 + 2.9, '복도', 0.2)
text(2.1, 1.25, '린넨창고', 0.26, weight='600')
text(2.1, 1.52, '선반 D450 · 관리 1에서 출입', 0.16, '#6b6259')
# 린넨창고(2026-12-07): 관리 1에서 커튼 입구로 들어간다. 북·서·남쪽 벽에 ㄷ자 선반(남쪽은 커튼 입구 서쪽까지)(깊이 0.45m, 5단)에 린넨·수건, 가운데 통로 1.2m
# 문으로 들어가 오른쪽(동쪽)은 기존 샤워 시설 자리: 급수·배수가 있어서 세탁기·건조기를 여기에 둔다(사용자 제안)
LINEN_C = ('#f7f4ee', '#f7f4ee', '#e3ecdf', '#f7f4ee', '#efe2d3')
for lx, ly, lw, ld in ((TOP_X + 0.15, 0.15, 2.5, 0.45), (TOP_X + 0.15, 0.6, 0.45, 1.15), (TOP_X + 0.15, 1.75, LN_DX - TOP_X - 0.2, 0.45)):   # 남쪽 선반은 커튼 입구 서쪽까지만(2026-12-09)
    a(f'<rect x="{lx:.2f}" y="{ly:.2f}" width="{lw}" height="{ld}" fill="#fff" stroke="#2f6b4f" stroke-width="0.03"/>')
    for i_, zz in enumerate((0.1, 0.5, 0.9, 1.3, 1.7)):
        BOX3.append(dict(x=lx, y=ly, w=lw, d=ld, h=0.03, z=zz, c='#d9d0c2'))
        n_ = max(1, int(max(lw, ld) / 0.42))                           # 접어 쌓은 린넨·수건 더미(칸칸이)
        for k in range(n_):
            if lw >= ld:
                BOX3.append(dict(x=lx + 0.05 + (lw - 0.1) * k / n_, y=ly + 0.05, w=(lw - 0.1) / n_ - 0.05, d=ld - 0.1, h=0.16 + 0.06 * ((k + i_) % 3), z=zz + 0.03, c=LINEN_C[(k + i_) % 5]))
            else:
                BOX3.append(dict(x=lx + 0.05, y=ly + 0.05 + (ld - 0.1) * k / n_, w=lw - 0.1, d=(ld - 0.1) / n_ - 0.05, h=0.16 + 0.06 * ((k + i_) % 3), z=zz + 0.03, c=LINEN_C[(k + i_) % 5]))
    for px, py in ((lx, ly), (lx + lw - 0.04, ly), (lx, ly + ld - 0.04), (lx + lw - 0.04, ly + ld - 0.04)):
        BOX3.append(dict(x=px, y=py, w=0.04, d=0.04, h=1.95, z=0, c='#8a8178'))
SHW_X = 3.5                                                           # 샤워 시설 자리(동쪽 끝 1.05m). 위치·크기는 EST
a(f'<rect x="{SHW_X}" y="0.15" width="{CORE_X - W - SHW_X - 0.05:.2f}" height="2.0" fill="#dfeaf0" stroke="#7fa3b5" stroke-width="0.03" stroke-dasharray="0.1 0.06"/>')
BOX3.append(dict(x=SHW_X, y=0.15, w=CORE_X - W - SHW_X - 0.05, d=2.0, h=0.02, z=0, c='#dfeaf0'))          # 샤워 바닥(타일·배수)
text(SHW_X + 0.52, 1.75, '샤워 자리', 0.14, '#3f6a80')
text(SHW_X + 0.52, 1.95, '급수·배수', 0.13, '#3f6a80')
WM_X = CORE_X - W - 0.7
for wy, lab in ((0.2, '세탁'), (0.85, '건조')):                          # 세탁기·건조기(드럼, 나란히). 문은 서쪽(통로)을 본다
    a(f'<rect x="{WM_X:.2f}" y="{wy}" width="0.62" height="0.6" rx="0.04" fill="#fff" stroke="#3a3632" stroke-width="0.035"/>')
    a(f'<circle cx="{WM_X + 0.31:.2f}" cy="{wy + 0.3}" r="0.2" fill="none" stroke="#3a3632" stroke-width="0.025"/>')
    text(WM_X + 0.31, wy + 0.35, lab, 0.13)
    BOX3.append(dict(x=WM_X, y=wy, w=0.62, d=0.6, h=0.85, z=0, c='#f4f4f2'))
    BOX3.append(dict(x=WM_X - 0.02, y=wy + 0.12, w=0.02, d=0.36, h=0.36, z=0.25, c='#3a3632'))            # 둥근 문
    BOX3.append(dict(x=WM_X - 0.01, y=wy + 0.05, w=0.01, d=0.5, h=0.08, z=0.72, c='#8e979c'))             # 조작부
BOX3.append(dict(x=WM_X, y=0.2, w=0.62, d=1.25, h=0.03, z=0.86, c='#d9d0c2'))                              # 위 상판(수건 개는 자리)
BOX3.append(dict(x=CORE_X - W - 0.1, y=1.0, w=0.04, d=0.04, h=0.5, z=1.1, c='#b8bcc0'))                    # 샤워 수전(기존)
a(f'<rect x="{SHW_X + 0.05}" y="1.55" width="0.45" height="0.45" rx="0.06" fill="#efe2d3" stroke="#8a6a3f" stroke-width="0.03"/>')
BOX3.append(dict(x=SHW_X + 0.05, y=1.55, w=0.45, d=0.45, h=0.6, z=0, c='#d8c3a5'))                         # 빨랫감 바구니
text(NOOK[0] / 2, Y3 + 0.8, '기계실', 0.2, '#3a3632')
text(NOOK[0] / 2, Y3 + 1.05, '쇠문·닫힘', 0.14, '#6b6259')
for name, x0, w in BX:
    ly = Y3 + 1.6 if name == '상담실' else Y3 + 0.42
    text(x0 + w / 2, ly, name, 0.3, weight='700')
    beds = ' · 책상 3' if name == '상담실' else ' · 베드 1'
    if name == '상담실':
        text(x0 + w / 2, ly + 0.27, f'{w:.2f} × {BOT_D}m{beds}', 0.18, '#6b6259')
    else:   # 발치 커튼과 겹치는 자리라 바닥색 테두리를 둘러 읽히게 한다
        a(f'<text x="{x0 + w / 2:.2f}" y="{ly + 0.24:.2f}" font-size="0.16" fill="#6b6259" text-anchor="middle" stroke="#f4e3d3" stroke-width="0.09" paint-order="stroke" {T}>{w:.2f} × {BOT_D}m{beds}</text>')
text(EAST + 0.2, Y3 - 0.5, '업무시설·사무실 →', 0.2, '#6b6259', 'start')

# ── 치수 ──────────────────────────────────────────────────────
dim(0, Y1 + 0.32, R1_W, Y1 + 0.32, '3400')
dim(-0.45, Y1, -0.45, Y2, '4100')
dim(R1_W, Y1 + 2.4, CORE_X - W, Y1 + 2.4, '1200')
dim(0, COL_Y + 0.7, COL[0], COL_Y + 0.7, '2000')
dim(COL[0] + COL[1], COL_Y + 0.3, CORE_X - W, COL_Y + 0.3, '2140')
dim(-0.45, Y2, -0.45, Y3, '4500')
dim(CORE_X, WC_Y - 0.35, EAST, WC_Y - 0.35, '≒6000')
for name, x0, w in BX:
    dim(x0, Y4 + 0.4, x0 + w, Y4 + 0.4, f'{int(round(w * 1000))}')
dim(NOOK[0] - 0.45, Y3, NOOK[0] - 0.45, Y4, '3100')
dim(TOP_X, -0.3, R1_W, -0.3, '2700')
dim(R1_W, -0.3, CORE_X - W, -0.3, '1130')
text(COL[0] + 0.3, COL_Y + 0.36, '기둥', 0.16, '#fff')

# ── 사무공간(니즈퍼샌드 토마톡 사무실) ─────────────────────────
# 2026-12-07 건축 도면 사진대로 벽만 세운다. 치수는 도면에 적힌 값: 임원1 4100, 임원2 3800, 깊이 2900 / 임원4 2490, 임원3 ≒5100. 가구는 도면에 없어서 넣지 않는다
OX, ND = EAST + 0.12, 2.9
OFFICE, OPEN = 'fill="#e6efdc"', 'fill="#e5e0d6"'
E1_W, E4_W = 4.1, 2.49
a(f'<rect x="{OX:.2f}" y="0" width="{XE - OX:.2f}" height="{ND}" fill="#e6efdc"/>')
a(f'<rect x="{OX:.2f}" y="{Y3}" width="{XE - OX:.2f}" height="{BOT_D}" fill="#e6efdc"/>')
FLOOR3.append(dict(x=OX, y=0, w=XE - OX, d=ND, c='#e6efdc'))
FLOOR3.append(dict(x=OX, y=Y3, w=XE - OX, d=BOT_D, c='#e6efdc'))
rect(OX + E1_W, 0, W, ND, NEW)                                               # 임원1 / 임원2 (붉은 벽)
rect(OX + E4_W, Y3, W, BOT_D, NEW)                                           # 임원4 / 임원3 (붉은 벽)
# 임원실 앞벽은 도면의 파란 선: 유리 칸막이로 세운다(관리실 유리벽 선과 한 줄). 문은 도면에 그려진 자리의 여닫이
def office_front(y, gaps, into, part, names=()):
    rect(OX, y - 0.05, XE - OX, 0.1, GLASS)
    # 쉬폰 커튼은 넣지 않는다(2026-12-08 사용자: 사무공간 안은 커튼 빼기). 유리벽 가운데 화이트 그라데이션 시트지만 둔다
    for (g1, hinge_right), nm in zip(gaps, list(names) + [None] * len(gaps)):
        if nm:   # 문 위 이름표(2026-12-08): 강의실 쪽 면
            plate3(g1 + 0.45, y + 0.07 if into == 'N' else y - 0.07, 'S' if into == 'N' else 'N', nm, '')
        rect(g1, y - 0.05, 0.9, 0.1, 'fill="#f6f1e8"')
        door(g1 + 0.9 if hinge_right else g1, y, 0.9, ('W' if hinge_right else 'E') + into)
        BOX3.append(dict(x=g1, y=y - 0.02, w=0.9, d=0.04, h=2.1, z=0, c='#cfd8dc', o=0.55))                       # 닫힌 유리문
        BOX3.append(dict(x=(g1 + 0.06) if hinge_right else (g1 + 0.81), y=y - 0.05, w=0.03, d=0.1, h=0.3, z=0.95, c='#3a3632'))   # 손잡이
office_front(ND, [(OX + E1_W - 1.0, True), (OX + E1_W + W + 0.1, False)], 'N', (OX + E1_W, OX + E1_W + W), ('정숙영 이사', '정형신 이사'))   # 임원1·2: 칸막이 벽 양옆에 문
office_front(Y3, [(OX + 0.6, False), (OX + 4.8, False)], 'S', (OX + E4_W, OX + E4_W + W), ('상담실', '하상욱 이사'))   # 2026-12-08 사용자: 라운지 쪽과 사무공간 쪽 둘 다 상담실                    # 임원4·3
# 강의실 서쪽 벽 TV 2대(2026-12-08 사용자: 로고 사인과 AWARD 액자 자리에 TV 2대). 65인치(145 × 83cm) 벽걸이, 화면 가운데 1.5m
for _ty in (5.75, 8.75):
    rect(EAST + 0.12, _ty - 0.725, 0.05, 1.45, 'fill="#2b2622"')
    text(EAST + 0.45, _ty, 'TV 65″', 0.17)
    BOX3.append(dict(x=EAST + 0.12, y=_ty - 0.725, w=0.05, d=1.45, h=0.83, z=1.085, c='#1f1c1a'))
rect(XE - 0.05, BAY_N, 0.1, ND - BAY_N, GLASS)                               # 임원2 동쪽: 베이로 열린 구간은 유리
rect(XE - 0.05, Y3, 0.1, BAY_S - Y3, GLASS)                                  # 임원3 동쪽
a('<polyline points="' + ' '.join(f'{x:.2f},{y:.2f}' for x, y in ARC) + '" fill="none" stroke="#bfe3f2" stroke-width="0.14"/>')   # 곡면 유리
rect(XE - 0.3, WC_Y - 0.3, 0.6, 0.6, 'fill="#c8553d"')                       # E열 기둥 600 × 600(도면의 붉은 기둥)
rect(OX + 0.02, 0.35, 0.06, 2.2, PART)                                       # 임원1 서쪽 벽의 파란 선(도면 글씨는 '…테이블'로 읽힌다. 확인 필요)
text(OX + E1_W / 2, 1.35, '정숙영 이사', 0.3, weight='700')
text(OX + E1_W / 2, 1.65, '4.1 × 2.9m', 0.17, '#6b6259')
text((OX + E1_W + W + XE) / 2, 1.35, '정형신 이사', 0.3, weight='700')
text((OX + E1_W + W + XE) / 2, 1.65, '3.8 × 2.9m', 0.17, '#6b6259')
text(OX + E4_W / 2, Y3 + 1.6, '상담실', 0.3, weight='700')
text(OX + E4_W / 2, Y3 + 1.9, '2.49 × 3.1m', 0.17, '#6b6259')
text((OX + E4_W + W + XE) / 2, Y3 + 1.6, '하상욱 이사', 0.3, weight='700')
text((OX + E4_W + W + XE) / 2, Y3 + 1.9, '≒5.1 × 3.1m', 0.17, '#6b6259')
text((OX + XE) / 2, 6.6, '강의실', 0.36, weight='700')
text((OX + XE) / 2, 6.95, '니즈퍼샌드 토마톡 사무실 · 가구 미정', 0.18, '#6b6259')
text(XB - 0.1, (BAY_N + BAY_S) / 2, '곡면 유리', 0.17, '#3f6a80')
text(XE, WC_Y + 0.06, '기둥', 0.16, '#fff')
dim(OX, -0.3, OX + E1_W, -0.3, '4100')
dim(OX + E1_W + W, -0.3, XE, -0.3, '3800')
dim(OX, Y4 + 0.5, OX + E4_W, Y4 + 0.5, '2490')
dim(OX + E4_W + W, Y4 + 0.5, XE, Y4 + 0.5, '≒5100')
dim(EAST, Y4 + 0.85, XE, Y4 + 0.85, '8100')

# CCTV(2026-12-08 사용자 요청, 가안): 천장 돔 카메라 7대(사용자: 7대) + 출입구 안내판 2곳. 관리실·화장실·상담실·이사실 안은 비추지 않는다
# (x, y, 바라보는 방향(도, 0=동, 90=남), 이름, 설명)
CCTV = [
    (6.2, 4.45, -60, 'CCTV 1', '전실: 승강기·계단과 라운지·사무실 철문'),
    (4.45, 6.65, 125, 'CCTV 2', '홀(대기): 소파·TV·커피장·진열대, 상담실 문'),
    (10.5, 10.45, 180, 'CCTV 3', '관리실 앞 통로: 관리 2·3·4 문(방 안은 안 보이게)'),
    (11.15, 3.3, 30, 'CCTV 4', '사무공간 철문 안쪽: 출입과 강의실'),
    (1.0, 0.5, 60, 'CCTV 5', '린넨창고(선택): 선반·재고'),
    (4.0, 0.45, 90, 'CCTV 6', '라운지 복도: 라운지 철문 안쪽과 관리 1 문'),
    (18.4, 10.5, 215, 'CCTV 7', '강의실 남동쪽: 강의실 반대편과 상담실·하상욱 이사실 문'),
]
import math as _m
for _x, _y, _deg, _n, _d in CCTV:
    _r = _m.radians(_deg); _L = 2.2; _sp = _m.radians(35)
    _p = [(_x, _y)] + [(_x + _L * _m.cos(_r + k * _sp), _y + _L * _m.sin(_r + k * _sp)) for k in (-1, 1)]
    a('<polygon points="' + ' '.join(f'{px:.2f},{py:.2f}' for px, py in _p) + '" fill="#d64545" fill-opacity="0.12" stroke="#d64545" stroke-width="0.02"/>')
    a(f'<circle cx="{_x:.2f}" cy="{_y:.2f}" r="0.12" fill="#d64545"/>')
    text(_x, _y - 0.2, _n, 0.16, fill='#b03030')
    BOX3.append(dict(x=_x - 0.12, y=_y - 0.12, w=0.24, d=0.24, h=0.05, z=WALL_H - 0.05, c='#d64545'))          # 천장 받침
    BOX3.append(dict(x=_x - 0.08 + 0.04 * _m.cos(_r), y=_y - 0.08 + 0.04 * _m.sin(_r), w=0.16, d=0.16, h=0.1, z=WALL_H - 0.15, c='#e03030'))   # 2026-12-08 사용자: CCTV는 빨간색으로 표시   # 돔(렌즈 쪽으로 조금 기울임)
# CCTV 안내판: 전실 쪽 두 철문 옆(눈높이). 촬영 목적·범위·관리 책임자를 적는다
sign3(CORE_X + 0.3, 3.416, 'S', 0.3, 0.2, 1.55, 'plate', [('CCTV 촬영 중', 0.3), ('목적: 시설 안전 · 범위: 라운지 공용 공간', 0.11), ('관리 책임자: 토마톡 서울지사', 0.11)], note='CCTV 안내판 30 × 20cm')
sign3(EAST - 0.136, 3.05, 'W', 0.3, 0.2, 1.55, 'plate', [('CCTV 촬영 중', 0.3), ('목적: 시설 안전 · 범위: 사무 공용 공간', 0.11), ('관리 책임자: 토마톡 서울지사', 0.11)], note='CCTV 안내판 30 × 20cm')

svg = '\n'.join(out)
html = f'''<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>서울사무소 배치 도면 (1차)</title>
<style>
body{{margin:0;background:#f3efe8;color:#2b2622;font-family:system-ui,sans-serif}}
main{{max-width:1100px;margin:0 auto;padding:20px}}
h1{{font-size:22px;margin:0 0 4px}} p{{margin:4px 0;font-size:14px;line-height:1.6;color:#5a4f45}}
svg{{width:100%;height:auto;background:#fff;border:1px solid #d8d0c4;border-radius:6px;margin:12px 0}}
.legend span{{display:inline-flex;align-items:center;gap:6px;margin-right:16px;font-size:13px}}
.legend i{{width:22px;height:8px;display:inline-block}}
li{{font-size:14px;line-height:1.7;color:#5a4f45}}
.menu{{display:inline-flex;gap:4px;background:#e6e0d6;border-radius:8px;padding:3px;margin:0 0 10px;font-size:13px}}.menu a,.menu b{{padding:6px 14px;border-radius:6px;text-decoration:none;color:#2b2622;font-weight:500}}.menu b,.menu a.cur{{background:#fff;font-weight:700;box-shadow:0 0 0 1px #cfc6b8}}
.pick{{display:flex;align-items:center;gap:10px;font-size:14px;font-weight:600;color:#2b2622;margin:10px 0 0}}.pick .menu{{margin:0}}
main.open .st-closed,main:not(.open) .st-open{{display:none}}
.pick{{flex-wrap:wrap}}.pick .menu+span{{margin-left:14px}}
</style></head><body><main>
<nav class="menu" aria-label="지사 선택"><a href="/" data-file="tomatok-3d.html">대전지사</a><b aria-current="page">서울지사</b></nav>
<script>location.protocol==="file:"&&document.querySelectorAll("a[data-file]").forEach(a=>a.href=a.dataset.file)</script>
<h1>서울사무소 배치 도면 (1차)</h1>
<p><a id="to3d" href="seoul-3d.html">3D로 보기</a> · <a href="download/sign-list.xlsx" download="토마톡_사인_제작목록.xlsx">사인 제작 목록 받기 (엑셀)</a></p>
<p>2026-12-03 받은 손 스케치의 치수로 그렸습니다. 초록 숫자는 스케치에 적힌 치수(mm)입니다.</p>
<p class="legend"><span><i style="background:#3a3632"></i>기존 벽</span><span><i style="background:#c8553d"></i>스케치의 붉은 벽</span><span><i style="background:#dff1f7;outline:1px solid #7fb2c4"></i>관리실 유리벽(가운데 그라데이션 화이트 시트지) + 안쪽 쉬폰 커튼(물결선)</span><span><i style="background:#c9a77c"></i>목재 슬라이딩 문(점선: 문짝이 밀려 가는 자리)</span><span><i style="background:#9ccf6a"></i>창</span></p>
<div class="pick">관리실 문 상태 <nav class="menu" id="stsel" aria-label="문 상태 선택"><a href="?st=closed" data-st="closed">닫힘</a><a href="?st=open" data-st="open">열림</a></nav></div>
<svg viewBox="-1.2 -0.9 23.2 16.3" role="img" aria-label="서울사무소 배치 도면">
{svg}
</svg>
<p><b>확정 사항 (2026-12-07)</b></p>
<ul>
<li>관리실 유리벽 안쪽: 쉬폰 커튼(흰색, 천장 레일에서 바닥까지). 블라인드는 쓰지 않습니다. 시트지는 유리 가운데(바닥에서 0.3~2.1m)에 위아래로 번지는 그라데이션 화이트로 붙입니다. 커튼이 바닥까지 내려와서 아래쪽은 비웁니다</li>
<li>상담실 문도 같은 목재 슬라이딩으로 통일(2026-12-07). 홀 쪽이 아트월이라 레일은 방 안쪽 벽면에 달고, 문짝은 아트월 뒤로 밀립니다</li>
<li>관리실 문: 목재 슬라이딩(월넛 우드, 문짝 폭 1.0m). 방 바깥 벽면에 달아 유리벽 앞으로 밀고, 열면 문 자리 0.9m가 전부 열립니다. 대전지사와 같습니다</li>
<li>유리 레터링: 관리실마다 홀 쪽 유리에 TOMATOK VIP - PRIVATE CARE ROOM 한 줄. 그라데이션 시트지 겉에 무광 블랙 컷팅 시트, 글자 높이 약 3cm, 그라데이션 시트지(0.3~2.1m) 한가운데인 바닥에서 1.2m(2026-12-08)</li>
<li>관리실 옷걸이: 벽과 일체형 우드 패널(폭 0.6 × 높이 2.0m)에 옷을 걸고, 바로 아래 허리 높이(0.8m)에 얕은 가방 선반(깊이 0.22m)을 단다. 바닥은 비어 있어 서서 갈아입을 자리가 그대로입니다(2026-12-09). 세트는 탈의 칸 안 벽에 둡니다(칸 커튼은 평소 열어 둔다). 베드 1대 방은 1세트, 2대 방은 2세트</li>
<li>탈의 칸: 대전처럼 손님마다 모서리 탈의 칸 1개(반지름 약 0.95m, 둥근 레일 커튼, 점선 물결선)와 옷걸이 1개를 따로 씁니다. 관리 1은 남쪽 벽 앞에 2칸(사이 0.5m), 관리 2는 북동·북서 모서리, 관리 3은 남서쪽, 관리 4는 남동쪽 모서리(세면대를 감싸지 않게). 수건장은 관리 2~4에 1개씩(관리 3·4는 폭 0.6m, 위 칸 화장품), 관리 1은 북쪽 벽 진열장과 린넨창고를 씁니다. 세면대는 방마다 1개입니다. 관리 3·4는 두 방 사이 벽 남쪽 끝에 생긴 수도에 맞춰 그 모서리에 둡니다(관리 3 남동, 관리 4 남서)</li>
<li>사무공간(니즈퍼샌드 토마톡 사무실): 2026-12-07 건축 도면 사진대로 관리실 동쪽에 북쪽에 정숙영 이사·정형신 이사, 남쪽에 상담실·하상욱 이사 방, 가운데 강의실, 동쪽 곡면 유리를 세웠습니다(방 이름 2026-12-07 지정). 방 앞벽은 유리 칸막이, 가구는 도면에 없어 비워 뒀습니다</li>
<li>현장 확인 필요: 유리벽 프레임 위에 슬라이딩 레일을 달 수 있는지, 쉬폰 커튼 레일을 천장에 달 자리</li>
</ul>
<p><b>스케치에 없어서 사진 비율로 잡은 곳</b></p>
<ul>
<li>계단·승강기·전실·화장실의 세로 위치와 내부 모양. 화장실 입구는 2026-12-07 현장 사진대로 승강기 정면 벽에 내고(가운데 가림판, 양옆으로 남·여), 치수는 사진 비율로 잡았습니다</li>
<li>관리 2의 깊이 2.6m (스케치의 3300은 지워져 있습니다)</li>
<li>남서쪽 기계실 1.1 × 1.5m(쇠문은 항상 닫혀 있음), 창과 문의 위치</li>
<li>가구 배치는 전부 1차 제안입니다</li>
<li>유리벽은 관리실과 상담실이 홀·복도와 맞닿는 면에 넣었습니다. 방과 방 사이는 막힌 벽으로 뒀습니다. 상담실 홀 쪽 벽은 홀에서 볼 때 왼쪽부터 문(기존 유리문), VIP LOUNGE 아트월, 화장품 진열대 순서입니다. 진열대는 벽 두께 안에 넣어 홀 쪽으로 3cm만 나옵니다(2026-12-07)</li>
</ul>
<script>
// 관리실 문 상태(닫힘 / 열림): 주소의 ?st= 값으로 기억하고 3D 화면에도 넘긴다
const q=new URLSearchParams(location.search), S={{st:q.get('st')==='open'?'open':'closed'}};
const apply=()=>{{ document.querySelector('main').classList.toggle('open',S.st==='open');
  document.querySelectorAll('#stsel a').forEach(a=>{{ const on=a.dataset.st===S.st; a.classList.toggle('cur',on); on?a.setAttribute('aria-current','true'):a.removeAttribute('aria-current'); }});
  const qs='?st='+S.st; document.getElementById('to3d').href='seoul-3d.html'+qs; history.replaceState(null,'',qs); }};
document.querySelectorAll('#stsel a').forEach(a=>a.onclick=e=>{{ e.preventDefault(); S.st=a.dataset.st; apply(); }});
apply();
</script>
</main></body></html>'''
dst = Path(__file__).resolve().parent.parent / 'seoul-plan.html'
dst.write_text(html, encoding='utf-8')
print(dst)

# ── 3D ────────────────────────────────────────────────────────
import json

boxes = list(BOX3)
# 바깥벽: 바닥 다각형의 변마다 두께 0.24
for (x1, y1), (x2, y2) in zip(floor, floor[1:] + floor[:1]):
    if x1 != x2 and y1 != y2:
        boxes.append(dict(quad=1, x1=x1, y1=y1, x2=x2, y2=y2, x=x1, y=y1, w=0.01, d=0.01, h=WALL_H, z=0, c='#bfe3f2'))   # 곡면 유리(짧은 판 16장)
    elif x1 == x2:
        WALLS3.append([x1 - 0.12, min(y1, y2) - 0.12, 0.24, abs(y2 - y1) + 0.24, '#3a3632'])
    else:
        WALLS3.append([min(x1, x2) - 0.12, y1 - 0.12, abs(x2 - x1) + 0.24, 0.24, '#3a3632'])
# 벽에서 문 자리를 빼고, 문 위에는 인방을 남긴다
for x, y, w, h, c in WALLS3:
    horizontal = w >= h
    cuts = []
    for gx, gy, gw, gh in GAPS3:
        if gx < x + w and gx + gw > x and gy < y + h and gy + gh > y:
            cuts.append((max(gx, x), min(gx + gw, x + w)) if horizontal else (max(gy, y), min(gy + gh, y + h)))
    pos, end = (x, x + w) if horizontal else (y, y + h)
    for c1, c2 in sorted(cuts) + [(end, end)]:
        if c1 - pos > 0.01:
            boxes.append(dict(x=pos, y=y, w=c1 - pos, d=h, h=WALL_H, z=0, c=c) if horizontal else dict(x=x, y=pos, w=w, d=c1 - pos, h=WALL_H, z=0, c=c))
        if c2 > c1 and c != 'glass':   # 유리벽은 문 위에 유리(인방)가 없다
            boxes.append(dict(x=c1, y=y, w=c2 - c1, d=h, h=0.3, z=2.1, c=c) if horizontal else dict(x=x, y=c1, w=w, d=c2 - c1, h=0.3, z=2.1, c=c))
        pos = c2
# ── 사인·POP·액자 자리(2026-12-08 가안, 사용자: 서울도 POP·간판 달 곳이 있으면 붙여 보기) ──
# 유리벽(시트지)에는 붙이지 않고 막힌 벽에만 단다. 천장에 매다는 길 안내는 넣지 않았다(대전 복도 걸이 사인을 사용자가 뺐다)
# 라운지: 복도 동쪽 막힌 벽(화장실 벽, 4.6 ~ 7.3m) 눈높이 액자 2점. 들어오는 길에 프로그램·가격을 먼저 본다
sign3(CORE_X - W - 0.016, 5.35, 'W', 0.5, 0.7, 1.45, 'frame', [('PROGRAM & PRICE', 0.075), ('프로그램 · 가격 안내', 0.06)], note='복도 액자 50 × 70cm')
sign3(CORE_X - W - 0.016, 6.45, 'W', 0.5, 0.7, 1.45, 'frame', [('THIS MONTH', 0.085), ('이달의 프로그램', 0.06)], note='복도 액자 50 × 70cm')
# 커피장 POP: 기둥 동쪽 마감판 가운데(높이 1.55m, 2026-12-09)
sign3(CF_FX + 0.025, COL_Y + COL[1] / 2, 'E', 0.46, 0.13, 1.55, 'plate', [('COFFEE & TEA', 0.42)], note='커피장 기둥 마감판 POP 46 × 13cm')
# 기계실 쇠문 표시(홀 쪽, 눈높이)
sign3(0.55, Y3 - W / 2 - 0.045, 'N', 0.36, 0.14, 1.5, 'plate', [('STAFF ONLY', 0.36), ('기계실 · 관계자 외 출입금지', 0.2)], note='기계실 문 표시 36 × 14cm')
# 사무공간: 강의실 서쪽 막힌 벽(전실 철문 남쪽, 4.6 ~ 9.85m). 사무실에 들어서면 왼쪽으로 바로 보인다
sign3(EAST + 0.135, 7.55, 'E', 0.6, 0.8, 1.45, 'frame', [('OUR STORY', 0.085), ('연혁 · 비전', 0.06)], note='강의실 벽 액자 60 × 80cm')
data = json.dumps(dict(floor=floor, zones=FLOOR3, boxes=boxes, labels=LABEL3, logos=LOGO3, texts=TEXT3, plates=PLATE3, signs=SIGN3, blades=BLADE3), ensure_ascii=False)
html3 = '''<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>서울사무소 3D 배치 (1차)</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+KR:wght@400;500;700&display=swap" rel="stylesheet">
<style>
/* 대전지사 3D(tomatok-3d.html)와 같은 화면 틀: 글꼴, 패널, 이름표, 버튼 */
:root{--bg:#E9ECEF;--panel:#FFFFFF;--ink:#1B2430;--muted:#5D6875;--line:#CBD2D9;--navy:#1E4D8C;--chip:#F2F4F6;color-scheme:light;box-sizing:border-box}
*,*::before,*::after{box-sizing:inherit}
html,body{height:100%;margin:0}
body{background:var(--bg);color:var(--ink);font-family:"IBM Plex Sans KR","Apple SD Gothic Neo","Malgun Gothic",sans-serif;overflow:hidden}
canvas{display:block;position:fixed;inset:0;touch-action:none}
#labels{position:fixed;inset:0;pointer-events:none;overflow:hidden;z-index:3}
.lbl{position:absolute;transform:translate(-50%,-50%);font-size:12px;font-weight:500;line-height:1.3;padding:3px 7px;border-radius:4px;background:var(--panel);color:var(--ink);border:1px solid var(--line);white-space:nowrap}
aside{position:fixed;top:16px;left:16px;width:300px;background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:18px;z-index:4}
h1{font-size:17px;margin:0 0 4px;font-weight:700;letter-spacing:-0.01em}
.ver{font-size:12px;color:var(--muted);margin:0 0 14px}
.optseg{display:flex;gap:4px;background:var(--chip);border-radius:8px;padding:3px;margin-bottom:14px}
.optseg a{flex:1;text-align:center;text-decoration:none;color:var(--ink);font-size:13px;padding:7px 2px;border-radius:6px}
.optseg a.cur{background:var(--panel);color:var(--navy);font-weight:700;box-shadow:0 0 0 1px var(--line)}
.optlab{font-size:12px;color:var(--muted);margin:12px 0 4px}
.toggle{display:flex;align-items:center;gap:8px;font-size:13px;margin:0 0 6px}
.hint{font-size:12px;color:var(--muted);line-height:1.6;margin:10px 0 0;border-top:1px solid var(--line);padding-top:10px}
.back{position:fixed;top:16px;right:16px;z-index:5;background:var(--panel);color:var(--ink);border:1px solid var(--ink);border-radius:8px;padding:10px 14px;font-size:14px;font-weight:700;text-decoration:none}
@media (max-width:640px){aside{top:auto;bottom:8px;left:8px;right:8px;width:auto}.back{top:8px;right:8px}}
</style></head><body>
<a class="back" id="back" href="seoul-plan.html">도면으로 돌아가기</a>
<div id="labels"></div>
<aside>
  <nav class="optseg" aria-label="지사 선택"><a href="tomatok-3d.html">대전지사</a><a class="cur" aria-current="page">서울지사</a></nav>
  <h1>토마톡 서울지사 공간 모델</h1>
  <p class="ver">2026.12.03 손 스케치 기준 · 1차 배치</p>
  <label class="toggle"><input id="lab" type="checkbox"> 공간 이름 표시</label>
  <label class="toggle"><input id="low" type="checkbox"> 벽 낮게 보기(1.2m에서 자름)</label>
  <p class="optlab">관리실 문 상태</p>
  <nav class="optseg" id="stsel" aria-label="문 상태 선택" style="margin-bottom:0"><a href="?st=closed" data-st="closed">닫힘</a><a href="?st=open" data-st="open">열림</a></nav>
  <p class="hint">확정(2026-12-07): 관리실 유리벽 안쪽은 쉬폰 커튼(흰색, 바닥까지), 문은 목재 슬라이딩(월넛 우드, 폭 1.0m)입니다. 문은 유리벽 앞으로 비켜서 0.9m가 다 열립니다. 방 안이 벽에 가려 안 보이면 '벽 낮게 보기'를 켜세요.<br>드래그로 회전, 휠·두 손가락으로 확대할 수 있습니다.</p>
</aside>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>
<script>
const D=__DATA__;
const WC={'#3a3632':'#e3dccf','#c8553d':'#e3dccf',   // 벽(2026-12-08): 기존 벽·붉은 벽 모두 대전 칸막이 벽과 같은 웜 그레이지
         '#3d5a99':'#a9b9de','#fff':'#ffffff','#f4efe6':'#ffffff','#e9e1d6':'#c9d8bd'};
const scene=new THREE.Scene(); scene.background=new THREE.Color(0xe9ebee);
const camera=new THREE.PerspectiveCamera(40,innerWidth/innerHeight,0.1,200);
const renderer=new THREE.WebGLRenderer({antialias:true}); renderer.setPixelRatio(Math.min(devicePixelRatio,2)); renderer.setSize(innerWidth,innerHeight); document.body.appendChild(renderer.domElement);
const controls=new THREE.OrbitControls(camera,renderer.domElement);
const P=(x,y,z)=>new THREE.Vector3(x,z||0,y);   // 도면 (x, y) → 3D (x, 높이, z)
controls.target.copy(P(10,7,0)); camera.position.copy(P(10,27,21)); controls.update();
// 대전지사와 같은 조명과 윤곽선
scene.add(new THREE.HemisphereLight(0xffffff,0x8a939c,0.9)); const sun=new THREE.DirectionalLight(0xffffff,0.6);   // 대전과 같은 세기(2026-12-08)
sun.position.set(-20,40,25); scene.add(sun);
const lineMat=new THREE.LineBasicMaterial({color:0x2b3640,transparent:true,opacity:0.55});
const sh=new THREE.Shape(); D.floor.forEach((p,i)=>i?sh.lineTo(p[0],p[1]):sh.moveTo(p[0],p[1]));
const tileTex=()=>{ // 바닥 타일(2026-12-08 사용자 사진): 600각 회색 포셀린, 밝은 회색 줄눈. 무광, 장마다 아주 조금 얼룩
  const cv=document.createElement('canvas'); cv.width=cv.height=256; const c=cv.getContext('2d');
  c.fillStyle='#868989'; c.fillRect(0,0,256,256);
  let sd=11; const rnd=()=>{ sd=(sd*16807)%2147483647; return sd/2147483647; };
  for(let k=0;k<1800;k++){ const v=124+Math.floor(rnd()*22); c.fillStyle=`rgba(${v},${v+2},${v+2},0.35)`; c.fillRect(rnd()*256,rnd()*256,2,2); }
  c.fillStyle='#b9bcbc'; c.fillRect(0,0,256,3); c.fillRect(0,0,3,256);
  const t=new THREE.CanvasTexture(cv); t.wrapS=t.wrapT=THREE.RepeatWrapping; t.repeat.set(1/0.6,1/0.6); t.anisotropy=8; return t; };
const fl=new THREE.Mesh(new THREE.ShapeGeometry(sh),new THREE.MeshLambertMaterial({map:tileTex(),side:THREE.DoubleSide})); fl.rotation.x=Math.PI/2; scene.add(fl);   // 바닥(2026-12-08): 전 구역 600각 회색 타일(대전과 같게). 방 바닥 색 칠은 3D에서 뺐다(도면에만 남긴다)
const dotTex=len=>{ const cv=document.createElement('canvas'); cv.width=8; cv.height=512; const c=cv.getContext('2d'); c.fillStyle='rgba(200,230,242,0.2)'; c.fillRect(0,0,8,512);   // 시트지는 가운데 띠: 바닥에서 0.3~2.1m, 1.0~1.4m가 가장 짙다(len: 유리 높이)
  const g=c.createLinearGradient(0,512*(1-0.3/len),0,512*(1-2.1/len)); g.addColorStop(0,'rgba(255,255,255,0)'); g.addColorStop(0.2,'rgba(255,255,255,0.4)'); g.addColorStop(0.38,'rgba(255,255,255,0.95)'); g.addColorStop(0.62,'rgba(255,255,255,0.95)'); g.addColorStop(0.8,'rgba(255,255,255,0.4)'); g.addColorStop(1,'rgba(255,255,255,0)');
  c.fillStyle=g; c.fillRect(0,0,8,512); return new THREE.CanvasTexture(cv); };
const curtain=(b,h)=>{ // 주름 커튼: 벽을 따라 물결치는 천 + 위 레일
  const alongX=b.w>=b.d, len=alongX?b.w:b.d, n=Math.max(16,Math.round(len/0.02)), g=new THREE.PlaneGeometry(len,h-0.12,n,1), pos=g.attributes.position;
  const col=[]; for(let i=0;i<pos.count;i++){ const u=pos.getX(i)+len/2, ph=u/(b.wl||0.28)*2*Math.PI; pos.setZ(i,(b.amp||0.06)*Math.sin(ph)); const k=0.74+0.26*(0.5+0.5*Math.cos(ph)); col.push(k,k,k); }   // 주름 골은 어둡게(2026-12-08): 위에서 오는 빛만으로는 옆 주름에 명암이 안 생긴다
  g.setAttribute('color',new THREE.Float32BufferAttribute(col,3));
  g.computeVertexNormals();
  const m=new THREE.Mesh(g,new THREE.MeshLambertMaterial({vertexColors:true,color:b.cc?new THREE.Color(b.cc):0xE9DFC9,emissive:b.em?new THREE.Color(b.em):0x2e2a24,side:THREE.DoubleSide,transparent:b.o!=null,opacity:b.o==null?1:b.o,depthWrite:b.o==null})); if(!alongX) m.rotation.y=Math.PI/2;
  m.position.copy(P(b.x+b.w/2,b.y+b.d/2,(b.z||0)+(h-0.12)/2)); scene.add(m);
  return m; };
const arcCurtain=(b,h)=>{ // 둥근 탈의 커튼: 원호 레일 + 물결치는 천
  const H=h-0.12, n=64, pos=[], idx=[], span=(b.a2-b.a1)*b.f, L=b.r*Math.abs(span);
  for(let i=0;i<=n;i++){ const t=b.a1+span*i/n, rr=b.r+0.05*Math.sin(L*i/n/b.wl*2*Math.PI), x=b.x+rr*Math.cos(t), y=b.y+rr*Math.sin(t), p0=P(x,y,0), p1=P(x,y,H); pos.push(p0.x,p0.y,p0.z,p1.x,p1.y,p1.z); if(i<n){ const k=i*2; idx.push(k,k+1,k+2,k+1,k+3,k+2); } }
  const g=new THREE.BufferGeometry(); g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3)); g.setIndex(idx); g.computeVertexNormals();
  const m=new THREE.Mesh(g,new THREE.MeshLambertMaterial({color:0xE9DFC9,emissive:0x2e2a24,side:THREE.DoubleSide})); scene.add(m);
  const rp=[]; for(let i=0;i<=40;i++){ const t=b.a1+(b.a2-b.a1)*i/40; rp.push(P(b.x+b.r*Math.cos(t),b.y+b.r*Math.sin(t),H+0.02)); }
  scene.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(rp),40,0.015,6,false),new THREE.MeshLambertMaterial({color:0x8a8178})));
  return m; };
const quad=(b,h)=>{ const p=[P(b.x1,b.y1,0),P(b.x2,b.y2,0),P(b.x2,b.y2,h),P(b.x1,b.y1,h)], g=new THREE.BufferGeometry(); g.setAttribute('position',new THREE.Float32BufferAttribute(p.flatMap(v=>[v.x,v.y,v.z]),3)); g.setIndex([0,1,2,0,2,3]); g.computeVertexNormals();
  const m=new THREE.Mesh(g,new THREE.MeshBasicMaterial({color:new THREE.Color(b.c),transparent:true,opacity:0.35,side:THREE.DoubleSide,depthWrite:false})); scene.add(m);
  scene.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints([p[1],p[2],p[3]]),new THREE.LineBasicMaterial({color:0x6f8a96}))); return m; };
const plant=b=>{ const cx=b.x+b.w/2, cy=b.y+b.d/2, G=[0x4F7A4A,0x5F8F55,0x6F9A62,0x86AD75]; let seed=7+Math.round(cx*977+cy*131); const rnd=()=>{ seed=(seed*16807)%2147483647; return seed/2147483647; };
  const pot=new THREE.Mesh(new THREE.CylinderGeometry(b.w*0.5,b.w*0.36,0.4,20),new THREE.MeshLambertMaterial({color:0xe6dfd2})); pot.position.copy(P(cx,cy,0.2)); scene.add(pot);
  const tr=new THREE.Mesh(new THREE.CylinderGeometry(0.02,0.03,b.h*0.45,8),new THREE.MeshLambertMaterial({color:0x6b4e2e})); tr.position.copy(P(cx,cy,0.4+b.h*0.22)); scene.add(tr);
  for(let k=0;k<20;k++){ const a=rnd()*6.28, r=rnd()*b.w*0.75, m=new THREE.Mesh(new THREE.IcosahedronGeometry(0.08+rnd()*0.08,0),new THREE.MeshLambertMaterial({color:G[k%4],flatShading:true})); m.position.copy(P(cx+Math.cos(a)*r,cy+Math.sin(a)*r,0.7+rnd()*(b.h-0.75))); scene.add(m); }
  return pot; };
// 발마사지기(2026-12-08 사용자 사진): 흰 둥근 몸체(44 × 42cm, 두께 10cm) + 회색 다리 4개 + 발 모양 짙은 회색 패드 2개(테두리 회색)
const footMassager=(parent,cx,cy,z0,zone)=>{
  const W=0.44, D=0.42, R=0.1, LEG=0.06, TH=0.1, s=new THREE.Shape();
  s.moveTo(-W/2+R,-D/2); s.lineTo(W/2-R,-D/2); s.quadraticCurveTo(W/2,-D/2,W/2,-D/2+R); s.lineTo(W/2,D/2-R); s.quadraticCurveTo(W/2,D/2,W/2-R,D/2);
  s.lineTo(-W/2+R,D/2); s.quadraticCurveTo(-W/2,D/2,-W/2,D/2-R); s.lineTo(-W/2,-D/2+R); s.quadraticCurveTo(-W/2,-D/2,-W/2+R,-D/2);
  const g=new THREE.ExtrudeGeometry(s,{depth:TH,bevelEnabled:true,bevelThickness:0.02,bevelSize:0.02,bevelSegments:3,curveSegments:10}); g.rotateX(-Math.PI/2);
  const body=new THREE.Mesh(g,new THREE.MeshLambertMaterial({color:0xEDEDEA})); body.position.copy(P(cx,cy,z0+LEG)); if(zone) body.userData.zone=zone; parent.add(body);
  const gm=new THREE.MeshLambertMaterial({color:0x6E7378}), pm=new THREE.MeshLambertMaterial({color:0x3A3D47}), rm=new THREE.MeshLambertMaterial({color:0x8E9297});
  for(const dx of [-0.15,0.15]) for(const dy of [-0.13,0.13]){ const l=new THREE.Mesh(new THREE.BoxGeometry(0.05,LEG,0.05),gm); l.position.copy(P(cx+dx,cy+dy,z0+LEG/2)); parent.add(l); }
  for(const dx of [-0.1,0.1]){
    const rim=new THREE.Mesh(new THREE.CylinderGeometry(1,1,0.012,28),rm); rim.scale.set(0.085,1,0.17); rim.position.copy(P(cx+dx,cy,z0+LEG+TH+0.024)); parent.add(rim);
    const pad=new THREE.Mesh(new THREE.SphereGeometry(1,24,16,0,Math.PI*2,0,Math.PI/2),pm); pad.scale.set(0.07,0.07,0.15); pad.position.copy(P(cx+dx,cy,z0+LEG+TH+0.026)); parent.add(pad); }
  return body; };
const box=(b,h)=>{ if(b.ball){ const m=new THREE.Mesh(new THREE.SphereGeometry(b.r,20,14),new THREE.MeshLambertMaterial({color:new THREE.Color(b.c)})); m.position.copy(P(b.x,b.y,b.z)); scene.add(m); return m; }
  if(b.foot) return footMassager(scene,b.x,b.y,0); if(b.plant) return plant(b); if(b.blob){ const s=new THREE.Shape(); b.blob.forEach((q,i)=>i?s.lineTo(q[0],q[1]):s.moveTo(q[0],q[1])); const g=new THREE.ExtrudeGeometry(s,{depth:h,bevelEnabled:false,curveSegments:4}), m=new THREE.Mesh(g,new THREE.MeshLambertMaterial({color:new THREE.Color(b.c)})); m.rotation.x=Math.PI/2; m.position.y=(b.z||0)+h; scene.add(m); const e=new THREE.LineSegments(new THREE.EdgesGeometry(g,30),lineMat); e.rotation.x=Math.PI/2; e.position.copy(m.position); scene.add(e); return m; }   // 비정형(조약돌) 판: 도면 점을 위로 세운다
  if(b.cyl){ const g=new THREE.CylinderGeometry(b.w/2,b.w/2,h,32), m=new THREE.Mesh(g,new THREE.MeshLambertMaterial({color:new THREE.Color(b.c)})); m.position.copy(P(b.x+b.w/2,b.y+b.d/2,(b.z||0)+h/2)); scene.add(m); const e=new THREE.LineSegments(new THREE.EdgesGeometry(g,30),lineMat); e.position.copy(m.position); scene.add(e); return m; }   // 원통(둥근 테이블)
  if(b.quad) return quad(b,h); if(b.arc) return arcCurtain(b,h); if(b.curtain) return curtain(b,h); if(b.c==='glass'){ const g=new THREE.Mesh(new THREE.BoxGeometry(b.w,h,b.d),new THREE.MeshBasicMaterial({map:dotTex((b.z||0)+h),transparent:true,depthWrite:false})); g.position.copy(P(b.x+b.w/2,b.y+b.d/2,(b.z||0)+h/2)); scene.add(g); return g; }
  const m=new THREE.Mesh(new THREE.BoxGeometry(b.w,h,b.d),new THREE.MeshLambertMaterial({color:new THREE.Color(WC[b.c]||b.c),transparent:b.o!=null,opacity:b.o==null?1:b.o})); m.position.copy(P(b.x+b.w/2,b.y+b.d/2,(b.z||0)+h/2)); scene.add(m);
  if(b.o==null&&h>0.03){ const e=new THREE.LineSegments(new THREE.EdgesGeometry(m.geometry),lineMat); e.position.copy(m.position); scene.add(e); m.userData.edge=e; }   // 윤곽선
  return m; };
// 방 바닥 색(D.zones)은 3D에 칠하지 않는다(2026-12-08): 바닥은 모두 같은 타일
const walls=[], doors=[]; D.boxes.forEach(b=>{ const m=box(b,b.h); if(b.door) doors.push({m,k:b.door,st:b.st}); if(b.h>=2.39||b.z>=2) walls.push({m,b}); });
// 관리실 문 상태(닫힘 / 열림): 주소의 ?st= 값으로 기억하고 도면 화면에도 넘긴다
{ const sh=new URLSearchParams(location.search).get('shot'); if(sh){ const v=sh.split(',').map(Number);   // 사인 제작 목록 사진용(2026-12-08): ?shot=카메라x,y,z,보는점x,y,z (도면 좌표)
  const hide=()=>document.querySelectorAll('aside,button,#labels,.lbl,nav,a,.hint').forEach(e=>e.style.display='none');
  const go=()=>{ hide(); camera.position.copy(P(v[0],v[1],v[2])); controls.target.copy(P(v[3],v[4],v[5])); camera.fov=v[6]||50; camera.updateProjectionMatrix(); controls.update(); };
  [300,1200,2500].forEach(t=>setTimeout(go,t)); } }
const q=new URLSearchParams(location.search), S={st:q.get('st')==='open'?'open':'closed'};
const apply=()=>{ doors.forEach(d=>{ const on=!d.st||d.st===S.st; d.m.visible=on; if(d.m.userData.edge) d.m.userData.edge.visible=on; });
  document.querySelectorAll('#stsel a').forEach(a=>{ const on=a.dataset.st===S.st; a.classList.toggle('cur',on); on?a.setAttribute('aria-current','true'):a.removeAttribute('aria-current'); });
  const qs='?st='+S.st; document.getElementById('back').href='seoul-plan.html'+qs; history.replaceState(null,'',qs); };
document.querySelectorAll('#stsel a').forEach(a=>a.onclick=e=>{ e.preventDefault(); S.st=a.dataset.st; apply(); });
apply();
// 방 이름: 흐릿한 그림 대신 화면 글자(HTML)로 올려 또렷하게 보인다
const labelsEl=document.getElementById('labels'), labels=D.labels.map(l=>{ const el=document.createElement('div'); el.className='lbl'; el.textContent=l.s; labelsEl.appendChild(el); return {el,pos:P(l.x,l.y,0.85)}; });
// 부착 로고(조명 없음): 동쪽(복도)을 보는 면에 붙인다
D.logos.forEach(l=>{ const cv=document.createElement('canvas'); cv.width=700; cv.height=680; const c=cv.getContext('2d'); c.fillStyle=l.c||'#4a3a2a'; c.textAlign='center';
  const spread=(t,y,font,w)=>{ c.font=font; const ws=[...t].map(ch=>c.measureText(ch).width), gap=(w-ws.reduce((p,q)=>p+q,0))/(t.length-1); let x=350-w/2; c.textAlign='left'; [...t].forEach((ch,k)=>{ c.fillText(ch,x,y); x+=ws[k]+gap; }); };
  if(l.lines) l.lines.forEach(q=>spread(q[0],q[1],q[2],q[3])); else { spread('TOMATOK',150,'500 70px Georgia,serif',380); spread('VIP',470,'700 400px Georgia,serif',680); spread('LOUNGE',640,'500 110px Georgia,serif',680); }
  const m=new THREE.Mesh(new THREE.PlaneGeometry(l.w,l.h),new THREE.MeshBasicMaterial({map:new THREE.CanvasTexture(cv),transparent:true})); m.rotation.y=l.ry==null?Math.PI/2:l.ry; m.position.copy(P(l.x,l.y,l.z+l.h/2)); scene.add(m); });
// 유리 레터링: 시트지 겉에 붙이는 무광 블랙 한 줄 글자
// 문 위 이름표(2026-12-08): 짙은 우드 판 42 × 13cm에 무광 골드 글자(영문 위, 한글 아래)
const FR={S:0,N:Math.PI,E:Math.PI/2,W:-Math.PI/2};
D.plates.forEach(q=>{ const W=0.42, H=0.13, cv=document.createElement('canvas'); cv.width=840; cv.height=260; const c=cv.getContext('2d');
  c.fillStyle='#3a2f25'; c.fillRect(0,0,840,260); c.fillStyle='#d6b77a'; c.textAlign='center'; c.textBaseline='middle';
  const fit=(t,px,y,wt)=>{ c.font=wt+' '+px+'px "Helvetica Neue",Arial,sans-serif'; const mw=c.measureText(t).width; if(mw>760){ c.font=wt+' '+Math.floor(px*760/mw)+'px "Helvetica Neue",Arial,sans-serif'; } c.fillText(t,420,y); };
  const dr=q.style==='door';
  if(dr){ c.clearRect(0,0,840,260); c.fillStyle='#e0c690'; c.font='400 170px Didot,"Bodoni 72",Georgia,serif'; c.fillText(q.en,420,105);   // 문짝 번호(렌더): 금색 세리프 숫자
    c.font='400 40px Didot,"Bodoni 72",Georgia,serif'; c.letterSpacing='14px'; c.fillText(q.ko,427,225); c.letterSpacing='0px'; }
  else if(q.ko){ fit(q.en,108,100,'600'); fit(q.ko,62,200,'500'); } else fit(q.en,112,135,'600');
  const g=new THREE.Group(); g.rotation.y=FR[q.face]; g.position.copy(P(q.x,q.y,q.z||2.27)); scene.add(g);
  if(q.st) doors.push({m:g,k:'slide',st:q.st});   // 문 상태(닫힘/열림)에 따라 문짝과 같이 보인다
  if(dr){ const f=new THREE.Mesh(new THREE.PlaneGeometry(0.3,0.093),new THREE.MeshBasicMaterial({map:new THREE.CanvasTexture(cv),transparent:true})); f.position.z=0.001; g.add(f); return; }
  const b=new THREE.Mesh(new THREE.BoxGeometry(W,H,0.015),new THREE.MeshLambertMaterial({color:0x3a2f25})); b.position.z=-0.008; g.add(b);
  const f=new THREE.Mesh(new THREE.PlaneGeometry(W,H),new THREE.MeshBasicMaterial({map:new THREE.CanvasTexture(cv)})); f.position.z=0.0005; g.add(f); });
apply();   // 문짝 이름표가 추가된 뒤 문 상태를 다시 맞춘다
// 돌출 룸 번호(2026-12-08): 짙은 판 34 × 26cm 양면에 ROOM / 번호. 판은 벽에 직각, out 쪽으로 튀어나온다
D.blades.forEach(q=>{ const cv=document.createElement('canvas'); cv.width=300; cv.height=340; const c=cv.getContext('2d');
  c.fillStyle='#4a3424'; c.fillRect(0,0,300,340); c.fillStyle='#f3e6cc'; c.textAlign='center'; c.textBaseline='middle';
  c.font='400 150px Didot,"Bodoni 72",Georgia,serif'; c.fillText(q.num,150,170);
  const tex=new THREE.CanvasTexture(cv), W=0.3, H=0.34, T=0.06, o={S:[0,1],N:[0,-1],E:[1,0],W:[-1,0]}[q.out];
  const g=new THREE.Group(); g.position.copy(P(q.x+o[0]*(W/2+(q.gap||0)),q.y+o[1]*(W/2+(q.gap||0)),2.37-H/2)); g.rotation.y=FR[q.out]+Math.PI/2; scene.add(g);   // 천장 틀 바로 아래, 판 면이 벽과 나란한 방향(옆)을 본다
  g.add(new THREE.Mesh(new THREE.BoxGeometry(W,H,T),new THREE.MeshLambertMaterial({color:0x4a3424})));
  [1,-1].forEach(sd=>{ const f=new THREE.Mesh(new THREE.PlaneGeometry(W*0.98,H*0.98),new THREE.MeshBasicMaterial({map:tex})); f.position.z=sd*(T/2+0.001); if(sd<0) f.rotation.y=Math.PI; g.add(f); });
  const led=new THREE.Mesh(new THREE.BoxGeometry(W*0.9,0.006,T*0.8),new THREE.MeshBasicMaterial({color:0xffe2a8})); led.position.y=-H/2-0.003; g.add(led);   // 아래 LED 간접조명
  const glow=new THREE.Mesh(new THREE.PlaneGeometry(W*1.1,0.12),new THREE.MeshBasicMaterial({color:0xffd9a0,transparent:true,opacity:0.35,depthWrite:false})); glow.position.set(0,-H/2-0.05,T/2+0.002); g.add(glow);
  const glow2=glow.clone(); glow2.position.z=-T/2-0.002; glow2.rotation.y=Math.PI; g.add(glow2); });
// 사인·POP·액자(2026-12-08 가안): frame 우드 틀 + 크림 포스터, plate 짙은 판 + 골드 글자, logo 이미지
D.signs.forEach(q=>{ const g=new THREE.Group(); g.rotation.y=FR[q.face]; g.position.copy(P(q.x,q.y,q.z)); scene.add(g);
  if(q.kind==='logo'){ const m=new THREE.Mesh(new THREE.PlaneGeometry(q.w,q.h),new THREE.MeshBasicMaterial({map:new THREE.TextureLoader().load(q.img)})); m.position.z=0.002; g.add(m); return; }
  const fr=q.kind==='frame', d=fr?0.03:0.015, b=new THREE.Mesh(new THREE.BoxGeometry(q.w,q.h,d),new THREE.MeshLambertMaterial({color:fr?0x6b4e2e:0x3a2f25})); b.position.z=d/2; g.add(b);
  const ins=fr?0.04:0, pw=q.w-ins*2, ph=q.h-ins*2, cv=document.createElement('canvas'); cv.width=600; cv.height=Math.round(600*ph/pw); const c=cv.getContext('2d');
  c.fillStyle=fr?'#f6f0e4':'#3a2f25'; c.fillRect(0,0,cv.width,cv.height); c.fillStyle=fr?'#3a2f25':'#d6b77a'; c.textAlign='center'; c.textBaseline='middle';
  const n=q.lines.length; q.lines.forEach(([t,sz],i)=>{ let px=Math.round(sz*cv.width); c.font='600 '+px+'px "Helvetica Neue",Arial,sans-serif'; const mw=c.measureText(t).width; if(mw>cv.width*0.88){ px=Math.floor(px*cv.width*0.88/mw); c.font='600 '+px+'px "Helvetica Neue",Arial,sans-serif'; }
    c.fillText(t,cv.width/2,fr?cv.height*(0.42+0.12*(i-(n-1)/2)):cv.height*(i+0.5)/n); });
  if(fr){ c.fillStyle='#d9cdb8'; c.fillRect(cv.width*0.2,cv.height*0.6,cv.width*0.6,cv.height*0.25); }   // 포스터 아래 사진 자리
  const f=new THREE.Mesh(new THREE.PlaneGeometry(pw,ph),new THREE.MeshBasicMaterial({map:new THREE.CanvasTexture(cv)})); f.position.z=d+0.001; g.add(f); });
D.texts.forEach(t=>{ const cv=document.createElement('canvas'); cv.width=1600; cv.height=72; const c=cv.getContext('2d'); c.fillStyle='#1e1b19'; c.textAlign='center'; c.textBaseline='middle';
  const FF=t.serif?'400 {px}px Didot,"Bodoni 72",Georgia,serif':'600 {px}px "Helvetica Neue",Arial,sans-serif', fnt=px=>FF.replace('{px}',px);   // serif: 렌더의 유리 레터링(세리프 대문자, 자간 넓게, 짙은 브라운)
  if(t.serif) c.fillStyle='#3a2a22';
  let px=t.serif?40:46; c.font=fnt(px); if('letterSpacing' in c) c.letterSpacing=t.serif?'18px':'3px'; const w=c.measureText(t.s).width; if(w>1520){ px*=1520/w; c.font=fnt(px); } c.fillText(t.s,800+(t.serif?9:0),38);
  const m=new THREE.Mesh(new THREE.PlaneGeometry(t.w,t.h),new THREE.MeshBasicMaterial({map:new THREE.CanvasTexture(cv),transparent:true,depthWrite:false})); m.renderOrder=3; m.rotation.y=t.ry; m.position.copy(P(t.x,t.y,t.z)); scene.add(m); });
document.getElementById('lab').onchange=e=>{ labelsEl.style.display=e.target.checked?'':'none'; }; labelsEl.style.display='none';   // 공간 이름은 처음에 끈다(2026-12-07)
// 벽 낮게: 벽만 줄이면 키 큰 가구가 벽 위로 튀어나오므로, 1.2m 높이에서 전부 같이 잘라 보여 준다
const cut=new THREE.Plane(new THREE.Vector3(0,-1,0),1.2);
const setLow=on=>{ renderer.clippingPlanes=on?[cut]:[]; };
document.getElementById('low').onchange=e=>setLow(e.target.checked); setLow(false);   // 처음에는 자르지 않는다(2026-12-04): 1.2m에서 자르면 TV와 문이 잘려 천장이 낮아 보인다
addEventListener('resize',()=>{ camera.aspect=innerWidth/innerHeight; camera.updateProjectionMatrix(); renderer.setSize(innerWidth,innerHeight); });
const v3=new THREE.Vector3();
(function loop(){ requestAnimationFrame(loop); controls.update(); renderer.render(scene,camera);
  labels.forEach(l=>{ v3.copy(l.pos).project(camera); if(v3.z>1){ l.el.style.display='none'; return; } l.el.style.display=''; l.el.style.left=((v3.x+1)/2*innerWidth)+'px'; l.el.style.top=((1-v3.y)/2*innerHeight)+'px'; }); })();
</script></body></html>'''.replace('__DATA__', data)
dst3 = dst.parent / 'seoul-3d.html'
dst3.write_text(html3, encoding='utf-8')
print(dst3)
