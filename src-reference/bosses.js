// Ironhollow boss sprites: drawn in code with the same pixel kit, palette roles and outline as the heroes.
// Palette roles: 1 outline · 2-5 main · 6-9 secondary · 10-13 accent glow · 14-17 detail · 18 rim · 19-20 crack/shadow · 21-24 extra ramp · 25 misc
// Rows: idle, move, w_<arch>/a_<arch> (telegraph / strike per attack type), stagger, death, plus flight rows for flyers.
const BOSS_SPRITES=(()=>{
const PI=Math.PI,A=[2,3,4,5],AD=[2,2,3,4],B2=[6,7,8,9],G=[10,11,12,13],D=[14,15,16,17],X=[21,22,23,24],CK=[19,19,20,20];
const jit=(i,k)=>((Math.sin(i*12.9898+k*78.233)*43758.5453)%1+1)%1; // deterministic noise
function mk(FW,FH){const K=SPRITE_BUILDERS.kit(FW,FH);return K}
function frame(K,q,hx,hy,S=1){const g=new Uint8Array(K.FW*K.FH),L=q.lean||0,cs=Math.cos(L),sn=Math.sin(L),ox=hx+(q.ox||0),oy=hy+(q.oy||0)+(q.cr||0);
 const P=(x,y)=>[ox+(x*cs-y*sn)*S,oy+(x*sn+y*cs)*S];
 const limb=(o,a,b,l1,l2,w1,w2,r)=>{l1*=S;l2*=S;w1*=S;w2*=S;const k=[o[0]+Math.sin(a)*l1,o[1]+Math.cos(a)*l1],a2=a+b,e=[k[0]+Math.sin(a2)*l2,k[1]+Math.cos(a2)*l2];K.seg(g,o[0],o[1],k[0],k[1],w1,r);K.seg(g,k[0],k[1],e[0],e[1],w2,r);return [k,e]};
 return {g,P,limb,ox,oy}}
// jagged crack polyline
function crack(K,g,pts,c,glow){for(let i=0;i<pts.length-1;i++){const [x0,y0]=pts[i],[x1,y1]=pts[i+1];K.seg(g,x0,y0,x1,y1,1.4,[c],false);if(glow!=null){const n=Math.ceil(Math.hypot(x1-x0,y1-y0));for(let s=0;s<n;s+=3)K.put(g,x0+(x1-x0)*s/n,y0+(y1-y0)*s/n,glow)}}}
// dissolve: knocks pixels out with a dithered falloff below a line (mist / crumble)
function dissolve(K,g,y0,y1,col){const {FW,FH}=K;for(let y=Math.max(0,y0|0);y<Math.min(FH,y1|0);y++){const f=(y-y0)/(y1-y0);for(let x=0;x<FW;x++){const i=y*FW+x;if(!g[i])continue;if(jit(x,y)<f*.85)g[i]=0;else if(col&&jit(y,x)<f*.7)g[i]=col}}}
function slab(K,g,a,b,w0,w1,r){const dx=b[0]-a[0],dy=b[1]-a[1],L=Math.hypot(dx,dy)||1,nx=-dy/L,ny=dx/L;K.poly(g,[[a[0]+nx*w0/2,a[1]+ny*w0/2],[b[0]+nx*w1/2,b[1]+ny*w1/2],[b[0]-nx*w1/2,b[1]-ny*w1/2],[a[0]-nx*w0/2,a[1]-ny*w0/2]],r)}
function ik(A,B,l1,l2,side){let dx=B[0]-A[0],dy=B[1]-A[1],d=Math.hypot(dx,dy)||1;const dm=Math.min(d,l1+l2-.5);const ux=dx/d,uy=dy/d,a=(l1*l1-l2*l2+dm*dm)/(2*dm),h=Math.sqrt(Math.max(0,l1*l1-a*a));return [A[0]+ux*a-uy*h*side,A[1]+uy*a+ux*h*side]}
// keyframe tweening: mixes numbers, arrays and pose objects so attack rows get in-between frames
const mixv=(a,b,t)=>{if(typeof a==='number'&&typeof b==='number')return a+(b-a)*t;if(Array.isArray(a)&&Array.isArray(b))return a.map((v,i)=>mixv(v,b[i]??v,t));if(a&&b&&typeof a==='object'&&typeof b==='object'){const o={};for(const k of new Set([...Object.keys(a),...Object.keys(b)]))o[k]=(k in a&&k in b)?mixv(a[k],b[k],t):(k in b?b[k]:a[k]);return o}return t<.5?a:b};
const tw=(ks,n)=>{const out=[];for(let i=0;i<n;i++){const u=i/(n-1)*(ks.length-1),j=Math.min(ks.length-2,Math.floor(u));out.push(mixv(ks[j],ks[j+1],u-j))}return out};
function bolt2(K,g,x0,y0,x1,y1,seed,hot){let x=x0,y=y0;const n=6;for(let s=1;s<=n;s++){const nx=x0+(x1-x0)*s/n+(jit(seed,s)-.5)*7,ny=y0+(y1-y0)*s/n+(jit(s,seed)-.5)*7;K.seg(g,x,y,nx,ny,hot?1.6:1,[hot&&s%2?13:12],false);x=nx;y=ny}}
function finishAll(K,rows,post){const out={},order=Object.keys(rows);for(const k of order)out[k]=rows[k].map(K.finish);post&&post(out);return {order,rows:out}}

// ======================= BRUTE skeleton (Warden, Colossus) =======================
function brute(cfg){const FW=160,FH=160,K=mk(FW,FH);
 function draw(q){if(q.p2)q=Object.assign({},q,{glow:(q.glow||0)+.55});const {g,P,limb}=frame(K,q,cfg.hx,cfg.hy),S=cfg.s;
  if(q.rubble){cfg.rubble(K,g,q);return g}
  const lim=(o,a,b,l1,l2,w0,w1,w2,r)=>{const k=[o[0]+Math.sin(a)*l1,o[1]+Math.cos(a)*l1],e=[k[0]+Math.sin(a+b)*l2,k[1]+Math.cos(a+b)*l2];slab(K,g,o,k,w0,w1,r);K.blob(g,k[0],k[1],w1*.55,w1*.5,r);slab(K,g,k,e,w1,w2,r);return [k,e]};
  const leg=(a,b,dx,r)=>{const [k,f]=lim(P(dx,0),a,-b,20*S,20*S,22*S,18*S,20*S,r);K.poly(g,[[f[0]-9*S,f[1]-5*S],[f[0]+15*S,f[1]-5*S],[f[0]+17*S,f[1]+3],[f[0]-10*S,f[1]+3]],r);return f};
  // back arm + leg
  leg(q.lB??-.2,q.kB??.4,-9,AD);
  const shB=P(-24*S,-46*S),[,hb]=lim(shB,q.aB??-.1,q.eB??.25,22*S,24*S,18*S,16*S,26*S,AD);cfg.fist(K,g,hb,q,true);
  cfg.torso(K,g,P,q);
  leg(q.lF??.25,q.kF??.45,8,A);
  const sh=P(26*S,-48*S);K.blob(g,sh[0],sh[1],16*S,13*S,A);cfg.head(K,g,P,q);
  const [,hf]=lim(sh,q.aF??.2,q.eF??.25,22*S,24*S,20*S,17*S,28*S,A);cfg.fist(K,g,hf,q,false);q.hand=hf;
  cfg.extra&&cfg.extra(K,g,P,q,hf);
  if(q.p2)for(let i=0;i<16;i++)K.put(g,...P(-40+jit(i,(q.fl||0)+3)*84,-100+jit((q.fl||0)+5,i)*90),i%3?12:13);
  return g}
 const b={p2:cfg.p2?1:0},p=o=>Object.assign({},b,o),R={};
 R.idle=[0,1,2,3,4,5].map(i=>{const s=Math.sin(i/6*PI*2);return draw(p({oy:Math.round(-s*2),lean:.03*s,aF:.15+.12*s,eF:.25+.1*s,aB:-.12-.1*s,eB:.25+.1*s,fl:i,glow:.35+.15*s}))});
 R.move=[0,1,2,3,4,5].map(i=>{const s=Math.sin(i/6*PI*2),c=Math.cos(i/6*PI*2);return draw(p({lean:.1+.05*c,oy:-Math.round(Math.abs(s)*4),lF:s*.75,kF:Math.max(0,-s)*1.1+.1,lB:-s*.75,kB:Math.max(0,s)*1.1+.1,aF:.1-s*.6,eF:.3+Math.max(0,s)*.4,aB:-.1+s*.6,eB:.3+Math.max(0,-s)*.4,fl:i,glow:.4}))});
 const T3=(ks,n)=>tw(ks.map(p),n||3).map(draw),I0={glow:.4};
 R.w_slam=T3([I0,{lean:-.06,aF:2.0,eF:.6,aB:2.0,eB:.6,glow:.6,cr:2},{lean:-.16,aF:2.95,eF:.2,aB:2.9,eB:.2,glow:.9,oy:-3}]);
 R.a_slam=T3([{lean:.34,cr:12,aF:1.1,eF:.7,aB:1.0,eB:.7,lF:.6,kF:.9,lB:-.3,kB:.6,glow:1},{lean:.24,cr:8,aF:.9,eF:.5,aB:.8,eB:.5,lF:.4,kF:.6,lB:-.3,kB:.4,glow:.6},{lean:.08,cr:3,aF:.4,eF:.3,aB:.3,glow:.45}]);
 R.w_swipe=T3([I0,{lean:-.08,aF:-.6,eF:.4,aB:.4,glow:.6},{lean:-.14,ox:-2,aF:-1.1,eF:.6,aB:.6,glow:.85}]);
 R.a_swipe=T3([{lean:.2,cr:3,aF:1.75,eF:-.1,aB:-.4,lF:.4,lB:-.3,glow:1},{lean:.14,cr:2,aF:2.3,eF:-.2,aB:-.5,lF:.4,lB:-.3,glow:.6},{lean:.05,aF:1.2,eF:.2,aB:-.2,glow:.45}]);
 R.w_charge=T3([I0,{lean:.3,cr:6,aF:-.7,eF:.6,aB:-.8,eB:.6,lF:.3,kF:.6,lB:-.4,kB:.4,glow:.7},{lean:.42,cr:9,aF:-1,eF:.7,aB:-1.1,eB:.7,lF:.5,kF:.9,lB:-.5,kB:.5,glow:.9}]);
 R.a_charge=[0,1,2].map(i=>{const s=Math.sin(i/3*PI*2);return draw(p({lean:.48,cr:6,aF:-.6-.3*s,eF:.5,aB:-.6+.3*s,lF:s*.8,kF:Math.max(0,-s)*.9+.2,lB:-s*.8,kB:Math.max(0,s)*.9+.2,glow:1,fl:i}))});
 R.w_cast=T3([I0,{lean:-.05,aF:1.4,eF:-.3,aB:1.4,eB:-.3,glow:.8},{lean:-.18,aF:2.7,eF:-.2,aB:2.6,eB:-.2,glow:1.15,oy:-2}]);
 R.a_cast=T3([{lean:.3,cr:12,aF:.7,eF:.4,aB:.6,eB:.4,lF:.5,kF:.9,lB:-.3,kB:.6,glow:1.2},{lean:.15,cr:5,aF:.5,eF:.3,aB:.4,glow:.8},{lean:.05,cr:2,aF:.3,aB:.2,glow:.5}]);
 R.w_leap=T3([I0,{lean:.25,cr:14,aF:-.6,eF:.6,aB:-.7,eB:.6,lF:.8,kF:1.5,lB:-.1,kB:1.4,glow:.8},{lean:.32,cr:18,aF:-.9,eF:.7,aB:-1,eB:.7,lF:1,kF:1.8,lB:.1,kB:1.7,glow:1}]);
 R.a_leap=[draw(p({lean:-.1,oy:-8,aF:2.8,eF:.2,aB:2.7,eB:.2,lF:.9,kF:1.4,lB:-.4,kB:1.2,glow:1})),R.a_slam[0],R.a_slam[1]];
 R.stagger=[draw(p({lean:-.3,ox:-4,cr:4,aF:-.3,eF:.9,aB:-.6,eB:.8,lF:.3,lB:-.4,glow:.2})),draw(p({lean:-.22,ox:-3,cr:6,aF:.2,eF:.9,aB:-.2,eB:.8,lF:.35,kF:.5,lB:-.35,kB:.5,glow:.35}))];
 R.death=[draw(p({lean:-.3,ox:-4,cr:6,aF:-.4,eF:.9,aB:-.7,glow:.4})),draw(p({lean:.35,cr:26,aF:.4,eF:.4,aB:.2,lF:1.4,kF:2.2,lB:.5,kB:2.4,glow:.2})),draw(p({rubble:1,n:0})),draw(p({rubble:1,n:1}))];
 const post=O=>{const sm=(k,a0,a1,r0,r1,cx,cy)=>K.smear(O[k][0],cx,cy,r0,r1,a0,a1,cfg.hi);sm('a_swipe',-1.2,.5,36,52,cfg.hx+18,cfg.hy-30);sm('a_slam',-2.2,.3,34,50,cfg.hx+12,cfg.hy-40);sm('a_cast',-1.9,.25,30,44,cfg.hx+16,cfg.hy-34)};
 const o=finishAll(K,R,post);return Object.assign(o,{FW,FH,PAL:cfg.PAL,ax:cfg.hx,ay:150,fx:cfg.fx,arch:cfg.arch})}

const warden=(p2)=>brute({p2,hx:74,hy:106,s:1,hi:13,fx:[1,.25,.3],
 PAL:['','#070508','#1a171c','#2c2830','#45404a','#68616c','#141a12','#223020','#34482c','#4e6a3c','#4a0810','#a01828','#ff3a4a','#ffb0a0','#3a3020','#6a5a3a','#c8b890','#f8f0d0','#8a7a96','#0a080c','#120e14','#6a2a08','#c86a10','#ffb030','#fff0a0','#2a2430'],
 arch:{slam:'slam',swipe:'swipe',charge:'charge',spikes:'cast',leap:'leap',orbs:'cast',ring:'cast'},
 torso:(K,g,P,q)=>{const gl=q.glow||0;
  K.poly(g,[P(-36,-54),P(-14,-68),P(18,-70),P(40,-54),P(36,-12),P(18,4),P(-24,4),P(-40,-24)],A);K.seg(g,...P(-30,-56),...P(30,-64),1,[5],false);
  // cathedral carvings: two lancet arches and a rose
  for(const ax of [-24,-12]){K.seg(g,...P(ax,-16),...P(ax,-34),1,[15],false);K.seg(g,...P(ax+7,-16),...P(ax+7,-34),1,[15],false);K.seg(g,...P(ax,-34),...P(ax+3.5,-40),1,[15],false);K.seg(g,...P(ax+7,-34),...P(ax+3.5,-40),1,[15],false)}
  K.seg(g,...P(-24,-15),...P(-5,-15),1,[14],false);
  // eclipse core: dark disc with a red corona
  const c=P(12,-30),r=7+gl*2.5;K.blob(g,c[0],c[1],r+2.5,r+2.5,[20,20,20,20],false);K.blob(g,c[0],c[1],r+1.4,r+1.4,gl>.8?[11,12,12,13]:[10,11,11,12],false);K.blob(g,c[0],c[1],r-1,r-1,[19,19,19,20],false);
  crack(K,g,[P(-28,-46),P(-18,-38),P(-20,-28),P(-8,-20),P(-6,-6)],19,gl>.6?11:10);crack(K,g,[P(26,-50),P(18,-40),P(22,-34),P(16,-26)],19,gl>.6?12:11);crack(K,g,[P(4,-2),P(10,-12),P(6,-20)],19,10);
  K.blob(g,...P(-26,-58),7,3,B2);K.blob(g,...P(8,-68),5,2.4,B2);K.blob(g,...P(-34,-30),2.4,5,B2);
  // candle stubs on the shoulder ledge, flames flicker by frame
  [[-32,-60],[-24,-64],[-16,-67]].forEach(([x,y],i)=>{const b=P(x,y);K.seg(g,b[0],b[1],b[0],b[1]-5-i%2,3,[15,16,16,17],false);const f=(q.fl||0)+i;K.put(g,b[0],b[1]-7-i%2,f%2?23:24);K.put(g,b[0],b[1]-8-i%2-(f%3===0?1:0),22)})},
 head:(K,g,P,q)=>{K.poly(g,[P(18,-76),P(36,-80),P(44,-70),P(42,-58),P(24,-56),P(16,-66)],A);K.seg(g,...P(18,-71),...P(44,-72),3.4,[2,3],false);K.seg(g,...P(30,-66),...P(43,-65),2,(q.glow||0)>.7?[12,13]:[11,12],false);K.seg(g,...P(24,-60),...P(40,-59),1,[19],false)},
 fist:(K,g,h,q,back)=>{K.poly(g,[[h[0]-11,h[1]-8],[h[0]+10,h[1]-10],[h[0]+13,h[1]+6],[h[0]+4,h[1]+12],[h[0]-10,h[1]+9]],back?AD:A);crack(K,g,[[h[0]-6,h[1]-5],[h[0]+1,h[1]],[h[0]-2,h[1]+6]],19,null);K.seg(g,h[0]-8,h[1]+1,h[0]+10,h[1]-1,1,[back?2:3],false)},
 rubble:(K,g,q)=>{const n=q.n;for(let i=0;i<18;i++){const x=34+jit(i,1)*92,r=7+jit(i,2)*11-(n?1:0),y=150-r*.6-jit(i,3)*(n?4:16);K.poly(g,[[x-r,y],[x-r*.4,y-r*.8],[x+r*.7,y-r*.6],[x+r,y+r*.2],[x,y+r*.5]],i%7===0?B2:A)}const c=[86,136];K.blob(g,c[0],c[1],7,6,[20,20,20,20],false);K.blob(g,c[0],c[1],5,4,n?[19,19,10,10]:[10,10,11,11],false)}});

const colossus=(p2)=>brute({p2,hx:76,hy:100,s:1.12,hi:13,fx:[1,.55,.15],
 PAL:['','#060404','#120c0c','#1e1414','#2e2020','#463030','#1a1616','#2a2424','#3c3434','#544a48','#6a1a04','#d04a0a','#ff9a2a','#ffe8a0','#1a1a24','#2a2a3a','#4a4a62','#8a8aa8','#a06048','#0a0606','#160c0a','#5a1404','#b83a08','#ff7a1a','#ffd060','#3a2a28'],
 arch:{slam:'slam',swipe:'swipe',charge:'charge',geyser:'cast',leap:'leap',fireballs:'cast',ring:'cast'},
 torso:(K,g,P,q)=>{const gl=q.glow||0,M=gl>.9?[11,12,13,13]:gl>.55?[10,11,12,12]:[10,10,11,11];
  // molten body first, then black plates leave glowing seams between them
  K.poly(g,[P(-36,-58),P(18,-66),P(40,-48),P(36,-10),P(18,6),P(-24,6),P(-40,-24)],M,false);
  [[P(-36,-58),P(-3,-65),P(-1,-39),P(-31,-33)],[P(1,-65),P(18,-67),P(39,-49),P(28,-37),P(2,-38)],[P(-39,-31),P(-4,-36),P(-3,-11),P(-24,5),P(-41,-21)],[P(-1,-35),P(30,-35),P(35,-11),P(17,5),P(0,-9)]].forEach((pp,i)=>K.poly(g,pp,i%2?A:[2,3,4,5]));
  // obsidian glints
  K.put(g,...P(-20,-54),17);K.put(g,...P(8,-58),16);K.put(g,...P(20,-30),16);
  const c=P(10,-26);if(gl>.7)K.blob(g,c[0],c[1],5,5,[12,12,13,13],false)},
 head:(K,g,P,q)=>{const gl=q.glow||0;K.poly(g,[P(24,-72),P(42,-74),P(48,-60),P(42,-48),P(26,-48),P(20,-60)],A);
  K.poly(g,[P(26,-72),P(20,-88),P(32,-74)],D);K.poly(g,[P(38,-74),P(46,-90),P(44,-70)],D);
  K.seg(g,...P(30,-62),...P(44,-61),2,gl>.7?[12,13]:[11,12],false);K.seg(g,...P(34,-53),...P(46,-53),2,gl>.7?[12,13]:[10,11],false)},
 fist:(K,g,h,q,back)=>{const gl=q.glow||0;K.blob(g,h[0],h[1],12,11,back?AD:A);K.seg(g,h[0]-8,h[1]-2,h[0]+6,h[1]+3,1.5,[gl>.6?12:11],false);
  // lava drips from the knuckles
  for(let i=0;i<3;i++){const x=h[0]-5+i*5,l=2+((i+(q.fl||0))%3)*2;K.seg(g,x,h[1]+9,x,h[1]+9+l,1.2,[12],false);K.put(g,x,h[1]+10+l,13)}},
 extra:(K,g,P,q)=>{if((q.glow||0)>.9)for(let i=0;i<6;i++)K.put(g,...P(-30+jit(i,q.fl||0)*60,-70-jit(i,5)*12),i%2?12:13)},
 rubble:(K,g,q)=>{const n=q.n;K.blob(g,82,146,40,9,[10,11,11,12],false);for(let i=0;i<14;i++){const x=40+jit(i,1)*84,r=6+jit(i,2)*9;K.blob(g,x,148-r*.6-jit(i,3)*(n?2:7),r,r*.7,A)}if(!n)for(let i=0;i<8;i++)K.put(g,50+jit(i,9)*60,138-jit(i,4)*14,12)}});

// ======================= PALE WRAITH =======================
const wraith=(P2)=>{const FW=160,FH=184,K=mk(FW,FH),hx=74,hy=104,SC=1.45;
 const PAL=['','#050808','#1a2422','#2a3a38','#465a56','#6a807a','#0a100f','#121c1a','#1c2a28','#28403c','#0a4a44','#1a9a8a','#7ff0e0','#e0fff8','#4a4a40','#8a8a7a','#c8c8b8','#f0f0e0','#7aa09a','#030505','#0a1212','#202428','#3a4048','#6a7480','#b0bac8','#2a4a46'];
 function draw(q){if(q.p2)q=Object.assign({},q,{glow:1,eyes:2});const {g,P,limb}=frame(K,q,hx,hy,SC),t=q.t||0;
  // scythe behind when wound back
  const scythe=()=>{const h=q.hand,a=q.sc??-1.9,dx=Math.cos(a),dy=Math.sin(a);K.seg(g,h[0]-dx*30,h[1]-dy*30,h[0]+dx*42,h[1]+dy*42,3,[21,22,22,23],false);
   const tp=[h[0]+dx*42,h[1]+dy*42],nx=-dy,ny=dx,bl=[];for(let i=0;i<=10;i++){const u=i/10,ang=a+PI/2+u*1.6;bl.push([tp[0]+Math.cos(ang)*(36*u)+nx*2,tp[1]+Math.sin(ang)*(36*u)+ny*2])}
   for(let i=0;i<10;i++){K.seg(g,bl[i][0],bl[i][1],bl[i+1][0],bl[i+1][1],6*(1-i/12),X)}for(let i=1;i<10;i+=2)K.put(g,bl[i][0],bl[i][1]+1,12);q.tipP=bl[10]};
  // shroud: wide at shoulders, tapering into a tail of mist
  const sway=Math.sin(t)*4,tail=q.tail??1;
  const pts=[P(-14,-50),P(16,-52),P(26,-30),P(24,-4),P(18,20)];for(let i=0;i<=8;i++){const u=i/8;pts.push(P(16-u*30+sway*u,26+u*20*tail+Math.sin(t+i)*2*(i%2?1:-1)))}pts.push(P(-22,6));pts.push(P(-24,-26));K.poly(g,pts,A);
  for(const [x0,x1] of [[-6,-14],[6,2],[14,12]])K.seg(g,...P(x0,-40),...P(x1+sway*.4,30*tail),1,[6],false);
  // back arm (bony)
  const shB=P(-10,-44);limb(shB,q.aB??.1,q.eB??.4,16,16,5,4,B2);
  // hood + hollow mask
  K.poly(g,[P(-10,-72),P(8,-78),P(22,-68),P(24,-52),P(18,-44),P(-10,-44),P(-14,-58)],B2);
  K.poly(g,[P(8,-66),P(22,-62),P(22,-48),P(12,-46),P(6,-54)],D);K.blob(g,...P(15,-58),3,3.6,[19,19,19,19],false);K.blob(g,...P(20.5,-57),2.2,3.2,[19,19,19,19],false);
  if(q.eyes!==0){K.put(g,...P(15,-58),12);K.put(g,...P(20,-57),q.eyes>1?13:12)}K.seg(g,...P(12,-50),...P(20,-50),1,[19],false);
  // front arm + scythe
  const sh=P(14,-42);const [,hf]=limb(sh,q.aF??.5,q.eF??-.6,16,16,6,5,B2);K.blob(g,hf[0],hf[1],2.6,2.6,D,false);q.hand=hf;if(q.sc!=null)scythe();
  if(q.glow)for(let i=0;i<10;i++)K.put(g,...P(-20+jit(i,q.fl||0)*44,-80+jit(i,7)*40),i%3?11:12);
  if(q.p2)for(let k=0;k<3;k++){const a=t*.8+k*2.1,c=P(Math.cos(a)*30,-40+Math.sin(a)*16);K.blob(g,c[0],c[1],3.4,4,[10,11,11,12],false);for(let f=0;f<4;f++)K.seg(g,c[0]-3+f*2,c[1]-3,c[0]-4+f*2.6,c[1]-9,1,[12],false)}
  // mist: lower body dissolves
  dissolve(K,g,hy+14,hy+62,0);for(let i=0;i<34;i++){const x=hx-34+jit(i,1+(q.fl||0))*66,y=hy+26+jit(i,2)*36;if(jit(i,3)<.6)K.put(g,x,y,jit(i,4)<.4?25:3)}
  if(q.sink!=null){const y0=170-q.sink*130;for(let y=Math.max(0,y0|0);y<FH;y++)for(let x=0;x<FW;x++)g[y*FW+x]=0;for(let i=0;i<30;i++)K.put(g,hx-30+jit(i,9)*60,y0-jit(i,8)*6,jit(i,5)<.5?12:11)}
  return g}
 const b={sc:-1.9,p2:P2?1:0},p=o=>Object.assign({},b,o),R={};
 R.idle=[0,1,2,3,4,5].map(i=>{const ph=i/6*PI*2,s=Math.sin(ph);return draw(p({t:ph,oy:Math.round(s*4),lean:.04*s,aF:.5+.18*s,eF:-.6-.15*s,sc:-1.9+.15*s,aB:.1-.25*s,eB:.4+.2*s,fl:i}))});
 R.move=[0,1,2,3,4,5].map(i=>{const ph=i/6*PI*2,s=Math.sin(ph);return draw(p({t:ph*1.5,lean:.22+.05*s,oy:Math.round(s*3),aF:.3+.25*s,eF:-.4,sc:-2.2+.2*s,aB:-.3-.3*s,eB:.5,tail:1.3+.15*Math.cos(ph),fl:i}))});
 const T3=(ks,n)=>tw(ks.map(p),n||3).map(draw),I0={t:.5};
 R.w_swipe=T3([I0,{lean:-.12,aF:2.4,eF:.2,sc:-.6,aB:.8,t:1},{lean:-.2,aF:3.0,eF:.1,sc:-.2,aB:1,t:2,eyes:2}]);
 R.a_swipe=T3([{lean:.3,aF:1.3,eF:-.2,sc:-3.6,aB:-.3,t:3,eyes:2},{lean:.22,aF:.8,eF:-.4,sc:-4.1,aB:-.2,t:4},{lean:.08,aF:.5,eF:-.5,sc:-2.6,t:5}]);
 R.w_charge=T3([I0,{lean:.35,aF:-.3,eF:.2,sc:-2.9,tail:1.3,t:1},{lean:.5,aF:-.5,eF:.2,sc:-3.0,tail:1.5,t:2,eyes:2}]);
 R.a_charge=[0,1,2].map(i=>draw(p({lean:.72,ox:6,aF:1.4,eF:0,sc:-1.6,tail:1.6+.15*Math.sin(i*2.1),t:3+i*1.4,eyes:2})));
 R.w_cast=T3([I0,{lean:-.06,aF:2.2,eF:-.3,aB:2.2,sc:-2.0,glow:1,t:1},{lean:-.14,aF:2.8,eF:-.2,aB:2.8,sc:-2.1,glow:1,eyes:2,t:2,fl:1}]);
 R.a_cast=T3([{lean:.2,aF:1.5,eF:-.1,aB:1.5,sc:-2.4,glow:1,eyes:2,t:3,fl:2},{lean:.1,aF:1,eF:-.3,aB:.8,sc:-2.3,t:4},{lean:.04,aF:.6,eF:-.5,aB:.3,sc:-2,t:5}]);
 R.w_sink=[draw(p({sink:.12,lean:.1,aF:1.5,aB:1.5,t:1})),draw(p({sink:.5,lean:.15,aF:2.4,aB:2.4,t:2}))];
 R.emerge=[draw(p({sink:.7,lean:-.1,aF:2.6,aB:2.6,eyes:2,t:1})),draw(p({sink:.35,lean:-.18,aF:2.8,aB:2.8,eyes:2,t:2,glow:1})),draw(p({lean:-.1,aF:2.2,aB:2,eyes:2,t:3}))];
 R.stagger=[draw(p({lean:-.35,ox:-5,aF:-.4,eF:.6,aB:-.6,sc:-1.2,t:1,eyes:0})),draw(p({lean:-.25,ox:-3,aF:-.2,eF:.5,aB:-.4,sc:-1.3,t:2}))];
 R.death=[0,1,2,3].map(i=>{const g=draw(p({lean:-.3+i*.1,ox:-3,aF:-.3,sc:-1.3,t:i,eyes:i<2?1:0,oy:i*6}));dissolve(K,g,150-i*40-30,150,0);return g});
 const post=O=>{const sm=(k,a0,a1,r0,r1,cx,cy)=>K.smear(O[k][0],cx,cy,r0,r1,a0,a1,13);sm('a_swipe',-2.3,.6,42,70,hx+6,hy-58)};
 const o=finishAll(K,R,post);return Object.assign(o,{FW,FH,PAL,ax:hx,ay:170,fx:[.5,1,.9],arch:{swipe:'swipe',burrow:'sink',dash:'charge',hands:'cast',souls:'cast',blink:'cast',ring:'cast',summon:'cast'}})};

// ======================= ASHEN BEAST =======================
// hunched skull-faced horror: a mane of ashen quills, a hanging ribbed jaw, long root-like arms and legs
const beast=(P2)=>{const FW=224,FH=208,K=mk(FW,FH),hx=116,hy=200;
 const PAL=['','#050407','#100e15','#1c1924','#2c2838','#46405a','#140f16','#241b26','#3a2c3a','#56425a','#3a2a10','#a86a20','#ffe8a0','#fffff0','#4e4a4c','#848084','#bcb8b8','#eeeae6','#7a6a8a','#030204','#0a070c','#1e0608','#3e0c12','#6a1a20','#9a3a3a','#2a2232'];
 const MN=[2,3,4,5],SN=[6,7,8,9],BO=[14,15,16,17],JW=[21,22,23,24];
 function draw(q){if(q.p2)q=Object.assign({},q,{mane:(q.mane||0)+.3,glow:(q.glow||0)+.4,jaw:(q.jaw||0)+4});const {g,P}=frame(K,q,hx,hy),t=q.t||0,gl=q.glow||0,ma=q.mane||0,air=q.air||0;
  // far arm
  const shB=P(4,-104);{const el=ik(shB,P(q.bx??20,q.by??-40),34,36,-1);slab(K,g,shB,el,6,4,SN);slab(K,g,el,P(q.bx??20,q.by??-40),4,3,SN)}
  // legs: thin and root-like, knees bend from IK so feet stay planted
  const st=q.fl||0,fc=q.fc||0,lu=q.lift||0;
  const legT=(sg,dx)=>air?P(dx-14,-28):[hx+dx+sg*st*16,hy-2-lu*Math.max(0,sg*fc)];
  const leg=(hip,ft,far)=>{const kn=ik(hip,ft,34,34,-1);const r=far?[6,6,7,7]:SN;slab(K,g,hip,kn,9,6,r);K.blob(g,kn[0],kn[1],3.4,3.4,r);slab(K,g,kn,ft,6,4,r);for(let i=0;i<3;i++)K.seg(g,ft[0],ft[1],ft[0]+6+i*5,ft[1]+1-(i===1?1:0),1.6,r,false);K.put(g,ft[0]-4,ft[1],r[1])};
  leg(P(-6,-62),legT(-1,-8),true);
  // ashen mane: long quills fanning back and down off the skull and spine (far layer)
  const roots=[];for(let i=0;i<34;i++){const u=i/33;roots.push([P(26-u*46,-130+u*72),u])}
  const quill=(rt,u,i,lay)=>{const ang=PI+.35+u*.9-ma*.55+Math.sin(t*1.3+i*.7)*.08*(1+ma),L=(48+u*70+jit(i,lay)*18)*(1+ma*.25),w=8-u*2+lay;const tp=[rt[0]+Math.cos(ang)*L,rt[1]+Math.sin(ang)*L];
   const mid=[rt[0]+Math.cos(ang+.12)*L*.5,rt[1]+Math.sin(ang+.12)*L*.5];slab(K,g,rt,mid,w,w*.7,lay?MN:[2,2,3,3]);slab(K,g,mid,tp,w*.7,1,lay?MN:[2,2,3,3])};
  roots.forEach(([rt,u],i)=>{if(i%2)quill(rt,u,i,0)});
  // body: thin sinew under the mane
  K.poly(g,[P(-10,-56),P(8,-58),P(22,-96),P(14,-114),P(-6,-104)],SN);
  leg(P(4,-60),legT(1,6),false);
  roots.forEach(([rt,u],i)=>{if(!(i%2))quill(rt,u,i,1)});
  // crown quills bristle upward
  for(let i=0;i<7;i++){const rt=P(20-i*3,-136+i*2),ang=-PI/2-.5-i*.12-ma*.25+Math.sin(t+i)*.06,L=18+jit(i,2)*12+ma*10;slab(K,g,rt,[rt[0]+Math.cos(ang)*L,rt[1]+Math.sin(ang)*L],5,1,MN)}
  // skull head with one burning eye and a long hanging ribbed jaw
  const hd=P(30+(q.hx||0),-124+(q.hy||0)),ha=q.ha||0,c=Math.cos(ha),sn=Math.sin(ha),H=(x,y)=>[hd[0]+(x*c-y*sn)*1.3,hd[1]+(x*sn+y*c)*1.3],jw=q.jaw||0;
  const jl=26+jw*1.6;if(q.p2){K.poly(g,[H(0,6),H(8,6),H(10,6+jl*.9),H(2,6+jl)],[11,12,12,13],false);K.poly(g,[H(-8,6),H(2,6),H(-2+(-jw*.4),6+jl),H(-10-jw*.3,6+jl*.8)],JW);K.poly(g,[H(6,6),H(16,6),H(18+jw*.4,6+jl*.85),H(10+jw*.3,6+jl)],JW)}else K.poly(g,[H(-4,6),H(12,6),H(12+jw*.2,6+jl*.7),H(9,6+jl),H(0,6+jl*.95),H(-5,6+jl*.6)],JW);
  for(let x=-3;x<=10;x+=2)K.seg(g,...H(x,8),...H(x+jw*.1,4+jl*.9),1,[x%4?14:20],false);
  for(let i=0;i<3;i++){const d=H(1+i*4,8+jl+((Math.round(t*4)+i)%4)*2);K.put(g,d[0],d[1],23);K.put(g,d[0],d[1]+1,22)}
  K.poly(g,[H(-14,-10),H(-6,-18),H(8,-18),H(16,-10),H(16,2),H(12,8),H(-6,8),H(-14,0)],[14,15,15,16]);K.seg(g,...H(-10,-12),...H(10,-16),1.4,[16,17],false);
  K.blob(g,...H(-3,-4),4,4.6,[19,19,20,20],false);K.blob(g,...H(9,-4),3.6,4.2,[19,19,20,20],false);K.poly(g,[H(3,2),H(5,2),H(4,-1)],[19],false);
  K.put(g,...H(9,-4),13);K.put(g,...H(10,-4),12);K.put(g,...H(9,-3),12);if(gl>.7){K.put(g,...H(13,-4),12);K.put(g,...H(16,-4),11)}
  K.seg(g,...H(-8,-14),...H(-2,-8),1,[15],false);K.seg(g,...H(2,-17),...H(0,-12),1,[15],false);
  // long sinewy arm with claw fingers
  const sh=P(18,-102),hand=P(q.ax??44,q.ay??-50),el=ik(sh,hand,36,38,1);slab(K,g,sh,el,8,5,SN);K.blob(g,el[0],el[1],3,3,SN);slab(K,g,el,hand,5,4,SN);
  const fa=Math.atan2(hand[1]-el[1],hand[0]-el[0]);for(let i=0;i<4;i++){const a2=fa-.5+i*.3+(q.curl||0)*.4,L1=12+(i===1||i===2?4:0),m=[hand[0]+Math.cos(a2)*L1*.6,hand[1]+Math.sin(a2)*L1*.6],tp=[m[0]+Math.cos(a2+.5+(q.curl||0))*L1*.5,m[1]+Math.sin(a2+.5+(q.curl||0))*L1*.5];K.seg(g,hand[0],hand[1],m[0],m[1],2,SN,false);K.seg(g,m[0],m[1],tp[0],tp[1],1.4,[16,17],false)}
  // drifting ash
  for(let i=0;i<10;i++){const x=hx-80+jit(i,Math.round(t*3)+3)*130,y=20+jit(Math.round(t*3)+9,i)*150;K.put(g,x,y,i%3?4:25)}
  return g}
 const b={p2:P2?1:0},p=o=>Object.assign({},b,o),R={},T3=(ks,n)=>tw(ks.map(p),n||3).map(draw);
 R.idle=[0,1,2,3,4,5].map(i=>{const ph=i/6*PI*2,s=Math.sin(ph);return draw(p({t:ph,oy:Math.round(-s*2),hy:Math.round(s*2),ha:.05*s,jaw:1+s,ax:44+s*4,ay:-50+s*4,bx:18-s*3,by:-40,mane:.05+.08*s,glow:.5+.3*s}))});
 R.move=[0,1,2,3,4,5].map(i=>{const ph=i/6*PI*2,s=Math.sin(ph),c=Math.cos(ph);return draw(p({t:ph*1.4,fl:s,fc:c,lift:10,lean:.1+.03*c,oy:-Math.round(Math.abs(s)*3),hy:Math.round(c*3),ax:48+s*14,ay:-48-Math.abs(c)*6,bx:16-s*12,by:-44,mane:.1,glow:.5}))});
 R.w_swipe=T3([{t:.3,ax:44,ay:-50},{lean:-.08,ax:30,ay:-120,hy:-4,ha:-.15,jaw:4,mane:.4,glow:.8,t:.6},{lean:-.14,ax:14,ay:-148,hy:-8,ha:-.25,jaw:8,mane:.7,glow:1,curl:.3,t:.9}]);
 R.a_swipe=T3([{lean:.18,ax:74,ay:-34,hy:4,ha:.2,jaw:10,mane:.5,glow:1.1,t:1.2},{lean:.14,ax:62,ay:-14,hy:3,ha:.15,jaw:6,mane:.3,glow:.8,curl:.5,t:1.5},{lean:.06,ax:50,ay:-30,jaw:3,mane:.15,glow:.6,t:1.8}]);
 R.w_leap=T3([{t:.3},{lean:.08,cr:8,ax:24,ay:-24,bx:4,by:-22,mane:.3,glow:.8,t:.6},{lean:.14,cr:16,ax:10,ay:-20,bx:-4,by:-18,mane:.6,glow:1,jaw:4,t:.9}]);
 R.a_leap=T3([{air:1,lean:.4,oy:-20,ax:80,ay:-90,bx:70,by:-80,jaw:12,mane:1,glow:1.2,curl:.6,t:1.2},{lean:.3,cr:10,ax:70,ay:-10,bx:56,by:-10,jaw:8,mane:.6,glow:1,t:1.5},{lean:.12,cr:4,ax:52,ay:-24,jaw:4,mane:.3,glow:.7,t:1.8}]);
 R.w_charge=T3([{t:.3},{lean:.2,cr:6,ax:20,ay:-40,bx:6,by:-36,mane:.4,glow:.8,t:.6},{lean:.3,cr:10,ax:6,ay:-36,bx:-6,by:-30,mane:.7,glow:1,t:.9}]);
 R.a_charge=[0,1,2].map(i=>{const s=Math.sin(i/3*PI*2),c=Math.cos(i/3*PI*2);return draw(p({lean:.42,cr:4,fl:s,fc:c,lift:14,ax:84,ay:-54,bx:70,by:-50,jaw:8,mane:.9,glow:1.1,curl:.4,t:i*2}))});
 R.w_howl=T3([{t:.3},{lean:-.06,hy:-8,ha:-.4,jaw:6,mane:.6,ax:40,ay:-70,glow:.9,t:.6},{lean:-.14,hy:-14,ha:-.75,jaw:12,mane:1,ax:34,ay:-96,glow:1.1,t:.9}]);
 R.a_howl=T3([{lean:-.2,hy:-18,ha:-.95,jaw:18,mane:1.4,ax:30,ay:-110,bx:0,by:-110,glow:1.3,t:1.2},{lean:-.14,hy:-12,ha:-.7,jaw:14,mane:1.1,ax:36,ay:-90,glow:1.1,t:1.5},{lean:-.05,hy:-4,ha:-.2,jaw:6,mane:.5,glow:.8,t:1.8}]);
 R.stagger=[draw(p({lean:-.22,ox:-6,cr:8,hy:8,ha:.4,jaw:6,ax:30,ay:-20,bx:-4,by:-24,mane:-.2,glow:.25,t:1})),draw(p({lean:-.16,ox:-4,cr:10,hy:10,ha:.5,jaw:4,ax:34,ay:-16,bx:0,by:-20,mane:-.25,glow:.3,t:2}))];
 R.death=[draw(p({lean:-.2,ox:-5,cr:10,hy:8,ha:.4,jaw:8,ax:30,ay:-14,mane:-.2,glow:.4,t:1})),draw(p({lean:.35,cr:30,hy:20,ha:.8,jaw:6,ax:60,ay:-4,bx:40,by:-4,mane:-.3,glow:.2,t:2})),draw(p({lean:.8,cr:50,hy:24,ha:1,jaw:4,ax:70,ay:0,bx:50,by:0,mane:-.4,glow:0,t:3})),null];
 R.death[3]=(()=>{const g=draw(p({lean:.95,cr:58,hy:26,ha:1.1,jaw:3,ax:72,ay:0,bx:52,by:0,mane:-.4,glow:0,t:4}));dissolve(K,g,40,208,25);return g})();
 const post=O=>{K.smear(O.a_swipe[0],hx+24,hy-80,34,60,-1.8,.6,13)};
 const o=finishAll(K,R,post);return Object.assign(o,{FW,FH,PAL,ax:hx,ay:hy,fx:[1,.7,.4],arch:{swipe:'swipe',leap:'leap',dash:'charge',howl:'howl'}})};

// ======================= wings (shared by Seraph and Wyrm) =======================
// root, open angle (radians, 0 = straight back/out), span, fold 0..1
function wing(K,g,root,ang,span,fold,pal,kind,col2,lightning){const n=kind==='feather'?7:5,tips=[];
 for(let i=0;i<n;i++){const u=i/(n-1),a=ang+(u-.4)*((kind==='feather'?.5:1.6)-fold*(kind==='feather'?.3:1.1)),L=span*(kind==='feather'?(.55+.45*Math.sin(u*PI*.9+.25)):(.5+.5*Math.sin(u*PI*.85+.2)))*(1-fold*.45);tips.push([root[0]-Math.cos(a)*L,root[1]-Math.sin(a)*L])}
 if(kind==='feather'){const pts=[root];for(let i=0;i<n;i++){const t=tips[i];pts.push(t);if(i<n-1){const nt=tips[i+1],m=[(t[0]+nt[0])/2,(t[1]+nt[1])/2];pts.push([m[0]+(root[0]-m[0])*.07,m[1]+(root[1]-m[1])*.07])}}
  pts.push([root[0]+(tips[n-1][0]-root[0])*.5,root[1]+(tips[n-1][1]-root[1])*.5+2]);K.poly(g,pts,pal);
  for(let i=1;i<n;i++){const t=tips[i];K.seg(g,root[0]+(t[0]-root[0])*.45,root[1]+(t[1]-root[1])*.45,t[0]+(root[0]-t[0])*.04,t[1]+(root[1]-t[1])*.04,1,[pal[0]],false)}
  const cv=[root];for(let i=0;i<n;i++){const t=tips[i];cv.push([root[0]+(t[0]-root[0])*.42,root[1]+(t[1]-root[1])*.42])}K.poly(g,cv,col2);
  K.seg(g,root[0],root[1],tips[0][0],tips[0][1],2.6,[3,4,5,5],false)}
 else{const pts=[root];for(let i=0;i<n;i++){pts.push(tips[i]);if(i<n-1){const m=[(tips[i][0]+tips[i+1][0])/2,(tips[i][1]+tips[i+1][1])/2];pts.push([m[0]+(root[0]-m[0])*.22,m[1]+(root[1]-m[1])*.22])}}K.poly(g,pts,pal);
  for(let i=0;i<n;i++)K.seg(g,root[0],root[1],tips[i][0],tips[i][1],i===0?3:1.6,[14,15,16,16],false);
  if(lightning)for(let i=0;i<n;i++){let x=root[0],y=root[1];const t=tips[i];for(let s=1;s<=6;s++){const nx=root[0]+(t[0]-root[0])*s/6+(jit(i,s+lightning)-.5)*4,ny=root[1]+(t[1]-root[1])*s/6+(jit(s,i+lightning)-.5)*4;K.seg(g,x,y,nx,ny,1,[s%2?12:13],false);x=nx;y=ny}}}
 return tips}

// ======================= CRIMSON SERAPH =======================
// dark-armoured knight-angel: six crimson wings with white inner feathers and gold sparks, halo, trailing tabard ribbons
const seraph=(P2)=>{const FW=248,FH=236,K=mk(FW,FH),hx=124,hy=166;
 const PAL=['','#060304','#15121a','#252130','#3a3546','#585266','#3a080a','#7a1210','#c4261a','#ff5a32','#6a3a10','#b07820','#f0c040','#fff2b8','#6a6262','#a89e9a','#ddd4cc','#fbf7f0','#a0809a','#050205','#0c080c','#3a0608','#7a1010','#b81e18','#e04a2c','#ffb050'];
 const RED=[6,7,8,9],GD=[10,11,12,13],WH=[14,15,16,17],AR2=[2,3,4,5],RC=[21,22,23,24];
 function wing(g,root,a,L,w,fold,seed,sp){const dx=Math.cos(a),dy=Math.sin(a);let nx=-dy,ny=dx;if(ny<0||(Math.abs(ny)<.25&&nx*dx>0)){nx=-nx;ny=-ny}
  L*=1-fold*.2;w*=1-fold*.65;const P=(u,o)=>[root[0]+dx*L*u+nx*o,root[1]+dy*L*u+ny*o];
  const lead=[],trail=[];for(let i=0;i<=12;i++){const u=i/12;lead.push(P(u,-w*.12*Math.sin(PI*u)))}
  // deep feather notches along the trailing edge
  for(let i=12;i>=0;i--){const u=i/12,base=w*Math.pow(1-u*.92,.6)*(.6+.4*Math.sin(PI*Math.min(1,u*1.5)));trail.push(P(u+(i%2?.03:-.01),base*(i%2?1:.7)))}
  K.poly(g,[...lead,...trail],RED);
  // white inner band along the leading side
  const band=[];for(let i=1;i<=9;i++)band.push(P(i/12,w*.06));for(let i=9;i>=1;i--){const u=i/12;band.push(P(u,w*Math.pow(1-u,.6)*.42))}K.poly(g,band,WH,false);
  // feather shafts
  for(let i=1;i<12;i++){const u=i/12,o=w*Math.pow(1-u*.92,.6)*(.6+.4*Math.sin(PI*Math.min(1,u*1.5)));K.seg(g,...P(u*.92,o*.35),...P(u+.02,o*.95),1,[i%2?6:7],false)}
  for(let i=0;i<12;i++)K.seg(g,...lead[i],...lead[i+1],1.6,[11,12],false);
  for(let i=0;i<(sp||5);i++){const u=jit(seed,i),o=jit(i,seed)*w*.8;K.put(g,...P(u,o),jit(i+3,seed)<.4?13:12)}}
 function draw(q){const {g,P,limb}=frame(K,q,hx,hy),t=q.t||0,gl=q.glow||0,W=q.wings||[0,0,0],fold=q.fold||0,ws=q.ws||1;
  // six wings: three per side, mirrored; the spear pose folds both sides back
  const base=(q.wb||[PI+1.15,PI+.6,PI+.06]).concat([PI-.42]),len=[96,90,76,66],wid=[46,42,34,30];
  for(let k=q.p2?3:2;k>=0;k--){const aL=base[k]+(W[k]??W[2]*.8),aR=q.spear?aL+.18:PI-aL;
   wing(g,P(-6,-60+k*7),aL,len[k]*ws,wid[k],fold,k*13+Math.round(t*3),q.sp);wing(g,P(6,-60+k*7),aR,len[k]*ws*(q.spear?.9:1),wid[k],fold,k*17+Math.round(t*3)+5,q.sp)}
  // trailing tabard: white centre, crimson panels, gold trim, long ribbons in place of legs
  const sw=Math.sin(t)*3,rb=q.rib??1,ln=q.lean||0;
  K.poly(g,[P(-12,-20),P(12,-20),P(18+sw,20),P(4,28),P(-6,30),P(-16+sw,22)],WH);
  K.poly(g,[P(-12,-20),P(-6,-20),P(-10+sw,26),P(-17+sw,20)],RC,false);K.poly(g,[P(6,-20),P(12,-20),P(18+sw,18),P(11+sw,24)],RC,false);
  K.seg(g,...P(0,-18),...P(2+sw*.5,24),1.4,[11,12],false);
  for(let k=0;k<6;k++){const x0=-14+k*5.6,a0=P(x0,18);let pr=a0;const red=k%2===1;for(let i=1;i<=8;i++){const u=i/8,pt=P(x0-u*(8+k*2)*rb-ln*u*30,18+u*(40+(k%3)*12)*rb*(1-.5*Math.min(1,Math.abs(ln)))+Math.sin(t*1.5+k*1.1+u*4)*4*u);K.seg(g,pr[0],pr[1],pt[0],pt[1],(5-u*3.2),red?RC:WH);if(i%3===0)K.put(g,pt[0],pt[1],red?12:11);pr=pt}}
  // armour: breastplate, faulds, gold trim
  K.poly(g,[P(-15,-60),P(15,-60),P(13,-36),P(9,-20),P(-9,-20),P(-13,-36)],AR2);
  K.seg(g,...P(0,-58),...P(0,-22),1.4,[11,12],false);K.seg(g,...P(-13,-60),...P(13,-60),1.6,[11,12],false);K.seg(g,...P(-10,-22),...P(10,-22),2.2,[10,11,12],false);
  for(let i=-1;i<=1;i++)K.put(g,...P(i*6,-22),13);K.seg(g,...P(-9,-46),...P(9,-46),1,[3],false);
  // helm with visor slit, gold cross line and swept crest
  K.poly(g,[P(-2,-80),P(-14,-94),P(4,-82)],AR2);
  K.poly(g,[P(-7,-82),P(7,-82),P(8,-68),P(5,-62),P(-5,-62),P(-8,-68)],AR2);K.seg(g,...P(-5,-73),...P(7,-73),1.6,[19],false);K.seg(g,...P(1,-82),...P(1,-63),1,[11,12],false);K.seg(g,...P(-7,-82),...P(7,-82),1,[11],false);
  // halo
  if(q.p2){const hc2=P(0,-100);for(let i=0;i<14;i++){const a=i/14*PI*2,x=hc2[0]+Math.cos(a)*16,y=hc2[1]+Math.sin(a)*4-2-jit(i,Math.round(t*5))*7;K.seg(g,x,y+3,x,y,1.2,[i%2?12:25],false);K.put(g,x,y-1,13)}}
  const hc=P(0,-100),hr=14+gl*1.5+(q.p2?2:0);for(let i=0;i<48;i++){const a=i/48*PI*2,x=hc[0]+Math.cos(a)*hr,y=hc[1]+Math.sin(a)*hr*.26;K.put(g,x,y,Math.sin(a)>0?12:13);if(gl>.8&&i%6===0)K.put(g,x,y-2,13)}
  // pauldrons
  for(const sd of [-1,1]){const c=P(sd*16,-58);K.blob(g,c[0],c[1],8,5.4,AR2);K.blob(g,c[0]+sd,c[1]+4,7,4.4,AR2);K.seg(g,c[0]-7,c[1]-3,c[0]+7,c[1]-4,1,[11],false)}
  // sword arm (screen left) and open hand (screen right)
  const [,hs]=limb(P(-16,-55),q.aB??-.25,q.eB??.25,14,14,6,5,AR2);K.blob(g,hs[0],hs[1],3.2,3.2,AR2);
  {const a=q.sw??PI/2+.08,dx=Math.cos(a),dy=Math.sin(a),px=-dy,py=dx,h=hs;K.seg(g,h[0]-dx*6,h[1]-dy*6,h[0]+dx*2,h[1]+dy*2,2.6,GD,false);K.blob(g,h[0]-dx*7,h[1]-dy*7,2,2,GD,false);
   K.seg(g,h[0]+dx*2-px*7,h[1]+dy*2-py*7,h[0]+dx*2+px*7,h[1]+dy*2+py*7,2.2,GD,false);K.put(g,h[0]+dx*3,h[1]+dy*3,23);
   K.seg(g,h[0]+dx*4,h[1]+dy*4,h[0]+dx*46,h[1]+dy*46,3.6,WH);K.seg(g,h[0]+dx*5,h[1]+dy*5,h[0]+dx*44,h[1]+dy*44,1,[12,13],false);K.seg(g,h[0]+dx*46,h[1]+dy*46,h[0]+dx*51,h[1]+dy*51,1.6,WH,false);q.tip=[h[0]+dx*50,h[1]+dy*50]}
  const [,hf]=limb(P(16,-55),q.aF??.9,q.eF??-.3,14,13,6,5,AR2);K.blob(g,hf[0],hf[1],3,2.6,AR2);for(let i=0;i<3;i++)K.put(g,hf[0]+3+i,hf[1]-1+i,4);K.put(g,hf[0]-1,hf[1]-2,11);
  // embers drifting off the wings
  for(let i=0;i<(q.emb??8);i++){const x=jit(i,Math.round(t*4)+1)*FW,y=20+jit(Math.round(t*4)+2,i)*140;if(Math.abs(x-hx)>18)K.put(g,x,y,i%3?12:25)}
  if(q.shed)for(let i=0;i<q.shed;i++){const x=hx-80+jit(i,q.fl||1)*70,y=30+jit(i,3+(q.fl||0))*100;K.seg(g,x,y,x+3,y-1,1.4,[i%3?8:16],false)}
  if(q.ring){const n=16;for(let i=0;i<n;i++){const a=i/n*PI*2,x=hx+Math.cos(a)*q.ring*44,y=hy+48+Math.sin(a)*q.ring*9;K.seg(g,x,y,x+Math.cos(a)*3,y+1,1.4,[i%3?8:16],false)}}
  return g}
 const b={p2:P2?1:0},p=o=>Object.assign({},b,o),R={},T3=(ks,n)=>tw(ks.map(p),n||3).map(draw);
 const wv=(i,amp,n)=>[0,1,2].map(k=>Math.sin(i/n*PI*2+k*1.3)*amp);
 R.idle=[0,1,2,3,4,5].map(i=>{const s=Math.sin(i/6*PI*2);return draw(p({t:i*PI/3,oy:Math.round(s*3)-2,wings:wv(i,.2,6),aF:.9+.1*s,eF:-.3,aB:-.25-.05*s,glow:.5+.2*s}))});
 R.move=[0,1,2,3,4,5].map(i=>{const s=Math.sin(i/6*PI*2);return draw(p({t:i*PI/3*1.5,lean:.14,oy:Math.round(s*3)-2,wings:wv(i,.3,6),rib:1.3,aF:.6+.15*s,aB:-.1,sw:PI/2-.2,glow:.5}))});
 R.w_swipe=T3([{aB:-.25,sw:PI/2+.08,t:.2},{lean:-.06,aB:1.6,eB:.6,sw:-PI/2-.2,wings:[.1,.08,.05],glow:.8,t:.5},{lean:-.12,aB:2.8,eB:.2,sw:-PI/2-.7,wings:[.18,.14,.1],glow:1,t:.8}]);
 R.a_swipe=T3([{lean:.16,aB:1.3,eB:-.2,sw:.25,wings:[-.14,-.1,-.08],rib:1.3,glow:1.1,t:1.1},{lean:.12,aB:.7,eB:0,sw:.9,wings:[-.08,-.06,-.04],glow:.8,t:1.4},{lean:.04,aB:.1,eB:.2,sw:PI/2-.2,glow:.6,t:1.7}]);
 R.w_charge=T3([{t:.2},{lean:.2,aB:.6,eB:.6,sw:2.6,wings:[.2,.16,.12],glow:.8,t:.5},{lean:.34,aB:-.5,eB:.8,sw:2.8,wings:[.28,.22,.18],glow:1,t:.8}]);
 R.a_charge=[0,1,2].map(i=>draw(p({lean:.65,ox:8,aB:1.5,eB:0,sw:-.02,wb:[PI+.34,PI+.2,PI+.08],spear:1,fold:.5,rib:1.7,glow:1,t:i*2,emb:12})));
 R.w_cast=T3([{t:.2},{lean:-.05,aB:-1.3,eB:-.2,aF:1.8,eF:-.4,sw:PI*.75,wings:[.2,.16,.12],glow:1.2,t:.5},{lean:-.1,aB:-2.4,eB:-.1,aF:2.6,eF:-.2,sw:-PI*.8,wings:[.32,.26,.2],glow:1.5,t:.8,emb:16}]);
 R.a_cast=T3([{lean:.05,aB:-1,aF:1.2,sw:PI*.7,wings:[-.18,-.14,-.1],glow:1.6,t:1.1,emb:20},{lean:.03,aB:-.6,aF:1.1,sw:PI/2+.3,wings:[-.08,-.06,-.04],glow:1.1,t:1.4,emb:12},{aB:-.3,aF:.95,glow:.7,t:1.7}]);
 R.hover=[0,1,2,3,4,5].map(i=>draw(p({t:i*PI/3,oy:Math.round(Math.sin(i/6*PI*2)*4),wings:wv(i,.42,6),aB:-.9,eB:.2,aF:1.4,sw:PI*.65,glow:1,rib:1.15,emb:12})));
 R.glide=[0,1,2,3].map(i=>draw(p({t:i*1.5,lean:.22,wings:[.06*Math.sin(i*PI/2),.05*Math.sin(i*PI/2+1),.04*Math.sin(i*PI/2+2)],wb:[PI+.9,PI+.45,PI+.05],aF:.6,sw:PI/2-.3,rib:1.4,glow:.6})));
 R.dive=[0,1,2].map(i=>draw(p({t:i*2,lean:1.0,oy:-6,wb:[PI+.22,PI+.12,PI+.02],spear:1,fold:.7,aB:1.5,eB:0,sw:-.05,rib:1.8,glow:1,shed:12,fl:i,emb:14})));
 R.land=T3([{lean:-.28,oy:-6,wb:[PI+1.5,PI+.85,PI+.15],ws:1.08,aB:-1,aF:1.6,glow:.9,ring:.5,shed:4,fl:3},{lean:.08,cr:5,wb:[PI+1.4,PI+.78,PI+.12],ws:1.05,aB:-.5,aF:1.2,glow:.8,ring:1,fl:4},{cr:2,glow:.6,ring:1.25}]);
 R.stagger=[draw(p({lean:-.28,ox:-5,cr:6,wb:[PI+.5,PI+.15,PI-.3],fold:.3,aB:.4,eB:.8,aF:.2,sw:PI*.8,glow:.2,emb:2})),draw(p({lean:-.2,ox:-3,cr:8,wb:[PI+.45,PI+.1,PI-.35],fold:.35,aB:.2,eB:.6,aF:.3,sw:PI*.75,glow:.3,t:1,emb:2}))];
 R.death=[draw(p({lean:-.3,ox:-4,cr:6,wb:[PI+.3,PI,PI-.4],fold:.4,sw:PI*.8,glow:.3,shed:6,fl:1})),draw(p({lean:.4,cr:24,wb:[PI-.2,PI-.5,PI-.8],fold:.6,aB:.6,sw:PI*.6,glow:.2,shed:10,fl:2,emb:0})),draw(p({lean:1.05,cr:40,ox:-6,wb:[PI-.6,PI-.8,PI-1],fold:.8,aB:1,sw:PI*.5,glow:0,shed:14,fl:3,emb:0})),null];
 R.death[3]=(()=>{const g=draw(p({lean:1.2,cr:46,ox:-8,wb:[PI-.7,PI-.9,PI-1.1],fold:.9,aB:1,sw:PI*.5,glow:0,shed:18,fl:5,emb:0}));dissolve(K,g,40,220,0);return g})();
 const post=O=>{K.smear(O.a_swipe[0],hx-14,hy-56,34,54,-2.2,.5,13);K.smear(O.a_charge[0],hx+16,hy-50,30,50,-.5,.3,13)};
 const o=finishAll(K,R,post);return Object.assign(o,{FW,FH,PAL,ax:hx,ay:hy+2,fx:[1,.35,.25],arch:{swipe:'swipe',dash:'charge',nova:'cast',swords:'cast',avatar:'cast',ring:'cast',fly:'cast'}})};

// ======================= STORM WYRM =======================
const dragon=(P2)=>{const FW=300,FH=220,K=mk(FW,FH),hx=150,hy=206;
 const PAL=['','#030409','#0b0d18','#151a2c','#222a44','#343e62','#05060b','#0a0c16','#121626','#1c2238','#1a3aa8','#3a6cff','#8ab8ff','#eef4ff','#3a3c46','#6e707c','#a8aab6','#e2e4ec','#3a4a8a','#020306','#07080e','#10131e','#1e2232','#2e3448','#44506a','#5a7aff'];
 const BN=[14,15,16,17],lerp=(a,b,t)=>a+(b-a)*t,lp=(A,B,t)=>Object.fromEntries(Object.keys(A).map(k=>[k,Array.isArray(A[k])?A[k].map((v,i)=>lerp(v,B[k][i],t)):lerp(A[k],B[k],t)]));
 const WP={cloak:{a:-2.25,e:PI+.08,f0:PI*.66,fs:-.14,L:[66,68,64,54],la:32,lb:44,bx:-12,by:52},up:{a:PI+1.05,e:PI+.8,f0:PI+.95,fs:-.3,L:[72,84,78,64],la:32,lb:40,bx:-64,by:16},down:{a:PI-.75,e:PI-1.05,f0:PI-1.25,fs:.3,L:[70,80,74,60],la:32,lb:40,bx:-64,by:16},
  glide:{a:PI+.3,e:PI+.18,f0:PI+.5,fs:-.3,L:[84,98,90,72],la:34,lb:46,bx:-64,by:16},dive:{a:PI+.22,e:PI+.02,f0:PI-.04,fs:.05,L:[66,74,70,60],la:28,lb:34,bx:-64,by:16},flare:{a:-1.75,e:-2.2,f0:-1.95,fs:-.3,L:[74,86,80,66],la:32,lb:40,bx:-64,by:16},
  droop:{a:-2.5,e:PI-.15,f0:PI*.62,fs:-.14,L:[62,64,60,50],la:28,lb:38,bx:-8,by:50}};
 function bwing(g,S,w,pal,lit,near){const dir=a=>[Math.cos(a),Math.sin(a)],ea=dir(w.a),E=[S[0]+ea[0]*w.la,S[1]+ea[1]*w.la],eb=dir(w.e),Wr=[E[0]+eb[0]*w.lb,E[1]+eb[1]*w.lb];
  const tips=w.L.map((L,k)=>{const d=dir(w.f0+w.fs*k);return [Wr[0]+d[0]*L,Wr[1]+d[1]*L]}),Bd=[S[0]+w.bx,S[1]+w.by];
  const pts=[S,E,Wr];tips.forEach((t,k)=>{pts.push(t);const nt=k<3?tips[k+1]:Bd;const m=[(t[0]+nt[0])/2,(t[1]+nt[1])/2];pts.push([m[0]+(Wr[0]-m[0])*.24,m[1]+(Wr[1]-m[1])*.24])});pts.push(Bd);K.poly(g,pts,pal);
  // membrane veins between fingers
  tips.forEach((t,k)=>{const m=[(Wr[0]+t[0])/2,(Wr[1]+t[1])/2];K.seg(g,m[0],m[1],m[0]+(t[0]-Wr[0])*.12+(k-1.5)*3,m[1]+(t[1]-Wr[1])*.12+8,1,[pal[0]],false)});
  // thick arm bone and finger bones, claw at the wrist
  const bone=near?[2,3,4,5]:[2,2,3,4];K.blob(g,S[0],S[1],7,7,bone);K.seg(g,S[0],S[1],E[0],E[1],9,bone);K.blob(g,E[0],E[1],5,5,bone);K.seg(g,E[0],E[1],Wr[0],Wr[1],7,bone);tips.forEach((t,k)=>K.seg(g,Wr[0],Wr[1],t[0],t[1],k===0?3.4:2.6,bone));
  K.poly(g,[[Wr[0]-2,Wr[1]-3],[Wr[0]+3,Wr[1]-12],[Wr[0]+3,Wr[1]-3]],BN,false);
  {const sd=Math.round((w.a+w.f0)*37);bolt2(K,g,S[0],S[1]-3,E[0],E[1]-3,sd,near);bolt2(K,g,E[0],E[1]-2,Wr[0],Wr[1]-2,sd+1,near);tips.forEach((t,k)=>{if(near||k%2===0)bolt2(K,g,Wr[0],Wr[1],Wr[0]+(t[0]-Wr[0])*.8,Wr[1]+(t[1]-Wr[1])*.8,sd+5+k,false)})}
  // tattered membrane edge
  for(let k=0;k<4;k++){const t=tips[k],nt=k<3?tips[k+1]:Bd;for(let j=1;j<4;j++){const u=j/4,x=t[0]+(nt[0]-t[0])*u,y=t[1]+(nt[1]-t[1])*u;if(jit(k*5+j,3)<.5)for(let r2=0;r2<3;r2++)K.put(g,x+(Wr[0]-x)*.06*r2,y+(Wr[1]-y)*.06*r2,0)}}
  if(lit)tips.forEach((t,i)=>{let x=Wr[0],y=Wr[1];for(let s=1;s<=5;s++){const nx=Wr[0]+(t[0]-Wr[0])*s/5+(jit(i,s+lit)-.5)*5,ny=Wr[1]+(t[1]-Wr[1])*s/5+(jit(s,i+lit)-.5)*5;K.seg(g,x,y,nx,ny,1,[s%2?12:13],false);x=nx;y=ny}})}
 // digitigrade leg: hip → knee (IK) → hock → foot with claws; knees bend naturally from the foot target
 function hleg(g,hip,foot,r,thick){const ank=[foot[0]-5,foot[1]-15],kn=ik(hip,ank,thick*1.6+10,thick*1.4+8,-1);
  K.blob(g,hip[0],hip[1],thick*1.15,thick,r);slabD(g,hip,kn,thick*1.5,thick*.95,r);K.blob(g,kn[0],kn[1],thick*.5,thick*.5,r);slabD(g,kn,ank,thick*.85,thick*.6,r);slabD(g,ank,foot,thick*.6,thick*.55,r);
  K.poly(g,[[foot[0]-6,foot[1]-4],[foot[0]+10,foot[1]-4],[foot[0]+13,foot[1]+1],[foot[0]-5,foot[1]+1]],r);for(let i=0;i<3;i++)K.poly(g,[[foot[0]+4+i*4,foot[1]-2],[foot[0]+9+i*4,foot[1]+1],[foot[0]+4+i*4,foot[1]+1]],BN,false)}
 function fleg(g,sh,foot,r,thick){const wr=[foot[0]-2,foot[1]-12],el=ik(sh,wr,thick*1.5+6,thick*1.4+6,1);
  K.blob(g,sh[0],sh[1],thick*1.05,thick,r);slabD(g,sh,el,thick*1.3,thick*.85,r);K.blob(g,el[0],el[1],thick*.45,thick*.45,r);slabD(g,el,wr,thick*.8,thick*.6,r);slabD(g,wr,foot,thick*.6,thick*.5,r);
  K.poly(g,[[foot[0]-5,foot[1]-4],[foot[0]+9,foot[1]-4],[foot[0]+12,foot[1]+1],[foot[0]-4,foot[1]+1]],r);for(let i=0;i<3;i++)K.poly(g,[[foot[0]+3+i*4,foot[1]-2],[foot[0]+8+i*4,foot[1]+1],[foot[0]+3+i*4,foot[1]+1]],BN,false)}
 const slabD=(g,a,b,w0,w1,r)=>slab(K,g,a,b,w0,w1,r);
 function draw(q){if(q.p2)q=Object.assign({},q,{spark:Math.max(q.spark??3,8),lit:q.lit||1+Math.floor((q.t||0)*7)%5,glow:(q.glow||0)+.35});const {g,P}=frame(K,q,hx,hy),t=q.t||0,gl=q.glow||0,air=q.air||0,w=q.w||WP.cloak;
  const S0=P(26,-92),S1=P(20,-98);bwing(g,S1,w,[6,6,7,7],0,false);
  // legs: feet are placed in frame space so they stay planted while the body moves
  const s=q.fl||0,c=q.fc||0,lu=q.lift||0,grd=hy-3,hipF=P(-42,-66),shF=P(30,-64);
  const ft=(hip,base,sg,far)=>air?[hip[0]+(base<0?-14:12)-(far?5:0),hip[1]+30]:[hip[0]+base+sg*s*16,grd-lu*Math.max(0,sg*c)];
  // far side legs (darker)
  hleg(g,P(-36,-72),ft(P(-36,-72),-6+(q.lb||0),-1,true),AD,13);fleg(g,P(34,-70),ft(P(34,-70),8+(q.fb||0),1,true),AD,11);
  // spine: tail → hips → chest → neck; one muscular tapered silhouette
  const wamp=q.wamp??5,sp=[],TL=22;for(let i=TL;i>=0;i--){const u=i/TL;sp.push([-44-u*106+(q.tc||0)*u*u*44,-70+Math.sin(t+u*6)*wamp*u+u*22*(q.tl||0)-(q.tc||0)*u*u*34+u*10,4+20*Math.pow(1-u,1.25)])}
  for(let i=1;i<=7;i++){const u=i/7;sp.push([-44+u*78,-76-Math.sin(u*PI)*6+u*(-4),24+Math.sin(u*PI)*6+u*4])}
  const nh=q.nh??0,nf=q.nf??0;for(let i=1;i<=9;i++){const u=i/9;sp.push([34+u*(40+nf)-Math.sin(u*PI)*8,-82-u*(42+nh)+Math.sin(t*1.3+u*3)*2*u,26-u*13])}
  const W=sp.map(([x,y,r])=>[...P(x,y),r]),Lf=[],Rg=[];for(let i=0;i<W.length;i++){const a=W[Math.max(0,i-1)],b=W[Math.min(W.length-1,i+1)],dx=b[0]-a[0],dy=b[1]-a[1],l=Math.hypot(dx,dy)||1,nx=-dy/l,ny=dx/l;Lf.push([W[i][0]+nx*W[i][2],W[i][1]+ny*W[i][2]]);Rg.push([W[i][0]-nx*W[i][2],W[i][1]-ny*W[i][2]])}
  const top=Lf[TL+3][1]<Rg[TL+3][1]?Lf:Rg,bot=top===Lf?Rg:Lf;K.poly(g,[...top,...bot.slice().reverse()],A);
  // cream belly plates under neck, chest, belly and tail
  const inner=bot.map((p,i)=>[W[i][0]+(p[0]-W[i][0])*.45,W[i][1]+(p[1]-W[i][1])*.45]);
  for(let i=2;i<W.length-1;i++){const qd=[inner[i-1],inner[i],[bot[i][0]+(W[i][0]-bot[i][0])*.08,bot[i][1]+(W[i][1]-bot[i][1])*.08],[bot[i-1][0]+(W[i-1][0]-bot[i-1][0])*.08,bot[i-1][1]+(W[i-1][1]-bot[i-1][1])*.08]];K.poly(g,qd,[21,22,23,24],false);K.seg(g,...inner[i],bot[i][0],bot[i][1],1,[20],false)}
  // muscle shading on chest and haunch
  K.blob(g,...P(-34,-76),18,14,A);K.blob(g,...P(22,-80),20,16,A);
  // dorsal spines (cream) with a storm-blue ridge line between them
  for(let i=1;i<W.length-2;i++){const cc=W[i],tp=top[i],dx=tp[0]-cc[0],dy=tp[1]-cc[1],l=Math.hypot(dx,dy)||1;K.put(g,cc[0]+dx*.84,cc[1]+dy*.84,gl>.7?13:12);K.put(g,cc[0]+dx*.72,cc[1]+dy*.72,(i+Math.round(t*3))%3===0?12:11);K.put(g,cc[0]+dx*.92,cc[1]+dy*.92,10);
   if(i%2===0){const hgt=Math.max(4,cc[2]*.55),nx=dx/l,ny=dy/l,ax=-ny,ay=nx;K.poly(g,[[tp[0]+ax*3.5-nx,tp[1]+ay*3.5-ny],[tp[0]+nx*hgt*1.2-ax*3.5,tp[1]+ny*hgt*1.2-ay*3.5],[tp[0]-ax*3.5-nx,tp[1]-ay*3.5-ny]],[2,3,4,4],false);K.put(g,tp[0]+nx*2,tp[1]+ny*2,11)}}
  const tt0=W[0];K.poly(g,[[tt0[0]+4,tt0[1]-2],[tt0[0]-10,tt0[1]-9],[tt0[0]-16,tt0[1]+1],[tt0[0]-7,tt0[1]+8]],[2,3,4,4]);
  // near legs
  hleg(g,hipF,ft(hipF,-4-(q.lb||0),1,false),A,15);fleg(g,shF,ft(shF,10-(q.fb||0),-1,false),A,13);
  bwing(g,S0,w,[6,7,8,9],q.lit||0,true);
  // head
  const n1=W[W.length-1],n0=W[W.length-3],ha=Math.atan2(n1[1]-n0[1],n1[0]-n0[0])+(q.ha||0)+.7,cs=Math.cos(ha),sn=Math.sin(ha),HS=1.28,H=(x,y)=>[n1[0]+(x*cs-y*sn)*HS,n1[1]+(x*sn+y*cs)*HS],jaw=q.jaw||0;
  const jc=Math.cos(jaw*.05),js=Math.sin(jaw*.05),J=(x,y)=>{const X=x+4,Y=y-6;return H(-4+X*jc-Y*js,6+X*js+Y*jc)};
  if(jaw>2){K.poly(g,[H(0,4),H(44,2),J(42,6),J(2,8)],[19,20,10,10],false);for(let i=0;i<4;i++)K.put(g,...H(14+i*8,5),12)}
  K.poly(g,[J(-6,4),J(46,4),J(42,11),J(20,13),J(0,13)],A);for(let i=0;i<6;i++)K.poly(g,[J(10+i*6,5),J(13+i*6,5),J(11.5+i*6,1-jaw*.02)],BN,false);
  K.poly(g,[H(-16,-8),H(-6,-16),H(10,-18),H(22,-13),H(40,-8),H(52,-3),H(52,2),H(46,5),H(8,7),H(-12,10)],A);
  K.seg(g,...H(-4,-15),...H(24,-12),3,[2,3],false);K.blob(g,...H(14,-9),3.4,2.4,[19,19,20,20],false);K.blob(g,...H(15,-9),2.2,1.6,[12,12,13,13],false);K.put(g,...H(19,-9),11);K.put(g,...H(22,-8),10);K.put(g,...H(50,-1),19);
  for(let i=0;i<7;i++)K.poly(g,[H(12+i*5.5,5),H(15+i*5.5,5),H(13.5+i*5.5,9+(i%2))],BN,false);
  // horns sweep back, cheek spikes
  const horn=(a,b,c2,w0)=>{slab(K,g,a,b,w0,w0*.6,BN);slab(K,g,b,c2,w0*.6,1.2,BN)};horn(H(-6,-16),H(-30,-24),H(-52,-22),7);horn(H(-10,-8),H(-30,-8),H(-44,-2),5);
  K.poly(g,[H(-10,4),H(-24,10),H(-8,9)],BN,false);K.poly(g,[H(0,9),H(-12,18),H(4,12)],BN,false);
  for(let i=0;i<5;i++){const a2=H(-8-i*6,-12-i*2),b2=H(-14-i*7,-22-i*3+(i%2)*4);K.poly(g,[[a2[0]-2,a2[1]],b2,[a2[0]+2,a2[1]+2]],[2,3,3,4],false)}
  if(jaw>3&&q.fire){const m0=H(50,2);bolt2(K,g,m0[0],m0[1],m0[0]+30,m0[1]+6,Math.round(t*7),1);for(let i=0;i<6;i++)K.put(g,...H(54+i*3,1+(i%2)*2),i<2?13:12)}
  // crackling arcs around the body (seeded per frame)
  const nb=q.spark??3;for(let i=0;i<nb;i++){const k=Math.floor(jit(i,Math.round(t*13)+7)*(W.length-2))+1,pp=top[k],cc=W[k];bolt2(K,g,pp[0],pp[1],pp[0]+(pp[0]-cc[0])*1.2+(jit(k,i)-.5)*14,pp[1]+(pp[1]-cc[1])*1.2-6,k*7+i+Math.round(t*5),gl>.8)}
  return g}
 const b={w:WP.cloak,p2:P2?1:0},p=o=>Object.assign({},b,o),R={},T3=(ks,n)=>tw(ks.map(p),n||3).map(draw);
 R.idle=[0,1,2,3,4,5].map(i=>{const ph=i/6*PI*2,s=Math.sin(ph);return draw(p({t:ph,cr:Math.round(1+s*2),wamp:6,nh:Math.round(s*4),ha:.05*s,jaw:s>.6?6:0,w:s>0?lp(WP.cloak,WP.up,.12*s):lp(WP.cloak,WP.droop,-.35*s),glow:.5+.2*s}))});
 R.move=[0,1,2,3,4,5].map(i=>{const ph=i/6*PI*2,s2=Math.sin(ph),c=Math.cos(ph);return draw(p({t:ph*1.5,fl:s2,fc:c,lift:12,cr:Math.round(2+Math.abs(c)*3),lean:.03*c,wamp:12,nh:Math.round(c*3),w:lp(WP.cloak,WP.up,.16+.12*s2)}))});
 R.w_bite=T3([{cr:2,t:.3},{lean:-.08,cr:4,nh:6,nf:-16,ha:-.3,jaw:8,glow:.6,t:.6},{lean:-.12,cr:6,nh:10,nf:-24,ha:-.45,jaw:16,glow:.9,t:.9}]);
 R.a_bite=T3([{lean:.1,cr:6,nh:-22,nf:16,ha:.3,jaw:2,glow:1,fb:8,t:1.2},{lean:.05,cr:3,nh:-12,nf:8,ha:.15,jaw:4,t:1.5},{cr:2,nh:-4,jaw:2,t:1.8}]);
 R.w_swipe=T3([{cr:2,t:.3},{lean:.06,cr:4,tc:.6,tl:-1,glow:.6,t:.6},{lean:.1,cr:6,tc:1,tl:-1.5,glow:.9,t:.9}]);
 R.a_swipe=T3([{lean:-.06,cr:2,tc:-.6,tl:1.8,wamp:14,glow:1,t:1.2},{lean:-.03,tc:-.2,tl:.6,wamp:9,t:1.6},{cr:2,tl:.1,wamp:6,t:2}]);
 R.w_breath=T3([{cr:2,t:.3},{lean:-.08,cr:3,nh:14,nf:-10,ha:-.4,jaw:10,w:lp(WP.cloak,WP.flare,.25),glow:.8,t:.6},{lean:-.14,cr:4,nh:20,nf:-14,ha:-.6,jaw:18,w:lp(WP.cloak,WP.flare,.4),glow:1,t:.9,spark:6}]);
 R.a_breath=[0,1,2].map(i=>draw(p({lean:.06,cr:5,nh:-8,nf:10,ha:.15+i*.04,jaw:20,fire:1,w:lp(WP.cloak,WP.glide,.3),glow:1,t:i*1.3,spark:5})));
 R.w_cast=T3([{cr:2,t:.3},{lean:-.14,nh:18,ha:-.4,jaw:10,w:lp(WP.cloak,WP.flare,.6),lit:1,glow:1,t:.6,spark:6},{lean:-.22,nh:24,ha:-.6,jaw:18,w:WP.flare,lit:2,glow:1.2,t:.9,spark:9}]);
 R.a_cast=T3([{lean:.1,cr:8,nh:-4,ha:.2,jaw:16,w:WP.down,lit:3,glow:1.2,t:1.2,spark:10},{lean:.06,cr:6,ha:.15,jaw:8,w:lp(WP.down,WP.cloak,.5),lit:4,glow:1,t:1.5,spark:6},{cr:3,ha:.05,jaw:3,w:WP.cloak,glow:.7,t:1.8}]);
 R.flap=[0,1,2,3,4,5].map(i=>{const ph=i/6*PI*2,k=(Math.cos(ph)+1)/2;return draw(p({air:1,t:ph,w:lp(WP.down,WP.up,k),oy:Math.round(-Math.sin(ph)*4)-8,wamp:6,lit:i===3?2:0,glow:.7}))});
 R.glide=[0,1,2,3].map(i=>draw(p({air:1,t:i*1.5,w:lp(WP.glide,WP.up,.06*Math.sin(i*PI/2)),lean:.04,oy:-8+Math.round(Math.sin(i*PI/2)),wamp:3,lit:i?2:0,glow:.6})));
 R.flare=[0,1].map(i=>draw(p({air:1,t:i,lean:-.4,oy:-8,w:lp(WP.flare,WP.up,i*.3),nh:12,ha:-.4,jaw:12,lit:i+3,glow:1})));
 R.dive=[0,1,2].map(i=>draw(p({air:1,t:i*2,spark:5,lean:.32,oy:-8,w:WP.dive,nf:12,nh:-8,ha:.2,jaw:8,wamp:2,lit:i+5,glow:1.1})));
 R.land=[draw(p({air:1,lean:-.36,oy:-6,w:WP.flare,nh:10,ha:-.3,glow:.8})),draw(p({lean:-.08,cr:12,w:lp(WP.flare,WP.glide,.6),glow:.7})),draw(p({cr:5,w:lp(WP.glide,WP.cloak,.6),glow:.5}))];
 R.stagger=[draw(p({lean:-.18,ox:-6,cr:10,nh:-16,ha:.6,jaw:8,w:WP.droop,glow:.2})),draw(p({lean:-.12,ox:-4,cr:12,nh:-20,ha:.7,jaw:6,w:WP.droop,glow:.3,t:1}))];
 R.death=[draw(p({lean:-.18,ox:-6,cr:10,nh:-12,ha:.5,jaw:8,w:WP.droop,glow:.3})),draw(p({lean:.12,cr:26,nh:-30,nf:-6,ha:.9,jaw:6,w:WP.droop,glow:.2,lb:-10,fb:10})),draw(p({lean:.18,cr:38,nh:-38,nf:-10,ha:1.2,jaw:3,w:lp(WP.droop,WP.cloak,.5),glow:0,lb:-14,fb:14})),null];
 R.death[3]=(()=>{const g=draw(p({lean:.18,cr:40,nh:-40,nf:-10,ha:1.25,jaw:2,w:lp(WP.droop,WP.cloak,.5),glow:0,lb:-14,fb:14}));dissolve(K,g,60,220,19);return g})();
 const post=O=>{K.smear(O.a_swipe[0],hx-90,hy-50,40,70,PI-.9,PI+.6,13)};
 const o=finishAll(K,R,post);return Object.assign(o,{FW,FH,PAL,ax:hx,ay:hy,fx:[.4,.6,1],arch:{bite:'bite',tail:'swipe',breath:'breath',storm:'cast',buffet:'cast',warp:'cast'}})};

return {warden,colossus,wraith,beast,seraph,dragon};
})();
if(typeof module!=='undefined')module.exports={BOSS_SPRITES};
