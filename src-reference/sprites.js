// Ironhollow hero sprites: every frame drawn in code from shaded pixel primitives on shared palette ramps.
// Shared palette roles: 1 outline · 2-5 main ramp · 6-9 cloak ramp · 10-13 accent ramp · 14-17 weapon ramp
// · 18 rim · 19-20 leather · 21-24 skin/trim ramp · 25 string/smoke. Frames 96x80, hips at (40,55), feet ~y77.
const SPRITE_BUILDERS=(()=>{const SPR_FW=96,SPR_FH=80;
function pxKit(FW=SPR_FW,FH=SPR_FH){
 const ramp=(r,n)=>r[Math.max(0,Math.min(r.length-1,Math.round((n+1)/2*(r.length-1))))];
 const put=(g,x,y,c)=>{x=Math.round(x);y=Math.round(y);if(x>=0&&y>=0&&x<FW&&y<FH&&c)g[y*FW+x]=c};
 function blob(g,cx,cy,rx,ry,r,edge=true){
  for(let y=Math.floor(cy-ry-1);y<=cy+ry+1;y++)for(let x=Math.floor(cx-rx-1);x<=cx+rx+1;x++){
   const dx=(x+.5-cx)/rx,dy=(y+.5-cy)/ry,d=dx*dx+dy*dy;if(d>1)continue;
   let c=ramp(r,(-dx*.6-dy*.8)*1.15);if(edge&&Math.min(rx,ry)>=2.6&&d>Math.pow(1-1.1/Math.min(rx,ry),2))c=r[0];put(g,x,y,c)}}
 function seg(g,x0,y0,x1,y1,w,r,edge=true){
  const L=Math.hypot(x1-x0,y1-y0)||.001,ux=(x1-x0)/L,uy=(y1-y0)/L,h=w/2;
  for(let y=Math.floor(Math.min(y0,y1)-h-1);y<=Math.max(y0,y1)+h+1;y++)for(let x=Math.floor(Math.min(x0,x1)-h-1);x<=Math.max(x0,x1)+h+1;x++){
   const px=x+.5,py=y+.5;let t=(px-x0)*ux+(py-y0)*uy;t=Math.max(0,Math.min(L,t));const cx=x0+ux*t,cy=y0+uy*t,d=Math.hypot(px-cx,py-cy);if(d>h)continue;
   let c=ramp(r,-((px-cx)*.6+(py-cy)*.8)/Math.max(h,.5)*1.2);if(edge&&w>=4&&d>h-1)c=r[0];put(g,x,y,c)}}
 function poly(g,pts,r,edge=true){
  const xs=pts.map(p=>p[0]),ys=pts.map(p=>p[1]),x0=Math.floor(Math.min(...xs))-1,x1=Math.ceil(Math.max(...xs))+1,y0=Math.floor(Math.min(...ys))-1,y1=Math.ceil(Math.max(...ys))+1;
  const cx=(x0+x1)/2,cy=(y0+y1)/2,hw=Math.max(1,(x1-x0-2)/2),hh=Math.max(1,(y1-y0-2)/2),W=x1-x0+1,H=y1-y0+1,m=new Uint8Array(W*H),n=pts.length;
  // scanline fill into a mask, then shade and outline from the mask
  for(let y=0;y<H;y++){const py=y0+y+.5,xsx=[];for(let i=0,j=n-1;i<n;j=i++){const [xi,yi]=pts[i],[xj,yj]=pts[j];if((yi>py)!==(yj>py))xsx.push((xj-xi)*(py-yi)/(yj-yi)+xi)}xsx.sort((a,b)=>a-b);
   for(let k=0;k+1<xsx.length;k+=2){const a=Math.max(0,Math.ceil(xsx[k]-.5-x0)),b=Math.min(W-1,Math.floor(xsx[k+1]-.5-x0));for(let x=a;x<=b;x++)m[y*W+x]=1}}
  for(let y=0;y<H;y++)for(let x=0;x<W;x++){if(!m[y*W+x])continue;const X=x0+x,Y=y0+y;let c=ramp(r,-((X+.5-cx)/hw*.6+(Y+.5-cy)/hh*.8)*1.1);
   if(edge&&(x===0||x===W-1||y===0||y===H-1||!m[y*W+x+1]||!m[y*W+x-1]||!m[(y+1)*W+x]||!m[(y-1)*W+x]))c=r[0];put(g,X,Y,c)}}
 // arc smear: bright accent crescent following a swing
 function smear(g,cx,cy,r0,r1,a0,a1,hi){hi=hi||17;const n=Math.ceil(Math.abs(a1-a0)*r1*1.6);for(let i=0;i<=n;i++){const a=a0+(a1-a0)*i/n,f=i/n;const rr1=r0+(r1-r0)*(.35+.65*Math.sin(f*Math.PI));for(let r=r0;r<=rr1;r+=.5){const x=Math.round(cx+Math.cos(a)*r),y=Math.round(cy+Math.sin(a)*r);if(x<0||y<0||x>=FW||y>=FH||g[y*FW+x]>1&&g[y*FW+x]!==13&&g[y*FW+x]!==hi)continue;const e=(r-r0)/Math.max(1,rr1-r0);g[y*FW+x]=e>.5?12:e>.18?13:(f>.65?hi:12)}}}
 // straight streak (bow release / thrust): tapered accent line
 function streak(g,x0,y0,a,len,w){const dx=Math.cos(a),dy=Math.sin(a);for(let i=0;i<len;i++){const f=i/len,hw=w*(1-f)*.5+.3;for(let o=-Math.ceil(hw);o<=Math.ceil(hw);o++){if(Math.abs(o)>hw)continue;const x=Math.round(x0+dx*i-dy*o),y=Math.round(y0+dy*i+dx*o);if(x<0||y<0||x>=FW||y>=FH)continue;if(g[y*FW+x]>1&&g[y*FW+x]<10)continue;g[y*FW+x]=Math.abs(o)<.6&&f<.6?13:f>.7?11:12}}}
 function finish(g){
  const o=g.slice();
  for(let y=0;y<FH;y++)for(let x=0;x<FW;x++){if(g[y*FW+x])continue;const n=(x>0&&g[y*FW+x-1])||(x<FW-1&&g[y*FW+x+1])||(y>0&&g[(y-1)*FW+x])||(y<FH-1&&g[(y+1)*FW+x]);if(n)o[y*FW+x]=1}
  for(let y=0;y<FH;y++)for(let x=0;x<FW-1;x++){const c=o[y*FW+x];if((c===4||c===5||c===8||c===9)&&o[y*FW+x+1]===1)o[y*FW+x]=18}
  o.tip=g.tip;return o}
 function rotate(g,px,py,q){const o=new Uint8Array(FW*FH);for(let y=0;y<FH;y++)for(let x=0;x<FW;x++){const dx=x-px,dy=y-py;let sx,sy;
   if(q===1){sx=px+dy;sy=py-dx}else if(q===2){sx=px-dx;sy=py-dy}else{sx=px-dy;sy=py+dx}
   if(sx>=0&&sy>=0&&sx<FW&&sy<FH)o[y*FW+x]=g[sy*FW+sx]}return o}
 function rotA(g,q){let x0=FW,y0=FH,x1=0,y1=0;for(let y=0;y<FH;y++)for(let x=0;x<FW;x++)if(g[y*FW+x]){x0=Math.min(x0,x);x1=Math.max(x1,x);y0=Math.min(y0,y);y1=Math.max(y1,y)}const px=Math.round((x0+x1)/2),py=Math.round((y0+y1)/2);let r=rotate(g,px,py,q);let my=0;for(let y=0;y<FH;y++)for(let x=0;x<FW;x++)if(r[y*FW+x])my=y;const sh=77-my;const o=new Uint8Array(FW*FH);for(let y=0;y<FH;y++)for(let x=0;x<FW;x++){const sy=y-sh;if(sy>=0&&sy<FH)o[y*FW+x]=r[sy*FW+x]}return o}
 // body frame shared by every hero: hips, lean, limbs
 function body(q){const g=new Uint8Array(FW*FH),hx=40+(q.ox||0),hy=55+(q.oy||0)+(q.cr||0),L=q.lean||0,cs=Math.cos(L),sn=Math.sin(L);
  const P=(x,y)=>[hx+x*cs-y*sn,hy+x*sn+y*cs];
  const limb=(o,a,b,l1,l2,w,r,draw=true)=>{const k=[o[0]+Math.sin(a)*l1,o[1]+Math.cos(a)*l1],a2=a+b,e=[k[0]+Math.sin(a2)*l2,k[1]+Math.cos(a2)*l2];if(draw){seg(g,o[0],o[1],k[0],k[1],w,r);seg(g,k[0],k[1],e[0],e[1],w-1,r)}return [k,e]};
  return {g,hx,hy,P,limb,sh:P(4,-16),shB:P(-4,-16)}}
 return {FW,FH,ramp,put,blob,seg,poly,smear,streak,finish,rotate,rotA,body};
}
const K_=pxKit();
const AR=[2,3,4,5],AD=[2,2,3,4],CR=[6,7,8,9],RR=[10,11,12,13],SR=[14,15,16,17],LR=[19,20],TR=[21,22,23,24];
// tip/hilt recorded per frame for world-space weapon trails
const setTip=(g,h,t)=>{g.tip=[h[0],h[1],t[0],t[1]]};
// shared roll / hurt / death helpers so all four tumble and fall alike
function commonRows(draw,base,rows){const {rotA}=K_,pose=o=>Object.assign({},base,o);
 const crouch=draw(pose({lean:.55,cr:8,aF:.9,eF:.6,aB:.9,lF:1.1,kF:1.6,lB:.3,kB:1.6,cape:.5}));
 const curl=draw(pose({lean:1.0,cr:12,aF:1.6,eF:1.4,aB:1.5,eB:1.4,lF:1.5,kF:2.4,lB:1.2,kB:2.4,cape:.2,curl:1}));
 rows.roll=[crouch,rotA(curl,1),rotA(curl,2),draw(pose({lean:.35,cr:5,aF:.6,eF:.3,aB:.5,lF:.6,kF:.9,lB:-.2,kB:.6,cape:.8,flut:2}))];
 rows.hurt=[draw(pose({lean:-.38,ox:-2,cr:1,aF:.9,eF:.5,aB:-.6,lF:.1,lB:-.35,cape:.1,flut:1,hurt:1})),draw(pose({lean:-.22,ox:-1,aF:.6,eF:.4,aB:-.4,lF:.15,lB:-.25,cape:.15,flut:2}))];
 const kneel=draw(pose({lean:.3,cr:10,aF:1.15,eF:.2,aB:.2,lF:1.4,kF:1.5,lB:-.2,kB:2.2,cape:.05,flut:0,down:1}));
 rows.death=[draw(pose({lean:-.42,ox:-2,cr:3,aF:.4,eF:.6,aB:-.8,lF:.2,lB:-.5,cape:.1,hurt:1})),kneel,rotA(draw(pose({lean:.6,cr:12,aF:.5,eF:.3,aB:.3,lF:1.2,kF:1.4,lB:-.2,kB:2,cape:.05,down:1})),3),rotA(draw(pose({lean:0,aF:.2,eF:.1,aB:-.1,lF:.1,lB:-.1,cape:.05,down:1})),3)]}
function idleRun(draw,base,rows,extra){const pose=o=>Object.assign({},base,o),PI=Math.PI;
 rows.idle=[0,1,2,3].map(i=>draw(pose(Object.assign({oy:i>1?1:0,aB:-.18,cape:.1+.04*Math.sin(i*PI/2),flut:i*1.5,lF:.22,lB:-.14,br:i},extra.idle(i)))));
 rows.run=[0,1,2,3,4,5].map(i=>{const ph=i/6*PI*2,s=Math.sin(ph);return draw(pose(Object.assign({lean:.16,oy:-Math.round(Math.abs(s)*2),lF:s*.75,kF:Math.max(0,-s)*.9+.1,lB:-s*.75,kB:Math.max(0,s)*.9+.1,aB:.3-s*.4,cape:.7+.15*Math.cos(ph),flut:ph*2,tab:-3},extra.run(s,ph))))})}
// back 3/4 view is the same pose with the cloak drawn over the body and the face hidden
function heroSet(build){const f=build(false),b=build(true),{finish}=K_,rows={},order=[];
 for(const k of f.order){rows[k]=f.rows[k].map(finish);order.push(k)}
 for(const k of f.order){rows[k+'B']=b.rows[k].map(finish);order.push(k+'B')}
 f.post&&f.post(rows);return {FW:SPR_FW,FH:SPR_FH,PAL:f.PAL,order,rows,trail:f.trail,acc:f.acc}}
const ORDER=['idle','run','s1','s2','s3','heavy','roll','hurt','death'];

// ================= VAEL · fallen knight · crimson =================
function buildVaelRows(back){const {blob,seg,poly,put,body}=K_,PI=Math.PI;
 const PAL=['','#07050a','#17131c','#27222e','#3a3443','#5a5368','#0d0a10','#1a141f','#29202e','#3a2e40','#4a0e18','#8e1c2c','#e0404e','#ff8f90','#24222a','#424049','#77757f','#b9b7c3','#9089a8','#2e1d14','#4a3020','#2a2430','#3e3646','#5a5068','#7a7088','#6a6470'];
 function draw(q){const {g,hx,hy,P,limb,sh,shB}=body(q);
  const leg=(a,b,dx,r)=>{const [k,f]=limb([hx+dx,hy-1],a,-b,11,11,6,r);blob(g,k[0]+.8,k[1],2.6,2.4,r);blob(g,f[0]+2,f[1]-.5,4,2.2,r);return f};
  const sword=()=>{if(q.sw==null)return;const a=q.sw,dx=Math.cos(a),dy=Math.sin(a),px=-dy,py=dx,h=q.hand;
   seg(g,h[0]-dx*4,h[1]-dy*4,h[0]+dx*2,h[1]+dy*2,3,LR);blob(g,h[0]-dx*5,h[1]-dy*5,1.8,1.8,SR,false);
   seg(g,h[0]+dx*2-px*5,h[1]+dy*2-py*5,h[0]+dx*2+px*5,h[1]+dy*2+py*5,2,SR,false);
   const len=q.slen||34;seg(g,h[0]+dx*3,h[1]+dy*3,h[0]+dx*(len-6),h[1]+dy*(len-6),4,SR);seg(g,h[0]+dx*(len-7),h[1]+dy*(len-7),h[0]+dx*len,h[1]+dy*len,2.4,SR);
   seg(g,h[0]+dx*6,h[1]+dy*6,h[0]+dx*(len-9),h[1]+dy*(len-9),1,[11,12,12,13],false);
   for(let i=8;i<len-10;i+=7)put(g,h[0]+dx*i,h[1]+dy*i,13);setTip(g,[h[0]+dx*4,h[1]+dy*4],[h[0]+dx*len,h[1]+dy*len])};
  const cape=over=>{if(q.curl)return;const cl=q.cape||0,f=q.flut||0,t=P(-5,-19),t2=P(4,-18),bot=Math.min(78,hy+21-cl*7);
   const x0=over?hx+9-cl*3:hx+3-cl*5,x1=over?hx-11-cl*14:hx-12-cl*15;
   const pts=[over?P(7,-18):t2,[x0,bot-3]];for(let i=0;i<=8;i++){const u=i/8,x=x0+(x1-x0)*u,y=bot-5*u*cl+(i%2?-4:1)+Math.sin(f+i*1.7)*1.5;pts.push([x,y])}pts.push([x1-2,hy-4-cl*6]);pts.push(P(-9,-14));pts.push(t);poly(g,pts,CR);
   seg(g,x0-1,bot-6,x1+3,bot-6-5*cl,1,[10,10,11,11],false);if(over){seg(g,...P(1,-17),hx+1-cl*6,bot-4,1,[6,6],false);seg(g,...P(-4,-17),hx-6-cl*9,bot-5,1,[6,6],false)}};
  const hold=()=>{const [e,hn]=limb(sh,q.aF??.3,q.eF??.25,8,8,5,AR);blob(g,hn[0],hn[1],2.3,2.3,AR);q.hand=hn};
  if(!back)cape(false);
  if(q.swBack){hold();sword()}
  leg(q.lB??-.15,q.kB??.1,-2,AD);
  blob(g,shB[0]-1,shB[1],5.2,4,AD);const [, hb]=limb(shB,q.aB??-.1,q.eB??.3,8,8,5,AD);blob(g,hb[0],hb[1],2.2,2.2,AD);
  poly(g,[P(-8,-18),P(9,-18),P(6,-2),P(-5,-2)],AR);
  if(!back)poly(g,[P(-3,-16),P(6,-16),P(4,-7),P(-1,-7)],[3,4,5,5]);
  seg(g,...P(-6,-3),...P(6,-3),2,LR,false);blob(g,...P(4,-3),1.4,1.2,SR,false);
  for(const fx of [-4,0,4])blob(g,...P(fx,1),2.4,3,AR);
  if(!back){const tb=P(2,-3);seg(g,tb[0],tb[1],hx+2+(q.tab||0),hy+13,4,RR)}
  leg(q.lF??.2,q.kF??.12,2,AR);
  if(back)cape(true);
  poly(g,[P(-5,-31),P(7,-31),P(7.5,-21),P(5,-19.5),P(-4.5,-19.5)],AR);
  if(!back){seg(g,...P(2,-26),...P(7.5,-26),2,[12,12,13,13],false);seg(g,...P(3,-23),...P(7,-23),1,[3,3],false)}
  else seg(g,...P(-4,-25),...P(-1,-21),1,[3,3],false);
  seg(g,...P(-5.5,-31.5),...P(7.5,-31.5),2,[3,4,5],false);
  [[-5,5],[-3,8],[-1,4],[1,10],[3,5],[5,8],[7,4]].forEach(([x,h])=>{const b=P(x,-32),t=P(x,-32-h);seg(g,b[0],b[1],t[0],t[1],1.6,[3,4,5],false);put(g,t[0],t[1],17)});
  blob(g,sh[0]+1,sh[1],6.4,4.6,AR);blob(g,sh[0]+2,sh[1]+4,5.2,3.6,AR);blob(g,sh[0]+2.6,sh[1]+7.2,4,2.8,AR);seg(g,sh[0]-4,sh[1]-2,sh[0]+6,sh[1]-3,1,[5,5],false);
  if(!q.swBack){hold();sword()}
  return g}
 const base={},pose=o=>Object.assign({},base,o),rows={};
 idleRun(draw,base,rows,{idle:i=>({aF:.35,eF:.2,sw:.78}),run:s=>({aF:-.35+s*.2,eF:.2,sw:2.35})});
 rows.s1=[draw(pose({lean:-.1,aF:-.2,eF:.3,sw:2.7,slen:32,swBack:true,aB:.2,lF:.2,lB:-.3,cape:.2})),draw(pose({lean:.22,cr:2,aF:1.55,eF:.05,sw:-.08,aB:.7,lF:.55,kF:.2,lB:-.45,cape:.45,flut:1,tab:-2})),draw(pose({lean:.3,cr:2,aF:1.15,eF:.1,sw:.65,aB:.8,lF:.5,kF:.2,lB:-.45,cape:.55,flut:2,tab:-2}))];
 rows.s2=[draw(pose({lean:.15,cr:4,aF:.55,eF:.2,sw:1.4,slen:32,aB:.3,lF:.4,kF:.4,lB:-.4,cape:.3,flut:1})),draw(pose({lean:-.08,cr:1,aF:2.55,eF:.05,sw:-1.05,slen:31,aB:.4,lF:.35,lB:-.3,cape:.35,flut:2})),draw(pose({lean:-.16,aF:3.0,eF:.05,sw:-1.55,slen:30,aB:.2,lF:.25,lB:-.25,cape:.25,flut:3}))];
 rows.s3=[draw(pose({lean:-.22,cr:2,aF:3.0,eF:.1,sw:-2.35,slen:32,swBack:true,aB:.5,lF:.3,lB:-.4,cape:.25})),draw(pose({lean:.3,cr:3,aF:1.65,eF:0,sw:.2,aB:.9,lF:.65,kF:.25,lB:-.55,cape:.6,flut:2,tab:-3})),draw(pose({lean:.38,cr:4,aF:1.05,eF:.1,sw:1.0,aB:.9,lF:.65,kF:.35,lB:-.55,cape:.6,flut:3,tab:-3}))];
 rows.heavy=[draw(pose({lean:-.22,cr:2,aF:3.0,eF:.1,sw:-2.35,slen:32,swBack:true,aB:.5,lF:.3,lB:-.4,cape:.25})),draw(pose({lean:.34,cr:3,aF:1.7,eF:0,sw:.05,aB:1,lF:.75,kF:.25,lB:-.6,cape:.7,flut:2,tab:-3})),draw(pose({lean:.46,cr:6,aF:.85,eF:.15,sw:1.3,aB:1.1,lF:.8,kF:.6,lB:-.7,kB:.3,cape:.95,flut:4,tab:-4}))];
 commonRows(o=>draw(Object.assign({sw:o.curl?null:o.down?1.45:o.hurt?.3:1.2,slen:o.down?30:34},o)),base,rows);
 const post=R=>{const {smear}=K_,sm=(g,a0,a1,r0,r1,dy)=>smear(g,44,37+(dy||0),r0,r1,a0,a1);for(const s of ['','B']){sm(R['s1'+s][1],-1.5,.35,27,33,4);sm(R['s2'+s][1],1.1,-1.15,26,32);sm(R['s3'+s][1],-2.3,.5,26,35);sm(R['heavy'+s][1],-2.2,.35,27,36,2)}};
 return {PAL,order:ORDER,rows,post,trail:[.88,.25,.3],acc:0xe0404e};
}

// ================= WREN · storm ranger · electric blue-white =================
function buildWrenRows(back){const {blob,seg,poly,put,body,streak}=K_,PI=Math.PI;
 const PAL=['','#060807','#121612','#1c241d','#2b362b','#435040','#0b0e0c','#141a16','#202922','#313c33','#1c3a6a','#3a7ad8','#8ad0ff','#eaf8ff','#1f1712','#3a2a1e','#5e4630','#8a6c4a','#7e9a8a','#2a1d14','#46301f','#3a2620','#6a4638','#9a6e58','#c89a80','#c8ccc4'];
 function draw(q){const {g,hx,hy,P,limb,sh,shB}=body(q);
  const leg=(a,b,dx,r)=>{const [k,f]=limb([hx+dx,hy-1],a,-b,11,11,5,r);blob(g,f[0]+1.5,f[1]-.5,3.4,2,LR);seg(g,k[0]-1,k[1]+2,f[0],f[1]-2,4,LR);return f};
  const cloak=over=>{if(q.curl)return;const cl=q.cape||0,f=q.flut||0,bot=Math.min(76,hy+10-cl*6),x0=over?hx+7-cl*3:hx+2-cl*4,x1=over?hx-9-cl*12:hx-10-cl*13;
   const pts=[over?P(6,-19):P(3,-19),[x0,bot-2]];for(let i=0;i<=7;i++){const u=i/7,x=x0+(x1-x0)*u,y=bot-4*u*cl+(i%2?-3:1)+Math.sin(f+i*1.9)*1.4;pts.push([x,y])}pts.push([x1-1,hy-8-cl*5]);pts.push(P(-8,-17));poly(g,pts,CR)};
  const quiver=()=>{const a=P(-5,-20),b=P(-8,-5);seg(g,a[0],a[1],b[0],b[1],4,LR);for(let i=0;i<3;i++){const t=P(-4-i*1.3,-22-i*.6);put(g,t[0],t[1],i===1?13:25);put(g,t[0]-1,t[1]+1,i===1?12:25)}};
  const bow=()=>{const h=q.hand,ba=q.ba??-PI/2,ux=Math.cos(ba),uy=Math.sin(ba),nx=-uy,ny=ux,d=q.drw||0;let pr=null;const pts=[];
   for(let i=0;i<=12;i++){const s=i/6-1,x=h[0]+ux*13*s-nx*(4+d*2)*s*s,y=h[1]+uy*13*s-ny*(4+d*2)*s*s;pts.push([x,y]);if(pr)seg(g,pr[0],pr[1],x,y,2.2,SR,false);pr=[x,y]}
   const t0=pts[0],t1=pts[12],nk=[h[0]-nx*(4+d*11),h[1]-ny*(4+d*11)];
   if(d>0){seg(g,t0[0],t0[1],nk[0],nk[1],1,[25],false);seg(g,t1[0],t1[1],nk[0],nk[1],1,[25],false)}else seg(g,t0[0],t0[1],t1[0],t1[1],1,[25],false);
   blob(g,h[0],h[1],1.6,1.6,LR,false);
   if(q.arrow){const tip=[h[0]+nx*5,h[1]+ny*5];seg(g,nk[0],nk[1],tip[0],tip[1],1,[16,16],false);put(g,tip[0],tip[1],13);put(g,tip[0]+nx,tip[1]+ny,12);put(g,nk[0],nk[1],12)}
   q.nock=nk;setTip(g,h,[h[0]+nx*4,h[1]+ny*4])};
  const front=()=>{const [e,hn]=limb(sh,q.aF??.3,q.eF??.2,8,8,4,AR);blob(g,hn[0],hn[1],1.9,1.9,TR,false);q.hand=hn;bow()};
  if(!back){cloak(false);quiver()}
  leg(q.lB??-.15,q.kB??.1,-2,AD);
  // back arm: drawing arm reaches the nock when the string is pulled
  if(q.drw>0&&q.nock0){const n=q.nock0;const el=[(shB[0]+n[0])/2-1,Math.min(shB[1],n[1])-2];seg(g,shB[0],shB[1],el[0],el[1],4,AD);seg(g,el[0],el[1],n[0],n[1],3,AD);blob(g,n[0],n[1],1.7,1.7,TR,false)}
  else{const [, hb]=limb(shB,q.aB??-.1,q.eB??.3,8,8,4,AD);blob(g,hb[0],hb[1],1.7,1.7,TR,false)}
  poly(g,[P(-6,-18),P(7,-18),P(5,-3),P(-4,-3)],AR);
  if(!back){seg(g,...P(-2,-17),...P(4,-5),1,[5,5],false);seg(g,...P(5,-16),...P(-3,-6),2,LR,false)}
  seg(g,...P(-5,-3),...P(6,-3),2,LR,false);put(g,...P(3,-3),12);
  for(const fx of [-3,1,4])blob(g,...P(fx,1),2,2.6,AR);
  leg(q.lF??.2,q.kF??.12,2,AR);
  if(back){cloak(true);quiver()}
  // hood + mantle
  blob(g,sh[0]-2,sh[1]-1,6.2,4,CR);
  poly(g,[P(-6,-29),P(1,-33),P(6,-30),P(8.5,-24),P(7,-19),P(-5,-18),P(-7,-23)],CR);
  if(!back){poly(g,[P(3,-28),P(7.5,-26),P(7.5,-20.5),P(3.5,-20.5)],[21,22,23,23],false);seg(g,...P(3,-29),...P(8,-27),1.2,[6,6],false);
   put(g,...P(6,-25),12);put(g,...P(7,-25),13);put(g,...P(5,-23),12);put(g,...P(6,-22),13);put(g,...P(5,-21),12)}
  else{seg(g,...P(-4,-28),...P(2,-21),1,[7,7],false);seg(g,...P(4,-30),...P(-5,-24),1,[9,9],false)}
  front();
  return g}
 const base={},pose=o=>Object.assign({},base,o),rows={};
 idleRun(draw,base,rows,{idle:i=>({aF:.25,eF:.15,ba:-PI/2+.5}),run:s=>({aF:-.25+s*.25,eF:.3,ba:-PI/2+.9})});
 // draws: nock position must be known before the back arm, so draw twice (first pass finds the nock)
 const shot=o=>{const t=Object.assign({},base,o);if(t.drw>0){const pre=Object.assign({},t);draw(pre);t.nock0=pre.nock}return draw(t)};
 const A=PI/2-.02;
 rows.s1=[shot({lean:-.05,aF:A,eF:0,ba:-PI/2,drw:.85,arrow:1,lF:.3,lB:-.35,cape:.2,flut:0}),shot({lean:.08,aF:A,eF:0,ba:-PI/2,drw:0,lF:.35,lB:-.35,cape:.35,flut:1,aB:-.9,eB:-.2}),shot({lean:.12,aF:A-.15,eF:.1,ba:-PI/2+.15,drw:0,lF:.35,lB:-.35,cape:.4,flut:2,aB:-.6,eB:.3})];
 rows.s2=[shot({lean:-.15,cr:1,aF:A+.35,eF:0,ba:-PI/2-.35,drw:.85,arrow:1,lF:.15,lB:-.4,cape:.25,flut:1}),shot({lean:-.1,aF:A+.35,eF:0,ba:-PI/2-.35,drw:0,lF:.15,lB:-.4,cape:.35,flut:2,aB:-1,eB:-.2}),shot({lean:-.04,aF:A+.15,eF:.1,ba:-PI/2-.15,drw:0,lF:.2,lB:-.35,cape:.4,flut:3,aB:-.7,eB:.3})];
 rows.s3=[shot({lean:.2,cr:6,aF:A-.2,eF:0,ba:-PI/2+.5,drw:.9,arrow:1,lF:.8,kF:1,lB:-.5,kB:.9,cape:.3,flut:0}),shot({lean:.25,cr:6,aF:A-.2,eF:0,ba:-PI/2+.5,drw:0,lF:.8,kF:1,lB:-.5,kB:.9,cape:.5,flut:2,aB:-.9,eB:-.2}),shot({lean:.3,cr:5,aF:A-.35,eF:.1,ba:-PI/2+.6,drw:0,lF:.8,kF:.9,lB:-.5,kB:.8,cape:.6,flut:3,aB:-.6,eB:.3})];
 rows.heavy=[shot({lean:-.25,cr:3,aF:A+.1,eF:0,ba:-PI/2-.1,drw:1.15,arrow:1,lF:.45,kF:.4,lB:-.6,kB:.3,cape:.2,flut:0}),shot({lean:-.32,cr:2,ox:-1,aF:A+.15,eF:0,ba:-PI/2-.15,drw:0,lF:.45,kF:.3,lB:-.6,cape:.55,flut:2,aB:-1.1,eB:-.3}),shot({lean:-.2,ox:-2,aF:A-.1,eF:.15,ba:-PI/2+.2,drw:0,lF:.3,lB:-.5,cape:.6,flut:3,aB:-.7,eB:.3})];
 commonRows(o=>draw(Object.assign({ba:o.down?.1:-PI/2+.6},o)),base,rows);
 const post=R=>{for(const s of ['','B']){const st=(k,a,len,w)=>{const g=R[k+s][1];if(!g.tip)return;streak(g,g.tip[2]+2,g.tip[3],a,len,w)};st('s1',-.02,34,3);st('s2',-.36,32,3);st('s3',.18,32,3);st('heavy',-.12,44,5)}};
 return {PAL,order:ORDER,rows,post,trail:null,acc:0x8ad0ff};
}

// ================= ISOLDE · frost mage · ice =================
function robeRows(cfg){return function(back){const {blob,seg,poly,put,body}=K_,PI=Math.PI,PAL=cfg.PAL;
 function draw(q){const {g,hx,hy,P,limb,sh,shB}=body(q);
  const foot=(a,b,dx)=>limb([hx+dx,hy-1],a,-b,11,11,5,AD,false)[1];
  const rs=q.curl?1:.5,fF=foot((q.lF??.2)*rs,(q.kF??.12)*rs,2),fB=foot((q.lB??-.15)*rs,(q.kB??.1)*rs,-2);
  const mantle=over=>{if(q.curl)return;const cl=q.cape||0,f=q.flut||0,bot=hy-2-cl*3,x0=over?hx+7:hx+3,x1=hx-9-cl*9;const pts=[over?P(6,-19):P(3,-19),[x0,bot]];for(let i=0;i<=5;i++){const u=i/5;pts.push([x0+(x1-x0)*u,bot-3*u*cl+(i%2?-2:1)+Math.sin(f+i*2)*1])}pts.push(P(-8,-17));poly(g,pts,CR)};
  cfg.behind&&!back&&cfg.behind(g,q,P,hx,hy);
  if(!back)mantle(false);
  // boots under the hem
  for(const f of [fB,fF])blob(g,f[0]+1.5,f[1]-.5,3,1.8,LR);
  // back arm
  {const [, hb]=limb(shB,q.aB??-.1,q.eB??.3,8,8,4,CR);blob(g,hb[0],hb[1],1.7,1.7,TR,false)}
  // robe skirt follows the legs and flares with motion
  const hem=Math.min(fF[1],fB[1])-2.5,fl=(q.cape||0)*3,w=P(-5,-4),w2=P(6,-4);const sk=[P(-6,-8),P(7,-8),w2,[Math.max(fF[0],fB[0])+4,hem-1]];
  const n=8,xa=Math.max(fF[0],fB[0])+4,xb=Math.min(fF[0],fB[0])-5-fl;for(let i=0;i<=n;i++){const u=i/n,x=xa+(xb-xa)*u;sk.push([x,hem+cfg.hemJag(i,q)+Math.sin((q.flut||0)+i*1.3)*.8])}sk.push([xb-1,hem-6]);sk.push(w);poly(g,sk,AR);
  // trim + hem effect
  for(let i=0;i<=16;i++){const u=i/16,x=xa+(xb-xa)*u;put(g,x,hem-1+cfg.hemJag(Math.round(u*n),q)+Math.sin((q.flut||0)+u*n*1.3)*.8,cfg.trim)}
  if(!back){const a=P(2,-8);seg(g,a[0],a[1],(xa+xb)/2+3,hem,1,[cfg.trim2],false)}
  cfg.hemFx(g,q,xa,xb,hem,put);
  // bodice
  poly(g,[P(-6,-18),P(7,-18),P(5,-6),P(-4,-6)],AR);seg(g,...P(-5,-7),...P(6,-7),2,cfg.sash,false);
  if(back)mantle(true);
  cfg.head(g,q,P,back);
  // front arm + weapon
  const [e,hn]=limb(sh,q.aF??.3,q.eF??.25,8,8,4,CR);blob(g,hn[0],hn[1],1.8,1.8,TR,false);q.hand=hn;
  blob(g,sh[0]-1,sh[1],4.6,3.4,CR);
  cfg.weapon(g,q,hn);
  return g}
 const base={},pose=o=>Object.assign({},base,o),rows={};
 idleRun(draw,base,rows,cfg.idleRun);
 cfg.attacks(draw,pose,rows);
 commonRows(o=>draw(Object.assign(cfg.downW(o),o)),base,rows);
 const post=R=>{const {smear}=K_;for(const s of ['','B'])cfg.smears((k,a0,a1,r0,r1,dy)=>smear(R[k+s][1],44,37+(dy||0),r0,r1,a0,a1,cfg.hi))};
 return {PAL,order:ORDER,rows,post,trail:cfg.trail,acc:cfg.acc}}}

const staffDraw=(g,q,h,len,tipFx)=>{const {seg,put}=K_;const a=q.sw??-1.3,dx=Math.cos(a),dy=Math.sin(a);
 seg(g,h[0]-dx*14,h[1]-dy*14,h[0]+dx*len,h[1]+dy*len,2,SR,false);put(g,h[0]-dx*14,h[1]-dy*14,17);
 const t=[h[0]+dx*(len+3),h[1]+dy*(len+3)];tipFx(t,dx,dy);setTip(g,[h[0]+dx*(len-4),h[1]+dy*(len-4)],t)};

const buildIsoldeRows=robeRows({
 PAL:['','#07060c','#120f22','#1e1a38','#2e2a55','#463f78','#0b0a16','#141228','#201c3a','#2e2a50','#2a5a7a','#4aa0c8','#9fe6ff','#eaffff','#1e1a24','#3a3444','#6a6478','#aeb0c4','#8a8ac0','#221a24','#3a2c38','#4a4458','#8a86a0','#c4c4d8','#eef0fa','#c8e8f4'],
 trim:12,trim2:23,sash:[22,23],hi:13,acc:0x9fe6ff,trail:[.5,.85,1],
 hemJag:(i,q)=>0,
 hemFx:(g,q,xa,xb,hem,put)=>{const f=q.flut||0;for(let i=0;i<9;i++){const u=(i*.37+f*.11)%1,x=xa+(xb-xa)*u-2-u*6*(q.cape||0),y=hem+1+((i*7+Math.round(f*3))%3);put(g,x,y,i%3?11:13);if(i%2)put(g,x-1,y,10)}},
 behind:(g,q,P)=>{const {poly}=K_;poly(g,[P(-3,-30),P(2,-29),P(-1,-14),P(-7,-13),P(-6,-22)],[21,21,22,23])},
 head:(g,q,P,back)=>{const {poly,put,seg}=K_;
  poly(g,[P(-5,-30),P(3,-32),P(7,-28),P(7,-21),P(3,-19),P(-5,-20)],[21,21,22,23]);
  if(!back){poly(g,[P(3,-26.5),P(7.5,-25.5),P(7,-21),P(3.5,-19.8)],[23,24,24,24],false);put(g,...P(5.5,-24),2);put(g,...P(6.5,-24),12);put(g,...P(6,-21.5),22);seg(g,...P(2,-28),...P(2.5,-20),1.2,[21,22],false)}
  else poly(g,[P(-5,-29),P(3,-31),P(3,-15),P(-7,-14)],[21,21,22,23]);
  [[-3,3],[0,5],[3,4],[5,2]].forEach(([x,h])=>{const b=P(x,-31),t=P(x+.6,-31-h);seg(g,b[0],b[1],t[0],t[1],1.4,[11,12,13],false);put(g,t[0],t[1],13)})},
 weapon:(g,q,h)=>{const {poly,put}=K_;staffDraw(g,q,h,24,(t,dx,dy)=>{const px=-dy,py=dx;poly(g,[[t[0]+dx*5,t[1]+dy*5],[t[0]+px*2.6,t[1]+py*2.6],[t[0]-dx*4,t[1]-dy*4],[t[0]-px*2.6,t[1]-py*2.6]],RR);put(g,t[0]+dx*6,t[1]+dy*6,13);put(g,t[0]-px*3.6+dx,t[1]-py*3.6+dy,12)})},
 idleRun:{idle:i=>({aF:.15,eF:-.05,sw:-1.32+i*.01}),run:s=>({aF:.2+s*.1,eF:.2,sw:-.9})},
 attacks:(draw,pose,rows)=>{
  rows.s1=[draw(pose({lean:-.12,aF:.0,eF:.6,sw:-2.2,aB:.2,lF:.2,lB:-.3,cape:.2})),draw(pose({lean:.2,cr:2,aF:1.45,eF:.05,sw:-.1,aB:.6,lF:.5,kF:.2,lB:-.45,cape:.45,flut:1})),draw(pose({lean:.26,cr:2,aF:1.2,eF:.1,sw:.25,aB:.7,lF:.5,kF:.2,lB:-.45,cape:.55,flut:2}))];
  rows.s2=[draw(pose({lean:.12,cr:3,aF:.5,eF:.2,sw:.9,aB:.3,lF:.4,kF:.4,lB:-.4,cape:.3,flut:1})),draw(pose({lean:-.08,aF:2.4,eF:.05,sw:-1.0,aB:.4,lF:.35,lB:-.3,cape:.35,flut:2})),draw(pose({lean:-.14,aF:2.8,eF:.05,sw:-1.45,aB:.2,lF:.25,lB:-.25,cape:.25,flut:3}))];
  rows.s3=[draw(pose({lean:-.2,cr:2,aF:2.9,eF:.1,sw:-2.0,aB:.5,lF:.3,lB:-.4,cape:.25})),draw(pose({lean:.3,cr:4,aF:1.5,eF:.1,sw:.5,aB:.9,lF:.65,kF:.25,lB:-.55,cape:.6,flut:2})),draw(pose({lean:.34,cr:5,aF:1.2,eF:.2,sw:1.0,aB:.9,lF:.65,kF:.35,lB:-.55,cape:.6,flut:3}))];
  rows.heavy=[draw(pose({lean:-.25,cr:1,aF:3.05,eF:.05,sw:-1.62,aB:-.4,eB:-.6,lF:.3,lB:-.4,cape:.25})),draw(pose({lean:.3,cr:3,aF:1.6,eF:0,sw:-.02,aB:1,lF:.75,kF:.25,lB:-.6,cape:.7,flut:2})),draw(pose({lean:.4,cr:5,aF:1.25,eF:.1,sw:.2,aB:1,lF:.8,kF:.5,lB:-.7,kB:.3,cape:.9,flut:4}))]},
 downW:o=>({sw:o.curl?-.2:o.down?.3:-1.0}),
 smears:sm=>{sm('s1',-2.1,.0,24,32,2);sm('s2',.9,-1.1,24,31);sm('s3',-2.0,.9,24,33,2);sm('heavy',-1.6,.2,26,35,2)}});

// ================= ASHKA · fire mage · ember =================
const buildAshkaRows=robeRows({
 PAL:['','#080404','#140a0a','#241212','#381a18','#52282a','#0c0606','#170c0b','#241312','#341b19','#6a1a08','#c8480e','#ff8a2a','#ffd890','#1e1814','#3a2e24','#6a5236','#a88a5a','#9a6a5a','#2a1a14','#46281c','#1c1414','#3a2a26','#5e463c','#86695a','#3a3030'],
 trim:10,trim2:11,sash:[10,11],hi:13,acc:0xff8a2a,trail:[1,.5,.15],
 hemJag:(i,q)=>(i%3===1?2:i%3===2?-1:0),
 hemFx:(g,q,xa,xb,hem,put)=>{const f=q.flut||0;for(let i=0;i<10;i++){const u=(i*.29+f*.07)%1,x=xa+(xb-xa)*u,y=hem-((i*5+Math.round(f*2))%4);put(g,x,y,i%4===0?13:i%2?12:11)}for(let i=0;i<4;i++){const u=(i*.41+f*.13)%1;put(g,xa+(xb-xa)*u-1,hem-6-i*2,25)}},
 behind:null,
 head:(g,q,P,back)=>{const {poly,put,seg,blob}=K_;
  poly(g,[P(-6,-29),P(1,-33),P(6,-30),P(8.5,-23),P(7,-18.5),P(-5,-18),P(-7,-23)],CR);
  if(!back){poly(g,[P(3,-28),P(8,-26.5),P(8,-21),P(4,-19.5)],[21,22,23,24],false);seg(g,...P(4.5,-25),...P(8,-24.5),1,[12,13],false);put(g,...P(6,-21.5),11);
   put(g,...P(3,-30),22);put(g,...P(2,-31),23)}
  else{seg(g,...P(-4,-28),...P(2,-21),1,[7,7],false)}
  // horn-like hood points
  poly(g,[P(-5,-30),P(0,-32.5),P(-8,-35)],CR)},
 weapon:(g,q,h)=>{const {seg,blob,put}=K_;const a=q.cen??Math.PI/2,cl=13,dx=Math.cos(a),dy=Math.sin(a);
  for(let i=0;i<=cl;i+=2)put(g,h[0]+dx*i,h[1]+dy*i,16);
  const c=[h[0]+dx*(cl+2.5),h[1]+dy*(cl+2.5)];blob(g,c[0],c[1],3.3,3,SR);seg(g,c[0]-3,c[1]-1,c[0]+3,c[1]-1,1,[17],false);
  put(g,c[0]-1,c[1],12);put(g,c[0]+1,c[1]+1,13);put(g,c[0],c[1]+1,11);put(g,c[0]+1,c[1]-.5,12);
  const f=q.flut||0;for(let i=0;i<4;i++){put(g,c[0]+Math.sin(f+i)*1.5-i*.6,c[1]-4-i*2,i<2?12:25)}
  setTip(g,[h[0]+dx*(cl-3),h[1]+dy*(cl-3)],c)},
 idleRun:{idle:i=>({aF:.25,eF:.1,cen:Math.PI/2+Math.sin(i*Math.PI/2)*.15,flut:i*1.6}),run:(s,ph)=>({aF:-.2+s*.2,eF:.4,cen:Math.PI/2+.6+s*.3,flut:ph*2})},
 attacks:(draw,pose,rows)=>{const H=Math.PI/2;
  rows.s1=[draw(pose({lean:-.12,aF:-.3,eF:.3,cen:H+1.8,aB:.2,lF:.2,lB:-.3,cape:.2})),draw(pose({lean:.2,cr:2,aF:1.4,eF:.05,cen:-.15,aB:.6,lF:.5,kF:.2,lB:-.45,cape:.45,flut:1})),draw(pose({lean:.24,cr:2,aF:1.2,eF:.1,cen:.5,aB:.7,lF:.5,kF:.2,lB:-.45,cape:.55,flut:2}))];
  rows.s2=[draw(pose({lean:.12,cr:3,aF:.5,eF:.2,cen:H-.2,aB:.3,lF:.4,kF:.4,lB:-.4,cape:.3,flut:1})),draw(pose({lean:-.08,aF:2.4,eF:.05,cen:-1.6,aB:.4,lF:.35,lB:-.3,cape:.35,flut:2})),draw(pose({lean:-.14,aF:2.7,eF:.05,cen:-2.2,aB:.2,lF:.25,lB:-.25,cape:.25,flut:3}))];
  rows.s3=[draw(pose({lean:-.2,cr:2,aF:2.9,eF:.1,cen:-2.6,aB:.5,lF:.3,lB:-.4,cape:.25})),draw(pose({lean:.3,cr:4,aF:1.5,eF:.1,cen:.3,aB:.9,lF:.65,kF:.25,lB:-.55,cape:.6,flut:2})),draw(pose({lean:.34,cr:5,aF:1.2,eF:.2,cen:1.0,aB:.9,lF:.65,kF:.35,lB:-.55,cape:.6,flut:3}))];
  rows.heavy=[draw(pose({lean:-.25,cr:1,aF:3.05,eF:.05,cen:-1.7,aB:-.4,eB:-.6,lF:.3,lB:-.4,cape:.25})),draw(pose({lean:.3,cr:3,aF:1.6,eF:0,cen:-.05,aB:1,lF:.75,kF:.25,lB:-.6,cape:.7,flut:2})),draw(pose({lean:.4,cr:5,aF:1.25,eF:.1,cen:.4,aB:1,lF:.8,kF:.5,lB:-.7,kB:.3,cape:.9,flut:4}))]},
 downW:o=>({cen:o.curl?.3:Math.PI/2+.3}),
 smears:sm=>{sm('s1',-2.4,-.1,22,31,2);sm('s2',1.0,-1.5,22,30);sm('s3',-2.4,.6,22,32,2);sm('heavy',-1.7,.3,24,34,2)}});

return {kit:pxKit,vael:()=>heroSet(buildVaelRows),wren:()=>heroSet(buildWrenRows),isolde:()=>heroSet(buildIsoldeRows),ashka:()=>heroSet(buildAshkaRows)};
})();
if(typeof module!=='undefined')module.exports={SPRITE_BUILDERS};
