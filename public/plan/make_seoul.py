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


def glass(x, y, w, h, inside, skip=None, sheer=True, letter=False):
    """관리실 유리벽: 투명 유리 가운데(바닥에서 0.3~2.1m)에 그라데이션 화이트 시트지(2026-12-07: 커튼이 바닥까지 내려와서 아래가 아니라 가운데 띠로), 안쪽(inside: N/S/E/W)에 쉬폰 커튼(2026-12-07 확정, 대전과 같게).
    skip: 문 자리 (시작, 끝). 2026-12-03: 문 위에는 유리를 두지 않는다. sheer=False: 커튼 없이 유리와 시트지만(상담실).
    2026-12-07: 문은 목재 슬라이딩으로 확정. 닫힌 모습과 열린 모습을 다 그려 두고 화면의 '문 상태' 버튼으로 바꿔 본다."""
    rect(x, y, w, h, GLASS)
    horizontal = w >= h
    off = 0.14
    full = (x, x + w) if horizontal else (y, y + h)
    runs = [full]
    if skip:
        runs = [(runs[0][0], skip[0]), (skip[1], runs[0][1])]
    pos = (y - off if inside == 'N' else y + h + off) if horizontal else (x - off if inside == 'W' else x + w + off)
    if letter:   # 유리 레터링(2026-12-07): 가장 긴 유리 구간 가운데, 바깥(홀) 쪽 면, 바닥에서 1.5m에 무광 블랙 컷팅 글자 한 줄(글자 높이 약 3cm)
        l1, l2 = max(runs, key=lambda r: r[1] - r[0])
        if horizontal:
            so = 1 if inside == 'N' else -1
            TEXT3.append(dict(x=(l1 + l2) / 2, y=(y + h if so > 0 else y) + so * 0.008, w=1.0, h=0.045, z=1.5, ry=0 if so > 0 else math.pi, s='TOMATOK VIP - PRIVATE CARE ROOM'))
        else:
            so = 1 if inside == 'W' else -1
            TEXT3.append(dict(x=(x + w if so > 0 else x) + so * 0.008, y=(l1 + l2) / 2, w=1.0, h=0.045, z=1.5, ry=math.pi / 2 * so, s='TOMATOK VIP - PRIVATE CARE ROOM'))
    for p1, p2 in runs:
        if p2 - p1 < 0.2 or not sheer:
            continue
        # 쉬폰 커튼(2026-12-07 확정, 블라인드에서 바꿈): 흰색 비치는 천, 천장 레일에서 바닥까지. 도면에는 가는 물결선으로 그린다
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
    if skip:   # 문 자리(2026-12-07 확정): 목재 슬라이딩 문. 닫힌 모습과 열린 모습을 다 만들어 두고 화면에서 바꿔 본다(st 꼬리표)
        p1, p2 = skip
        sd = -1 if p1 - full[0] >= full[1] - p2 else 1               # 여는 방향: 유리벽이 긴 쪽
        # 목재 슬라이딩 문(대전과 같은 어두운 우드): 문짝 폭 1.0m, 방 바깥쪽 벽면에 달고 유리벽 앞으로 민다. 열면 문 자리 0.9m가 다 비고, 여닫이처럼 휘두르는 자리가 필요 없다
        l1, l2 = p1 - 0.05, p2 + 0.05                                 # 문짝(문 자리보다 양쪽 5cm 넓게)
        r1, r2 = (l1 - 1.0, l2) if sd < 0 else (l1, l2 + 1.0)         # 레일
        if horizontal:
            s_out = 1 if inside == 'N' else -1                        # 방 바깥쪽 방향
            lc = (y + h if inside == 'N' else y) + s_out * 0.03
            ln = lambda u1, u2, st, sty: f'<line class="door-slide {st}" x1="{u1:.3f}" y1="{lc:.3f}" x2="{u2:.3f}" y2="{lc:.3f}" {sty}/>'
            bx3 = lambda u1, u2, t, hh, z, c, **kw: dict(x=u1, y=lc - t / 2, w=u2 - u1, d=t, h=hh, z=z, c=c, door='slide', **kw)
            knob = lambda u, **kw: dict(x=u, y=lc + (0.02 if s_out > 0 else -0.05), w=0.03, d=0.03, h=0.3, z=0.9, c='#2b2622', door='slide', **kw)
        else:
            s_out = 1 if inside == 'W' else -1
            lc = (x + w if inside == 'W' else x) + s_out * 0.03
            ln = lambda u1, u2, st, sty: f'<line class="door-slide {st}" x1="{lc:.3f}" y1="{u1:.3f}" x2="{lc:.3f}" y2="{u2:.3f}" {sty}/>'
            bx3 = lambda u1, u2, t, hh, z, c, **kw: dict(x=lc - t / 2, y=u1, w=t, d=u2 - u1, h=hh, z=z, c=c, door='slide', **kw)
            knob = lambda u, **kw: dict(x=lc + (0.02 if s_out > 0 else -0.05), y=u, w=0.03, d=0.03, h=0.3, z=0.9, c='#2b2622', door='slide', **kw)
        hk = l2 - 0.12 if sd < 0 else l1 + 0.09                       # 손잡이: 닫히는 쪽 끝
        SOLID, DASH = 'stroke="#5c4030" stroke-width="0.09"', 'stroke="#5c4030" stroke-width="0.04" stroke-dasharray="0.1 0.07"'
        a(ln(l1, l2, 'st-closed', SOLID))
        a(ln(l1 + sd, l2 + sd, 'st-closed', DASH))                    # 닫힌 모습: 점선은 문짝이 밀려 갈 자리
        a(ln(l1 + sd, l2 + sd, 'st-open', SOLID))                     # 열린 모습: 문 자리가 다 빈다
        for st, sh in (('closed', 0), ('open', sd)):
            BOX3.append(bx3(l1 + sh, l2 + sh, 0.04, 2.1, 0, '#5c4030', st=st))   # 문짝
            BOX3.append(knob(hk + sh, st=st))
        BOX3.append(bx3(r1, r2, 0.06, 0.06, 2.1, '#3a3632'))         # 위 레일


def bed_curtain(cx, y1, y2):
    """베드 사이 커튼(2026-12-03): 베드와 베드 사이를 세로로 가른다. 봉 + 주름 천."""
    n = max(8, int((y2 - y1) / 0.02))
    pts = ' '.join(f'{cx + 0.06 * math.sin((y2 - y1) * k / n / 0.28 * 2 * math.pi):.3f},{y1 + (y2 - y1) * k / n:.3f}' for k in range(n + 1))
    a(f'<line x1="{cx:.3f}" y1="{y1:.3f}" x2="{cx:.3f}" y2="{y2:.3f}" stroke="#8a8178" stroke-width="0.025"/>')
    a(f'<polyline points="{pts}" fill="none" stroke="#b08968" stroke-width="0.03"/>')
    BOX3.append(dict(x=cx - 0.02, y=y1, w=0.04, d=y2 - y1, h=0.04, z=WALL_H - 0.08, c='#8a8178'))
    BOX3.append(dict(x=cx - 0.02, y=y1, w=0.04, d=y2 - y1, h=WALL_H, z=0, c='#efe6d6', curtain=1))


def sink(cx, wall_y, d, w=0.44):
    """세면대(2026-12-03): 베드와 베드 사이, 머리맡 벽에 붙인 반원 세면대. d: 방이 벽에서 뻗는 방향(+1 아래, -1 위)."""
    r = w / 2
    dep = min(0.26, r + 0.04)
    a(f'<path d="M{cx - r:.3f} {wall_y:.3f} L{cx - r:.3f} {wall_y + d * (dep - r):.3f} A{r:.3f} {r:.3f} 0 0 {0 if d > 0 else 1} {cx + r:.3f} {wall_y + d * (dep - r):.3f} L{cx + r:.3f} {wall_y:.3f} Z" fill="#fff" stroke="#2f6b4f" stroke-width="0.03"/>')
    a(f'<ellipse cx="{cx:.3f}" cy="{wall_y + d * dep * 0.5:.3f}" rx="{r * 0.6:.3f}" ry="{dep * 0.3:.3f}" fill="#d5e3ea" stroke="#5f7f8c" stroke-width="0.02"/>')
    y0 = wall_y if d > 0 else wall_y - dep
    BOX3.append(dict(x=cx - r, y=y0, w=w, d=dep, h=0.85, z=0, c='#f4f1ea'))
    BOX3.append(dict(x=cx - r * 0.6, y=y0 + dep * 0.2, w=w * 0.6, d=dep * 0.6, h=0.02, z=0.85, c='#b9cdd6'))
    BOX3.append(dict(x=cx - 0.015, y=wall_y + (0.02 if d > 0 else -0.05), w=0.03, d=0.03, h=0.18, z=0.85, c='#8e979c'))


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


def bed_set(bx, by, aisle, head, gap, busy=True, side_seat=False, ext=None):
    """대전지사와 같은 관리실 구성(2026-12-04): 베드마다 ㄱ자 커튼(세로 변 + 발치), 미용기기 1대, 관리사 의자.
    bx, by: 베드 왼쪽 위. aisle: 세로 커튼을 치는 쪽(+1 동, -1 서). 보통 옆 베드 쪽이지만, 문이 옆에 있으면 문 쪽에 친다. head: 머리 쪽(-1 북, +1 남). gap: 두 베드 사이 간격.
    busy: 관리 중이면 커튼을 펼치고 손님·관리사를 둔다. 아니면 커튼을 레일 끝으로 젖히고 사람이 없다(대전과 같은 규칙).
    side_seat: 머리맡이 좁은 방(관리 2)은 관리사가 베드 바깥쪽 옆, 머리 가까이에 앉는다."""
    out = -aisle                                                     # 바깥쪽 방향
    off = min(0.12, gap / 2 - 0.03)
    ax = bx + 0.75 + off if aisle > 0 else bx - off                 # 통로 쪽 커튼
    ext = ext or (0.62 if side_seat else 0.33)
    ox = bx - ext if aisle > 0 else bx + 0.75 + ext                 # 발치 커튼의 바깥쪽 끝
    hy = by + 0.05 if head < 0 else by + 1.85                        # 머리 쪽 시작(세면대를 비켜 간다)
    fy = by + 1.9 + 0.18 if head < 0 else by - 0.18                  # 발치
    y1, y2 = min(hy, fy), max(hy, fy)
    x1, x2 = min(ax, ox), max(ax, ox)
    a(f'<path d="M{ax:.3f} {hy:.3f} L{ax:.3f} {fy:.3f} L{ox:.3f} {fy:.3f}" fill="none" stroke="#8a8178" stroke-width="0.02"/>')   # 레일
    BOX3.append(dict(x=ax - 0.02, y=y1, w=0.04, d=y2 - y1, h=0.04, z=WALL_H - 0.08, c='#8a8178'))
    BOX3.append(dict(x=x1, y=fy - 0.02, w=x2 - x1, d=0.04, h=0.04, z=WALL_H - 0.08, c='#8a8178'))
    # 천: 관리 중이면 끝까지, 아니면 레일 끝 0.3m로 모은다(통로 쪽은 머리 쪽 끝, 발치는 바깥쪽 끝)
    if busy:
        cy1, cy2, cx1, cx2 = y1, y2, x1, x2
    else:
        cy1, cy2 = (hy, hy + 0.3) if head < 0 else (hy - 0.3, hy)
        cx1, cx2 = (ox, ox + 0.3) if aisle > 0 else (ox - 0.3, ox)
    wav = lambda n, L: [0.05 * math.sin(L * k / n / (0.24 if busy else 0.08) * 2 * math.pi) for k in range(n + 1)]
    n = max(8, int((cy2 - cy1) / 0.02)); wv = wav(n, cy2 - cy1)
    a('<polyline points="' + ' '.join(f'{ax + wv[k]:.3f},{cy1 + (cy2 - cy1) * k / n:.3f}' for k in range(n + 1)) + '" fill="none" stroke="#b08968" stroke-width="0.03"/>')
    n = max(8, int((cx2 - cx1) / 0.02)); wv = wav(n, cx2 - cx1)
    a('<polyline points="' + ' '.join(f'{cx1 + (cx2 - cx1) * k / n:.3f},{fy + wv[k]:.3f}' for k in range(n + 1)) + '" fill="none" stroke="#b08968" stroke-width="0.03"/>')
    BOX3.append(dict(x=ax - 0.02, y=cy1, w=0.04, d=cy2 - cy1, h=WALL_H, z=0, c='#efe6d6', curtain=1))
    BOX3.append(dict(x=cx1, y=fy - 0.02, w=cx2 - cx1, d=0.04, h=WALL_H, z=0, c='#efe6d6', curtain=1))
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
    mx = edge + out * 0.05 - (0.3 if out < 0 else 0)
    my = (by + (0.85 if side_seat else 0.2)) if head < 0 else (by + 1.9 - (0.85 if side_seat else 0.2) - 0.35)
    a(f'<rect x="{mx:.3f}" y="{my:.3f}" width="0.3" height="0.35" rx="0.04" fill="#dfe3e6" stroke="#5f6b73" stroke-width="0.025"/>')
    BOX3.append(dict(x=mx, y=my, w=0.3, d=0.35, h=0.06, z=0, c='#8e979c'))
    BOX3.append(dict(x=mx + 0.03, y=my + 0.04, w=0.24, d=0.27, h=0.72, z=0.06, c='#e9edf0'))
    BOX3.append(dict(x=mx + 0.05, y=my + 0.12, w=0.2, d=0.03, h=0.2, z=0.85, c='#3a3632'))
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
floor = [(TOP_X, 0), (EAST, 0), (EAST, Y4), (NOOK[0], Y4), (NOOK[0], Y3 + NOOK[1]), (0, Y3 + NOOK[1]), (0, Y1), (TOP_X, Y1)]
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
rect(CORE_X - W, 3.55, W, 0.9, 'fill="#f6f1e8"')                            # 전실 서쪽 문 자리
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
rect(WCD_X - 0.04, LOBBY_Y + 0.56, 0.08, WC_Y - W / 2 - LOBBY_Y - 0.56, 'fill="#c9c4bb"')         # 남·여 사이 칸막이
for sx_ in (WCD_X - 0.8, WCD_X + 0.74):
    rect(sx_, LOBBY_Y + W / 2, 0.06, 0.95, 'fill="#c9c4bb"')                                      # 입구 안쪽 양옆 벽: 옆으로 돌아 들어가는 길을 만든다
rect(CORE_X - W, WC_Y - W / 2, R2_W + W, W, NEW)                            # 화장실 / 관리 2 (붉은 벽)
rect(CORE_X - W, LOBBY_Y, W, WC_Y - LOBBY_Y, NEW)
rect(2.2, Y1 - W / 2, CORE_X - 2.2, W, NEW)                                 # 위 칸 / 관리 1 (붉은 벽)
glass(R1_W - 0.05, Y1, 0.1, R1_D, 'W', (Y2 - 0.95, Y2 - 0.05))              # 관리 1 유리벽(동)
glass(0, Y2 - 0.05, R1_W, 0.1, 'N', letter=True)                                          # 관리 1 유리벽(남)
rect(R1_W - 0.05, Y2 - 0.95, 0.1, 0.9, 'fill="#f6f1e8"')                    # 관리 1 문 자리
glass(CORE_X - W, WC_Y, W, R2_D, 'E')                                        # 관리 2 유리벽(서)
glass(CORE_X - W, WC_Y + R2_D - 0.05, R2_W + W, 0.1, 'N', (EAST - 1.0, EAST - 0.1), letter=True)   # 관리 2 유리벽(남). 문은 동쪽(오른쪽) 끝(2026-12-04 현장 확인)
rect(EAST - 1.0, WC_Y + R2_D - 0.05, 0.9, 0.1, 'fill="#f6f1e8"')              # 관리 2 문 자리
rect(0, Y3 - W / 2, BX[0][1], W, NEW)                                       # 기계실 윗벽
# 상담실 홀 쪽 벽(2026-12-07 사용자 스케치): 문은 홀에서 볼 때 왼쪽(동쪽, 관리 3 옆) 끝. 오른쪽(서쪽)은 막고 화장품 진열대와 VIP LOUNGE 아트월을 만든다
CS_X, CS_E = BX[0][1], BX[0][1] + BX[0][2]
CS_DOOR = CS_E - 1.0                                                        # 문 자리 시작(폭 0.9m, 동쪽 끝에 문설주 0.1m)
AW_W = 1.4                                                                  # 아트월 폭
rect(CS_X, Y3 - W / 2, AW_W, W, ART)                                        # 아트월 벽
rect(CS_X + AW_W, Y3 - W / 2, CS_DOOR - CS_X - AW_W, W, PANEL)              # 진열대 뒤 벽
glass(CS_DOOR, Y3 - W / 2, 1.0, W, 'S', sheer=False)                        # 문 둘레는 유리 그대로(기존 유리문). 커튼은 없다
CS_F = Y3 - W / 2                                                           # 벽의 홀 쪽 면
for fx in (CS_X, CS_X + AW_W - 0.1):
    BOX3.append(dict(x=fx, y=CS_F - 0.06, w=0.1, d=0.06, h=WALL_H, z=0, c='#e3d9c8'))             # 아트월 양옆 베이지 기둥
BOX3.append(dict(x=CS_X, y=CS_F - 0.2, w=AW_W, d=0.2, h=0.12, z=WALL_H - 0.12, c='#e3d9c8'))      # 아트월 위 캐노피(간접 조명 자리)
a(f'<rect x="{CS_X:.2f}" y="{CS_F - 0.06:.3f}" width="{AW_W}" height="0.06" fill="#e3d9c8" stroke="#8a8178" stroke-width="0.02"/>')
# 화장품 진열대: 아트월과 문 사이, 폭 0.96m × 깊이 0.3m × 높이 2.1m, 선반 5단
DS_X, DS_W, DS_D = CS_X + AW_W, CS_DOOR - CS_X - AW_W, 0.3
a(f'<rect x="{DS_X:.2f}" y="{CS_F - DS_D:.3f}" width="{DS_W:.2f}" height="{DS_D}" rx="0.02" fill="#fff" stroke="#8a6a3f" stroke-width="0.035"/>')
for fx in (DS_X, DS_X + DS_W - 0.03):
    BOX3.append(dict(x=fx, y=CS_F - DS_D, w=0.03, d=DS_D, h=2.1, z=0, c='#d9d0c2'))               # 옆판
BOX3.append(dict(x=DS_X, y=CS_F - DS_D, w=DS_W, d=DS_D, h=0.4, z=0, c='#f4efe6'))                 # 하부 수납장
for zz in (0.4, 0.75, 1.1, 1.45, 1.8, 2.07):
    BOX3.append(dict(x=DS_X, y=CS_F - DS_D, w=DS_W, d=DS_D, h=0.03, z=zz, c='#d9d0c2'))           # 선반, 윗판
    if zz < 2:
        for k in range(5):
            BOX3.append(dict(x=DS_X + 0.1 + 0.17 * k, y=CS_F - DS_D + 0.09, w=0.08, d=0.08, h=0.16 if k % 2 else 0.11, z=zz + 0.03, c='#f4f1ea' if (k + int(zz * 10)) % 3 else '#c9a27c'))   # 화장품
rect(BX[0][1] + BX[0][2], Y3 - W / 2, 0.15, W, NEW)
for name, x0, w in BX[1:]:
    glass(x0, Y3 - W / 2, w, W, 'S', (x0 + 0.1, x0 + 1.0), letter=True)                  # 관리 3·4 유리벽(홀 쪽)
    rect(x0 + w, Y3 - W / 2, 0.15, W, NEW)
rect(BX[2][1] + BX[2][2], Y3 - W / 2, EAST - BX[2][1] - BX[2][2], W, NEW)
rect(NOOK[0] - W, Y3, W, BOT_D, NEW)                                        # 상담실 서쪽 벽
for name, x0, w in BX:
    rect(x0 + w, Y3, 0.15, BOT_D, NEW)                                      # 아래 방 사이 벽
LOGO3.append(dict(x=CS_X + AW_W / 2, y=CS_F - 0.012, w=0.9, h=0.874, z=1.0, ry=math.pi, c='#fbf3e4'))   # 아트월 로고: 홀(북쪽)을 본다
text(CS_X + AW_W / 2, CS_F - 0.2, 'VIP LOUNGE 아트월', 0.17)
text(DS_X + DS_W / 2, CS_F - DS_D - 0.1, '화장품 진열대', 0.17)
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
text(CORE_X + 2.9, 2.25, 'ELEV', 0.26)
for k in range(7):
    a(f'<line x1="{CORE_X + 0.8:.2f}" y1="{0.45 + 0.35 * k:.2f}" x2="{CORE_X + 1.8:.2f}" y2="{0.45 + 0.35 * k:.2f}" stroke="#8d867b" stroke-width="0.03"/>')
    a(f'<line x1="{CORE_X + 4.0:.2f}" y1="{0.45 + 0.35 * k:.2f}" x2="{CORE_X + 5.6:.2f}" y2="{0.45 + 0.35 * k:.2f}" stroke="#8d867b" stroke-width="0.03"/>')
text(CORE_X + 3.0, 4.05, '전실', 0.3, weight='600')
text(WCD_X + 1.6, 6.3, '화장실(남)', 0.26, weight='600')   # 승강기에서 볼 때 왼쪽(동)
text(WCD_X - 1.6, 6.3, '화장실(여)', 0.26, weight='600')   # 오른쪽(서)
door(CORE_X - W, 3.55, 0.9, 'WS')                                            # 전실에서 복도로
# 전실 동선(2026-12-07 사용자 설명): 계단을 올라오거나 승강기에서 내리면 화장실 입구가 정면이고, 오른쪽(서)으로 가면 관리실(VIP 라운지), 왼쪽(동)으로 가면 서울사무실이다
rect(EAST - 0.12, 3.55, 0.24, 0.9, 'fill="#f6f1e8"')                          # 전실 동쪽 문 자리(서울사무실로). 위치는 서쪽 문과 마주 보게 잡았다(EST)
door(EAST - 0.12, 3.55, 0.9, 'ES')
text(EAST + 0.2, 3.9, '서울사무실 →', 0.2, '#6b6259', 'start')
text(CORE_X + 0.25, 4.3, '← VIP 라운지', 0.2, '#6b6259', 'start')

# ── 문 ────────────────────────────────────────────────────────
# 관리 1~4(2026-12-07 확정): 유리문을 떼고 목재 슬라이딩 문으로 한다(glass()에서 그린다). 여닫이 문짝은 그리지 않는다
door(CS_DOOR + 0.9, Y3, 0.9, 'WS')                                            # 상담실(동쪽 끝, 관리 3 쪽 벽으로 젖혀 열린다). 기존 유리문 그대로
BOX3.append(dict(x=CS_DOOR, y=Y3 - 0.02, w=0.9, d=0.04, h=2.1, z=0, c='glass'))                   # 3D에는 닫힌 유리문으로
BOX3.append(dict(x=CS_DOOR + 0.07, y=Y3 - 0.06, w=0.03, d=0.12, h=0.4, z=0.9, c='#8e979c'))       # 손잡이

# ── 1차 배치(제안) ────────────────────────────────────────────
# 2026-12-03: 방마다 세면대는 베드와 베드 사이 머리맡 벽에, 베드 머리는 세면대 쪽(대전과 같은 방식)
# 2026-12-04: 관리실을 대전지사와 같게 — 베드마다 ㄱ자 커튼과 기기, 유리는 그라데이션 시트지 + 안쪽 쉬폰 커튼, 문은 목재 슬라이딩(2026-12-07 확정)
# 관리 1(2026-12-04): 베드 2대를 가로로 눕힌다. 문(동쪽 벽)으로 들어서면 정면인 서쪽 벽이 머리맡이다. 베드 사이 0.9m, 머리맡 0.55m에 관리사가 앉는다
def r1_beds():   # 세로 베드용 함수에 (y, x)로 넘겨 그린다. transposed()가 다시 맞바꾼다
    for k, aisle in ((0, 1), (1, -1)):
        bed(Y1 + 0.45 + 1.65 * k, 0.55)
        bed_set(Y1 + 0.45 + 1.65 * k, 0.55, aisle, -1, 0.9)   # 두 베드 관리 중
    sink(Y1 + 0.45 + 0.75 + 0.45, 0.08, 1)                    # 세면대는 두 베드 사이 머리맡(서쪽) 벽
transposed(r1_beds)
H3 = 0.85
rect(0.2, Y2 - 0.75, 1.2, 0.5, FUR, 'rx="0.04"')
H3 = None
text(0.8, Y2 - 0.42, '장', 0.17)
# 관리 2: 베드 2대(머리 북쪽), 사이 1.0m. 3대는 너무 좁아 2대로 줄였다(2026-12-03)
for k in range(2):
    bed(CORE_X + 1.75 + 1.75 * k, WC_Y + 0.25)
sink(CORE_X + 3.0, WC_Y + 0.08, 1)
# 관리 2(2026-12-04): 문이 동쪽 끝에 있어서, 두 베드 모두 세로 커튼을 문 쪽(동)에 친다. 열린 쪽이 문을 보지 않는다. 베드 사이는 서쪽 베드의 커튼이 가른다
bed_set(CORE_X + 3.5, WC_Y + 0.25, 1, -1, 1.0, True, True, 0.88)      # 한 베드만 관리 중. 머리맡이 0.25m라 관리사는 옆에 앉는다
bed_set(CORE_X + 1.75, WC_Y + 0.25, 1, -1, 1.0, False, True)
H3 = 1.8
rect(EAST - 0.75, WC_Y + 0.3, 0.55, 1.4, FUR, 'rx="0.04"')
H3 = None
text(EAST - 0.47, WC_Y + 1.05, '장', 0.17)
# 관리 3, 4(2026-12-04): 베드 1대씩(머리 남쪽). 문이 북서쪽이라 베드는 동쪽으로 붙이고, 세로 커튼은 문 쪽(서)에 친다
for name, x0, w in BX[1:]:
    bx = x0 + w - 0.75 - 0.6                                           # 동쪽 벽에서 0.6m(기기 자리)
    bed(bx, Y4 - 2.45, True, 1)                                        # 머리맡 0.55m에 관리사가 앉는다
    sink(x0 + (bx - x0) / 2, Y4 - 0.02, -1)                            # 세면대는 베드 서쪽 머리맡 벽
    bed_set(bx, Y4 - 2.45, -1, 1, 1.0, name == '관리 4', False, 0.6)   # 관리 3은 비어 있고 관리 4는 관리 중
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
# 의자 3개(2026-12-03): 관리 1 유리벽 아래, 서쪽 창과 기둥 사이 2.0m에 나란히. 안마의자가 아니라 일반 의자. 등은 관리 1 쪽, 홀을 보고 앉는다
CH = 0.5
for k in range(3):
    mx, my = 0.15 + (CH + 0.04) * k, Y2 + 0.1
    a(f'<rect x="{mx:.3f}" y="{my:.2f}" width="{CH}" height="{CH}" rx="0.08" {FUR}/>')
    a(f'<rect x="{mx:.3f}" y="{my:.2f}" width="{CH}" height="0.1" rx="0.04" fill="#e9e1d6" stroke="#2f6b4f" stroke-width="0.02"/>')
    BOX3.append(dict(x=mx, y=my + 0.08, w=CH, d=CH - 0.08, h=0.08, z=0.38, c='#e9e1d6'))        # 좌판
    BOX3.append(dict(x=mx, y=my, w=CH, d=0.08, h=0.85, z=0, c='#e9e1d6'))                       # 등받이
    for lx, ly in ((mx + 0.02, my + 0.1), (mx + CH - 0.06, my + 0.1), (mx + 0.02, my + CH - 0.06), (mx + CH - 0.06, my + CH - 0.06)):
        BOX3.append(dict(x=lx, y=ly, w=0.04, d=0.04, h=0.38, z=0, c='#8a8178'))                  # 다리
text(0.85, Y2 + 0.82, '의자 3', 0.17)
# 화분은 뺐다(2026-12-04). 그 자리(의자와 기둥 사이 0.26m)에 넣었던 인출식 수납장도 뺐다(2026-12-04: 자리가 거기가 아니다). 비워 둔다
# 커피 진열장(2026-12-03): 기둥 뒤(기둥과 관리 1 유리벽 사이 0.55m)를 막고, 기둥 오른쪽에 통로를 보는 붙박이 진열장을 넣는다
# 진열장 폭 1.1m(기둥 앞면과 한 줄) × 깊이 0.6m, 아래는 수납장 + 머신 올리는 상판, 위는 선반 2단
CF_X, CF_Y, CF_W, CF_D = COL[0] + COL[1], Y2 + 0.05, 0.6, COL_Y + COL[1] - Y2 - 0.05
a(f'<rect x="{COL[0]}" y="{CF_Y:.2f}" width="{COL[1]}" height="{COL_Y - CF_Y:.2f}" fill="#d9d0c2" stroke="#8a8178" stroke-width="0.03"/>')
BOX3.append(dict(x=COL[0], y=CF_Y, w=COL[1], d=COL_Y - CF_Y, h=WALL_H, z=0, c='#d9d0c2'))           # 기둥 뒤 막음
H3 = 0.9
rect(CF_X, CF_Y, CF_W, CF_D, FUR, 'rx="0.03"')
H3 = None
a(f'<rect x="{CF_X + 0.14:.2f}" y="{CF_Y + 0.15:.2f}" width="0.34" height="0.36" rx="0.04" fill="#3a3632"/>')
BOX3.append(dict(x=CF_X + 0.14, y=CF_Y + 0.15, w=0.34, d=0.36, h=0.42, z=0.9, c='#2b2622'))        # 커피머신
BOX3.append(dict(x=CF_X + 0.16, y=CF_Y + 0.58, w=0.3, d=0.22, h=0.4, z=0.9, c='#f4f4f2'))         # 냉온정수기
BOX3.append(dict(x=CF_X + 0.42, y=CF_Y + 0.66, w=0.05, d=0.06, h=0.05, z=1.0, c='#8e979c'))      # 출수구
BOX3.append(dict(x=CF_X + 0.25, y=CF_Y + 0.88, w=0.2, d=0.14, h=0.12, z=0.9, c='#ffffff'))          # 컵
BOX3.append(dict(x=CF_X, y=CF_Y, w=0.03, d=CF_D, h=2.1, z=0, c='#d9d0c2'))                         # 뒤판
for yy in (CF_Y, CF_Y + CF_D - 0.03):
    BOX3.append(dict(x=CF_X, y=yy, w=CF_W, d=0.03, h=2.1, z=0, c='#d9d0c2'))                       # 옆판
for zz in (1.5, 1.8, 2.07):
    BOX3.append(dict(x=CF_X, y=CF_Y, w=0.35 if zz < 2 else CF_W, d=CF_D, h=0.03, z=zz, c='#d9d0c2'))   # 선반, 윗판
for k in range(3):
    BOX3.append(dict(x=CF_X + 0.1, y=CF_Y + 0.15 + 0.3 * k, w=0.12, d=0.12, h=0.16, z=1.53, c='#a8744f'))
text(CF_X + CF_W + 0.42, CF_Y + 0.5, '커피 진열장', 0.17)
# 기둥 홀 쪽 면의 얕은 선반 2단(제품·잔 진열)은 뺐다(2026-12-07 사용자 표시). 기둥 면은 마감판만 두고 비운다
BOX3.append(dict(x=COL[0], y=COL_Y + COL[1], w=COL[1], d=0.015, h=WALL_H, z=0, c='#d9d0c2'))          # 기둥 홀 쪽 마감판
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

# 홀(2026-12-03): 서쪽 창 앞에 가로 1900 TV, 그 앞에 소파(TV를 본다). 소파 뒤(동쪽)는 입구에서 상담실까지 가는 통로. 안내 데스크는 없다
TV_Y = Y2 + 1.3
rect(0.14, TV_Y, 0.08, 1.9, 'fill="#2b2622"')
BOX3.append(dict(x=0.14, y=TV_Y, w=0.08, d=1.9, h=1.07, z=0.75, c='#1f1c1a'))
BOX3.append(dict(x=0.14, y=TV_Y + 0.75, w=0.3, d=0.4, h=0.75, z=0, c='#5a524a'))     # TV 스탠드
text(0.72, TV_Y + 0.35, 'TV 1900', 0.17)
SF_X, SF_Y, SF_L = 2.1, Y2 + 1.35, 1.8
H3 = 0.42
rect(SF_X, SF_Y, 0.85, SF_L, FUR, 'rx="0.15"')
H3 = 0.8
rect(SF_X + 0.65, SF_Y, 0.2, SF_L, 'fill="#e9e1d6" stroke="#2f6b4f" stroke-width="0.02"', 'rx="0.08"')
H3 = None
text(SF_X + 0.35, SF_Y + SF_L / 2 + 0.06, '소파', 0.17)
a(f'<circle cx="1.3" cy="{SF_Y + SF_L / 2:.2f}" r="0.3" {FUR}/>')
BOX3.append(dict(x=1.0, y=SF_Y + SF_L / 2 - 0.3, w=0.6, d=0.6, h=0.4, z=0, c='#3a3632'))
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
text(2.75, 1.3, '린넨창고', 0.26, weight='600')
text(2.75, 1.58, '선반 D450 · 문 위치 확인 필요', 0.16, '#6b6259')
# 린넨창고(2026-12-04): 위 칸을 린넨창고로 쓴다. 북쪽 벽과 서쪽 벽에 ㄱ자 선반(깊이 0.45m, 5단)
for lx, ly, lw, ld in ((TOP_X + 0.15, 0.15, 3.0, 0.45), (TOP_X + 0.15, 0.6, 0.45, 1.3)):
    a(f'<rect x="{lx:.2f}" y="{ly:.2f}" width="{lw}" height="{ld}" fill="#fff" stroke="#2f6b4f" stroke-width="0.03"/>')
    for zz in (0.1, 0.5, 0.9, 1.3, 1.7):
        BOX3.append(dict(x=lx, y=ly, w=lw, d=ld, h=0.03, z=zz, c='#d9d0c2'))
        BOX3.append(dict(x=lx + 0.05, y=ly + 0.05, w=lw - 0.1, d=ld - 0.1, h=0.2, z=zz + 0.03, c='#f7f4ee' if zz != 0.9 else '#e3ecdf'))   # 접어 쌓은 린넨
    for px, py in ((lx, ly), (lx + lw - 0.04, ly), (lx, ly + ld - 0.04), (lx + lw - 0.04, ly + ld - 0.04)):
        BOX3.append(dict(x=px, y=py, w=0.04, d=0.04, h=1.95, z=0, c='#8a8178'))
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
<p><a id="to3d" href="seoul-3d.html">3D로 보기</a></p>
<p>2026-12-03 받은 손 스케치의 치수로 그렸습니다. 초록 숫자는 스케치에 적힌 치수(mm)입니다.</p>
<p class="legend"><span><i style="background:#3a3632"></i>기존 벽</span><span><i style="background:#c8553d"></i>스케치의 붉은 벽</span><span><i style="background:#dff1f7;outline:1px solid #7fb2c4"></i>관리실 유리벽(가운데 그라데이션 화이트 시트지) + 안쪽 쉬폰 커튼(물결선)</span><span><i style="background:#5c4030"></i>목재 슬라이딩 문(점선: 문짝이 밀려 가는 자리)</span><span><i style="background:#9ccf6a"></i>창</span></p>
<div class="pick">관리실 문 상태 <nav class="menu" id="stsel" aria-label="문 상태 선택"><a href="?st=closed" data-st="closed">닫힘</a><a href="?st=open" data-st="open">열림</a></nav></div>
<svg viewBox="-1.2 -0.9 13.6 15.9" role="img" aria-label="서울사무소 배치 도면">
{svg}
</svg>
<p><b>확정 사항 (2026-12-07)</b></p>
<ul>
<li>관리실 유리벽 안쪽: 쉬폰 커튼(흰색, 천장 레일에서 바닥까지). 블라인드는 쓰지 않습니다. 시트지는 유리 가운데(바닥에서 0.3~2.1m)에 위아래로 번지는 그라데이션 화이트로 붙입니다. 커튼이 바닥까지 내려와서 아래쪽은 비웁니다</li>
<li>관리실 문: 목재 슬라이딩(어두운 우드, 문짝 폭 1.0m). 방 바깥 벽면에 달아 유리벽 앞으로 밀고, 열면 문 자리 0.9m가 전부 열립니다. 대전지사와 같습니다</li>
<li>유리 레터링: 관리실마다 홀 쪽 유리에 TOMATOK VIP - PRIVATE CARE ROOM 한 줄. 그라데이션 시트지 겉에 무광 블랙 컷팅 시트, 글자 높이 약 3cm, 바닥에서 1.5m</li>
<li>현장 확인 필요: 유리벽 프레임 위에 슬라이딩 레일을 달 수 있는지, 쉬폰 커튼 레일을 천장에 달 자리</li>
</ul>
<p><b>스케치에 없어서 사진 비율로 잡은 곳</b></p>
<ul>
<li>계단·승강기·전실·화장실의 세로 위치와 내부 모양. 화장실 입구는 2026-12-07 현장 사진대로 승강기 정면 벽에 내고(가운데 가림판, 양옆으로 남·여), 치수는 사진 비율로 잡았습니다</li>
<li>관리 2의 깊이 2.6m (스케치의 3300은 지워져 있습니다)</li>
<li>남서쪽 기계실 1.1 × 1.5m(쇠문은 항상 닫혀 있음), 창과 문의 위치</li>
<li>가구 배치는 전부 1차 제안입니다</li>
<li>유리벽은 관리실과 상담실이 홀·복도와 맞닿는 면에 넣었습니다. 방과 방 사이는 막힌 벽으로 뒀습니다. 상담실 홀 쪽 벽은 문(동쪽 끝, 기존 유리문) 옆을 막고 화장품 진열대와 VIP LOUNGE 아트월을 넣었습니다(2026-12-07)</li>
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
    if x1 == x2:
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
data = json.dumps(dict(floor=floor, zones=FLOOR3, boxes=boxes, labels=LABEL3, logos=LOGO3, texts=TEXT3), ensure_ascii=False)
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
  <p class="hint">확정(2026-12-07): 관리실 유리벽 안쪽은 쉬폰 커튼(흰색, 바닥까지), 문은 목재 슬라이딩(어두운 우드, 폭 1.0m)입니다. 문은 유리벽 앞으로 비켜서 0.9m가 다 열립니다. 방 안이 벽에 가려 안 보이면 '벽 낮게 보기'를 켜세요.<br>드래그로 회전, 휠·두 손가락으로 확대할 수 있습니다.</p>
</aside>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>
<script>
const D=__DATA__;
const WC={'#3a3632':'#d2ccc2','#c8553d':'#e3a892','#3d5a99':'#a9b9de','#fff':'#ffffff','#f4efe6':'#ffffff','#e9e1d6':'#c9d8bd'};
const scene=new THREE.Scene(); scene.background=new THREE.Color(0xe9ebee);
const camera=new THREE.PerspectiveCamera(40,innerWidth/innerHeight,0.1,200);
const renderer=new THREE.WebGLRenderer({antialias:true}); renderer.setPixelRatio(Math.min(devicePixelRatio,2)); renderer.setSize(innerWidth,innerHeight); document.body.appendChild(renderer.domElement);
const controls=new THREE.OrbitControls(camera,renderer.domElement);
const P=(x,y,z)=>new THREE.Vector3(x,z||0,y);   // 도면 (x, y) → 3D (x, 높이, z)
controls.target.copy(P(5.4,7,0)); camera.position.copy(P(5.4,22,17)); controls.update();
// 대전지사와 같은 조명과 윤곽선
scene.add(new THREE.HemisphereLight(0xffffff,0xb4b8bc,0.72)); const sun=new THREE.DirectionalLight(0xffffff,0.36);   // 서울은 바닥·가구 색이 옅어서 대전보다 조금 약하게
sun.position.set(-20,40,25); scene.add(sun);
const lineMat=new THREE.LineBasicMaterial({color:0x2b3640,transparent:true,opacity:0.45});
const sh=new THREE.Shape(); D.floor.forEach((p,i)=>i?sh.lineTo(p[0],p[1]):sh.moveTo(p[0],p[1]));
const fl=new THREE.Mesh(new THREE.ShapeGeometry(sh),new THREE.MeshLambertMaterial({color:0xe8dfd0,side:THREE.DoubleSide})); fl.rotation.x=Math.PI/2; scene.add(fl);
const dotTex=len=>{ const cv=document.createElement('canvas'); cv.width=8; cv.height=512; const c=cv.getContext('2d'); c.fillStyle='rgba(200,230,242,0.2)'; c.fillRect(0,0,8,512);   // 시트지는 가운데 띠: 바닥에서 0.3~2.1m, 1.0~1.4m가 가장 짙다(len: 유리 높이)
  const g=c.createLinearGradient(0,512*(1-0.3/len),0,512*(1-2.1/len)); g.addColorStop(0,'rgba(255,255,255,0)'); g.addColorStop(0.2,'rgba(255,255,255,0.4)'); g.addColorStop(0.38,'rgba(255,255,255,0.95)'); g.addColorStop(0.62,'rgba(255,255,255,0.95)'); g.addColorStop(0.8,'rgba(255,255,255,0.4)'); g.addColorStop(1,'rgba(255,255,255,0)');
  c.fillStyle=g; c.fillRect(0,0,8,512); return new THREE.CanvasTexture(cv); };
const curtain=(b,h)=>{ // 주름 커튼: 벽을 따라 물결치는 천 + 위 레일
  const alongX=b.w>=b.d, len=alongX?b.w:b.d, n=Math.max(16,Math.round(len/0.02)), g=new THREE.PlaneGeometry(len,h-0.12,n,1), pos=g.attributes.position;
  for(let i=0;i<pos.count;i++){ const u=pos.getX(i)+len/2; pos.setZ(i,0.06*Math.sin(u/(b.wl||0.28)*2*Math.PI)); }
  g.computeVertexNormals();
  const m=new THREE.Mesh(g,new THREE.MeshLambertMaterial({color:b.cc?new THREE.Color(b.cc):0xE9DFC9,emissive:0x2e2a24,side:THREE.DoubleSide,transparent:b.o!=null,opacity:b.o==null?1:b.o,depthWrite:b.o==null})); if(!alongX) m.rotation.y=Math.PI/2;
  m.position.copy(P(b.x+b.w/2,b.y+b.d/2,(h-0.12)/2)); scene.add(m);
  return m; };
const plant=b=>{ const cx=b.x+b.w/2, cy=b.y+b.d/2, G=[0x4F7A4A,0x5F8F55,0x6F9A62,0x86AD75]; let seed=7; const rnd=()=>{ seed=(seed*16807)%2147483647; return seed/2147483647; };
  const pot=new THREE.Mesh(new THREE.CylinderGeometry(b.w*0.5,b.w*0.36,0.4,20),new THREE.MeshLambertMaterial({color:0xe6dfd2})); pot.position.copy(P(cx,cy,0.2)); scene.add(pot);
  const tr=new THREE.Mesh(new THREE.CylinderGeometry(0.02,0.03,b.h*0.45,8),new THREE.MeshLambertMaterial({color:0x6b4e2e})); tr.position.copy(P(cx,cy,0.4+b.h*0.22)); scene.add(tr);
  for(let k=0;k<20;k++){ const a=rnd()*6.28, r=rnd()*b.w*0.75, m=new THREE.Mesh(new THREE.IcosahedronGeometry(0.08+rnd()*0.08,0),new THREE.MeshLambertMaterial({color:G[k%4],flatShading:true})); m.position.copy(P(cx+Math.cos(a)*r,cy+Math.sin(a)*r,0.7+rnd()*(b.h-0.75))); scene.add(m); }
  return pot; };
const box=(b,h)=>{ if(b.ball){ const m=new THREE.Mesh(new THREE.SphereGeometry(b.r,20,14),new THREE.MeshLambertMaterial({color:new THREE.Color(b.c)})); m.position.copy(P(b.x,b.y,b.z)); scene.add(m); return m; }
  if(b.plant) return plant(b); if(b.curtain) return curtain(b,h); if(b.c==='glass'){ const g=new THREE.Mesh(new THREE.BoxGeometry(b.w,h,b.d),new THREE.MeshBasicMaterial({map:dotTex((b.z||0)+h),transparent:true,depthWrite:false})); g.position.copy(P(b.x+b.w/2,b.y+b.d/2,(b.z||0)+h/2)); scene.add(g); return g; }
  const m=new THREE.Mesh(new THREE.BoxGeometry(b.w,h,b.d),new THREE.MeshLambertMaterial({color:new THREE.Color(WC[b.c]||b.c),transparent:b.o!=null,opacity:b.o==null?1:b.o})); m.position.copy(P(b.x+b.w/2,b.y+b.d/2,(b.z||0)+h/2)); scene.add(m);
  if(b.o==null&&h>0.03){ const e=new THREE.LineSegments(new THREE.EdgesGeometry(m.geometry),lineMat); e.position.copy(m.position); scene.add(e); m.userData.edge=e; }   // 윤곽선
  return m; };
D.zones.forEach(z=>box({x:z.x,y:z.y,w:z.w,d:z.d,c:z.c,z:0},0.02));
const walls=[], doors=[]; D.boxes.forEach(b=>{ const m=box(b,b.h); if(b.door) doors.push({m,k:b.door,st:b.st}); if(b.h>=2.39||b.z>=2) walls.push({m,b}); });
// 관리실 문 상태(닫힘 / 열림): 주소의 ?st= 값으로 기억하고 도면 화면에도 넘긴다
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
  spread('TOMATOK',150,'500 70px Georgia,serif',380); spread('VIP',470,'700 400px Georgia,serif',680); spread('LOUNGE',640,'500 110px Georgia,serif',680);
  const m=new THREE.Mesh(new THREE.PlaneGeometry(l.w,l.h),new THREE.MeshBasicMaterial({map:new THREE.CanvasTexture(cv),transparent:true})); m.rotation.y=l.ry==null?Math.PI/2:l.ry; m.position.copy(P(l.x,l.y,l.z+l.h/2)); scene.add(m); });
// 유리 레터링: 시트지 겉에 붙이는 무광 블랙 한 줄 글자
D.texts.forEach(t=>{ const cv=document.createElement('canvas'); cv.width=1600; cv.height=72; const c=cv.getContext('2d'); c.fillStyle='#1e1b19'; c.textAlign='center'; c.textBaseline='middle';
  let px=46; c.font='600 '+px+'px "Helvetica Neue",Arial,sans-serif'; if('letterSpacing' in c) c.letterSpacing='3px'; const w=c.measureText(t.s).width; if(w>1520){ px*=1520/w; c.font='600 '+px+'px "Helvetica Neue",Arial,sans-serif'; } c.fillText(t.s,800,38);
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
