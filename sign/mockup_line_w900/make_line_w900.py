import re,sys
src=open('/Users/ymy/project/vip_lounge/sign/final_v2/TOMATOK_VIP_LOUNGE_V11.svg').read()
art=re.search(r'<g id="artwork".*?>(.*)</g>\s*</svg>',src,re.S).group(1)
W0,H0=996.4732,959.3698
html=r'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>
html,body{margin:0;background:#1b1816}svg{display:block}
text{font-family:"Pretendard","Apple SD Gothic Neo",sans-serif}
</style></head><body><svg id="s" xmlns="http://www.w3.org/2000/svg">
<defs>
<g id="logo">ART</g>
<filter id="tex" x="0" y="0" width="100%" height="100%" filterUnits="objectBoundingBox">
  <feTurbulence type="fractalNoise" baseFrequency="0.02" numOctaves="5" seed="7" result="n"/>
  <feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 0.55 -0.12" result="dk"/>
  <feTurbulence type="fractalNoise" baseFrequency="0.09" numOctaves="3" seed="3" result="n2"/>
  <feColorMatrix in="n2" type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 0.12 -0.03" result="lt"/>
  <feMerge><feMergeNode in="SourceGraphic"/><feMergeNode in="dk"/><feMergeNode in="lt"/></feMerge>
</filter>
<filter id="spark" x="0" y="0" width="100%" height="100%">
  <feTurbulence type="fractalNoise" baseFrequency="1.1" numOctaves="1" seed="11"/>
  <feColorMatrix type="matrix" values="0 0 0 0 1  0 0 0 0 0.93  0 0 0 0 0.8  0 0 0 14 -9.6"/>
</filter>
<filter id="b1" filterUnits="userSpaceOnUse" x="-300" y="-300" width="2400" height="3100"><feGaussianBlur stdDeviation="3"/></filter>
<filter id="b2" filterUnits="userSpaceOnUse" x="-300" y="-300" width="2400" height="3100"><feGaussianBlur stdDeviation="14"/></filter>
<filter id="b3" filterUnits="userSpaceOnUse" x="-300" y="-300" width="2400" height="3100"><feGaussianBlur stdDeviation="55"/></filter>
<filter id="b4" filterUnits="userSpaceOnUse" x="-300" y="-300" width="2400" height="3100"><feGaussianBlur stdDeviation="28"/></filter>
<mask id="glowmask" maskUnits="userSpaceOnUse" x="0" y="0" width="1800" height="2500"><rect width="1800" height="2500" fill="#000"/><g id="mk"></g></mask>
<linearGradient id="vig" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity=".35"/><stop offset=".12" stop-color="#000" stop-opacity="0"/><stop offset=".85" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".3"/></linearGradient>
</defs>
<g id="wall"></g><g id="lg"></g><g id="dm"></g><g id="cap"></g>
</svg><script>
const q=new URLSearchParams(location.search), view=q.get('view')||'night', px=+(q.get('px')||2);
const night=view!=='day', dims=view==='dims', close=view==='close';
const W0=__W0__,H0=__H0__, S=900/W0, LW=8/S;            // 8mm 라인(실제 치수)
const WALLW=1800, WALLH=2500, LX=(WALLW-900)/2;
const s=document.getElementById('s');
// VIP 가운데를 바닥에서 1600 높이에
document.getElementById('lg').innerHTML='<use href="#logo" fill="none"/>';
const bb=id=>{const b=document.getElementById(id).getBBox();return {x:b.x*S,y:b.y*S,w:b.width*S,h:b.height*S}};
const V=bb('VIP'),T=bb('TOMATOK'),L=bb('LOUNGE'),Iv=bb('VIP-I'),Lo=bb('LOUNGE-L'),A=bb('artwork0');
const LY=WALLH-1600-(V.y+V.h/2);
const tf=`translate(${LX-A.x} ${LY}) scale(${S})`;
const use=(extra)=>`<use href="#logo" transform="${tf}" fill="none" stroke-linejoin="round" stroke-linecap="round" ${extra}/>`;
document.getElementById('mk').innerHTML=use(`stroke="#fff" stroke-width="${LW*1.5}" filter="url(#b4)"`)+use(`stroke="#fff" stroke-width="${LW*3}" filter="url(#b3)" opacity=".7"`);
const base=night?'#231f1c':'#a39b8e';
let w=`<rect width="${WALLW}" height="${WALLH}" fill="${base}" ${dims?'':'filter="url(#tex)"'}/>`;
if(!night) w+=`<rect width="${WALLW}" height="${WALLH}" fill="#fff" filter="url(#spark)" opacity=".35"/>`;
w+=`<rect width="${WALLW}" height="${WALLH}" fill="url(#vig)" opacity="${night?1:.35}"/>`;
document.getElementById('wall').innerHTML=w;
let g='';
if(night){
  g+=use(`stroke="#ffb866" stroke-width="${LW*3}" filter="url(#b3)" opacity=".5"`);
  if(!dims) g+=`<rect width="${WALLW}" height="${WALLH}" fill="#fff" filter="url(#spark)" mask="url(#glowmask)" opacity=".9"/>`;
  g+=use(`stroke="#ffd9a0" stroke-width="${LW*1.6}" filter="url(#b2)" opacity=".85"`);
  g+=use(`stroke="#ffe9c8" stroke-width="${LW*1.15}" filter="url(#b1)"`);
  g+=use(`stroke="#fff8ea" stroke-width="${LW}"`);
  g+=use(`stroke="#ffffff" stroke-width="${LW*0.45}"`);
}else{
  g+=`<g transform="translate(3 4)">`+use(`stroke="#000" stroke-width="${LW}" filter="url(#b1)" opacity=".45"`)+`</g>`;
  g+=use(`stroke="#ece6da" stroke-width="${LW}"`);
  g+=use(`stroke="#ffffff" stroke-width="${LW*0.35}" opacity=".7"`);
}
document.getElementById('lg').innerHTML=g;
// 화면
let vb=[0,0,WALLW,WALLH];
if(close){const m=110; vb=[LX-m,LY-m,900+2*m,H0*S+2*m];}
if(dims){vb=[-760,-150,WALLW+1520,WALLH+330];}
s.setAttribute('viewBox',vb.join(' ')); s.setAttribute('width',vb[2]*px); s.setAttribute('height',vb[3]*px);
if(dims){
  const r=v=>Math.round(v), c='#f1e9dc', fs=44;
  const ln=(x1,y1,x2,y2,o=1)=>`<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${c}" stroke-width="2.5" opacity="${o}"/>`;
  const tick=(x,y,h)=>h?ln(x,y-14,x,y+14):ln(x-14,y,x+14,y);
  const hd=(x1,x2,y,t,up=true)=>ln(x1,y,x2,y)+tick(x1,y,1)+tick(x2,y,1)+`<text x="${(x1+x2)/2}" y="${y+(up?-16:fs)}" text-anchor="middle" font-size="${fs}" fill="${c}">${t}</text>`;
  const vd=(x,y1,y2,t,left=false)=>ln(x,y1,x,y2)+tick(x,y1,0)+tick(x,y2,0)+`<text x="${x+(left?-18:18)}" y="${(y1+y2)/2+fs*.35}" text-anchor="${left?'end':'start'}" font-size="${fs}" fill="${c}">${t}</text>`;
  const ext=(x1,y1,x2,y2)=>ln(x1,y1,x2,y2,.35);
  const top=LY, bot=LY+H0*S, x0=LX, x1=LX+900;
  let d=`<rect x="0" y="0" width="${WALLW}" height="${WALLH}" fill="none" stroke="${c}" stroke-width="3" opacity=".6"/>`;
  // 가로
  d+=hd(0,WALLW,-70,'아트월 1800');
  d+=ext(x0,top,x0,bot+150)+ext(x1,top,x1,bot+150);
  d+=hd(x0,x1,bot+130,'<tspan font-weight="700">로고 전체 폭 900</tspan>',false)+hd(0,x0,bot+130,r(x0),false)+hd(x1,WALLW,bot+130,r(WALLW-x1),false);
  const vx0=LX-A.x+V.x, lx0=LX-A.x+L.x;
  d+=hd(vx0,vx0+V.w,LY+V.y-45,'VIP 폭 '+r(V.w));
  d+=hd(lx0,lx0+L.w,LY+L.y+L.h+60,'LOUNGE 폭 '+r(L.w),false);
  // 세로 (오른쪽)
  const rx=WALLW+90;
  d+=ext(x1,top,rx+20,top)+ext(x1,bot,rx+20,bot);
  d+=vd(rx,0,top,'위에서 '+r(top))+vd(rx,top,bot,'로고 전체 높이 '+r(H0*S))+vd(rx,bot,WALLH,'바닥에서 '+r(WALLH-bot));
  // 세로 (왼쪽): 글자 높이
  const lx=-90, e=(y)=>ext(lx-20,y,x0,y);
  const ty0=LY+T.y, ty1=LY+T.y+T.h, vy0=LY+V.y, vy1=LY+V.y+V.h, ly0=LY+L.y, ly1=LY+L.y+L.h;
  d+=e(vy0)+e(vy1)+e(ly0)+e(ly1);
  d+=vd(lx,vy0,vy1,'VIP 글자 높이 '+r(Iv.h),true)+vd(lx,ly0,ly1,'LOUNGE 글자 높이 '+r(Lo.h),true);
  d+=vd(lx,ty1,vy0,'간격 '+r(vy0-ty1),true)+vd(lx,vy1,ly0,'간격 '+r(ly0-vy1),true);
  d+=`<text x="${lx-18}" y="${ty0+60}" text-anchor="end" font-size="${fs}" fill="${c}">TOMATOK 글자 높이 ${r(Lo.h)}</text>`;
  // VIP 가운데 높이
  const cy=LY+V.y+V.h/2;
  d+=ln(x1+20,cy,rx,cy,.5)+`<text x="${rx+18}" y="${cy+150}" font-size="${fs*.85}" fill="${c}">VIP 가운데 = 바닥에서 1600</text>`;
  d+=`<text x="${-740}" y="${WALLH+140}" font-size="${fs}" fill="${c}">TOMATOK VIP LOUNGE · 라인조명 · 로고 전체 폭 900 mm (V11을 ${ (S*100).toFixed(1) }%로 축소) · 라인 굵기 약 8 mm · 단위 mm</text>`;
  document.getElementById('dm').innerHTML=d;
  document.title=JSON.stringify({S,H:H0*S,top,bot:WALLH-bot,Vw:V.w,Vh:Iv.h,Lw:L.w,cap:Lo.h,g1:vy0-ty1,g2:ly0-vy1});
}
</script></body></html>'''
art=art.replace('<g id="TOMATOK">','<g id="artwork0"><g id="TOMATOK">',1)+'</g>'
open('line900.html','w').write(html.replace('ART',art).replace('__W0__',str(W0)).replace('__H0__',str(H0)))
