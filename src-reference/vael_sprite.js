// Vael pixel-art sprite generator: draws every frame from shaded pixel primitives.
function buildVael(){
 const FW=96,FH=80,PI=Math.PI;
 const PAL=['', '#07050a',
  '#17131c','#27222e','#3a3443','#5a5368',      // 2-5 armor ramp (near-black, desaturated)
  '#0d0a10','#1a141f','#29202e','#3a2e40',      // 6-9 cape ramp
  '#4a0e18','#8e1c2c','#e0404e','#ff8f90',      // 10-13 crimson ramp
  '#24222a','#424049','#77757f','#b9b7c3',      // 14-17 steel ramp
  '#9089a8',                                     // 18 rim light
  '#2e1d14','#4a3020'];                          // 19-20 leather
 const AR=[2,3,4,5],AD=[2,2,3,4],CR=[6,7,8,9],RR=[10,11,12,13],SR=[14,15,16,17],LR=[19,20];
 const ramp=(r,n)=>r[Math.max(0,Math.min(r.length-1,Math.round((n+1)/2*(r.length-1))))];
 const put=(g,x,y,c)=>{if(x>=0&&y>=0&&x<FW&&y<FH&&c)g[y*FW+x]=c};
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
  const xs=pts.map(p=>p[0]),ys=pts.map(p=>p[1]),x0=Math.floor(Math.min(...xs)),x1=Math.ceil(Math.max(...xs)),y0=Math.floor(Math.min(...ys)),y1=Math.ceil(Math.max(...ys));
  const cx=(x0+x1)/2,cy=(y0+y1)/2,hw=Math.max(1,(x1-x0)/2),hh=Math.max(1,(y1-y0)/2);
  const ins=(px,py)=>{let c=false;for(let i=0,j=pts.length-1;i<pts.length;j=i++){const [xi,yi]=pts[i],[xj,yj]=pts[j];if((yi>py)!==(yj>py)&&px<(xj-xi)*(py-yi)/(yj-yi)+xi)c=!c}return c};
  for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++){if(!ins(x+.5,y+.5))continue;let c=ramp(r,-((x+.5-cx)/hw*.6+(y+.5-cy)/hh*.8)*1.1);
   if(edge&&(!ins(x+1.5,y+.5)||!ins(x-.5,y+.5)||!ins(x+.5,y+1.5)||!ins(x+.5,y-.5)))c=r[0];put(g,x,y,c)}}
 function smear(g,cx,cy,r0,r1,a0,a1){const st=a1>a0?1:-1,n=Math.ceil(Math.abs(a1-a0)*r1*1.6);for(let i=0;i<=n;i++){const a=a0+(a1-a0)*i/n,f=i/n;const rr1=r0+(r1-r0)*(.35+.65*Math.sin(f*Math.PI));for(let r=r0;r<=rr1;r+=.5){const x=Math.round(cx+Math.cos(a)*r),y=Math.round(cy+Math.sin(a)*r);if(x<0||y<0||x>=FW||y>=FH||g[y*FW+x]>1&&g[y*FW+x]!==13&&g[y*FW+x]!==17)continue;const e=(r-r0)/Math.max(1,rr1-r0);g[y*FW+x]=e>.5?12:e>.18?13:(f>.65?17:12)}}}
 function finish(g){
  const o=g.slice();
  for(let y=0;y<FH;y++)for(let x=0;x<FW;x++){if(g[y*FW+x])continue;const n=(x>0&&g[y*FW+x-1])||(x<FW-1&&g[y*FW+x+1])||(y>0&&g[(y-1)*FW+x])||(y<FH-1&&g[(y+1)*FW+x]);if(n)o[y*FW+x]=1}
  for(let y=0;y<FH;y++)for(let x=0;x<FW-1;x++){const c=o[y*FW+x];if((c===4||c===5||c===8||c===9)&&o[y*FW+x+1]===1)o[y*FW+x]=18}
  return o}
 function rotA(g,q){let x0=FW,y0=FH,x1=0,y1=0;for(let y=0;y<FH;y++)for(let x=0;x<FW;x++)if(g[y*FW+x]){x0=Math.min(x0,x);x1=Math.max(x1,x);y0=Math.min(y0,y);y1=Math.max(y1,y)}const px=Math.round((x0+x1)/2),py=Math.round((y0+y1)/2);let r=rotate(g,px,py,q);let my=0;for(let y=0;y<FH;y++)for(let x=0;x<FW;x++)if(r[y*FW+x])my=y;const sh=77-my;const o=new Uint8Array(FW*FH);for(let y=0;y<FH;y++)for(let x=0;x<FW;x++){const sy=y-sh;if(sy>=0&&sy<FH)o[y*FW+x]=r[sy*FW+x]}return o}
 function rotate(g,px,py,q){const o=new Uint8Array(FW*FH);for(let y=0;y<FH;y++)for(let x=0;x<FW;x++){const dx=x-px,dy=y-py;let sx,sy;
   if(q===1){sx=px+dy;sy=py-dx}else if(q===2){sx=px-dx;sy=py-dy}else{sx=px-dy;sy=py+dx}
   if(sx>=0&&sy>=0&&sx<FW&&sy<FH)o[y*FW+x]=g[sy*FW+sx]}return o}

 function draw(q){
  const g=new Uint8Array(FW*FH),hx=40+(q.ox||0),hy=55+(q.oy||0)+(q.cr||0),L=q.lean||0,cs=Math.cos(L),sn=Math.sin(L);
  const P=(x,y)=>[hx+x*cs-y*sn,hy+x*sn+y*cs];
  const sh=P(4,-16),shB=P(-4,-16),hd=P(1,-25);
  const limb=(o,a,b,l1,l2,w,r)=>{const k=[o[0]+Math.sin(a)*l1,o[1]+Math.cos(a)*l1],a2=a+b,e=[k[0]+Math.sin(a2)*l2,k[1]+Math.cos(a2)*l2];seg(g,o[0],o[1],k[0],k[1],w,r);seg(g,k[0],k[1],e[0],e[1],w-1,r);return [k,e]};
  const leg=(a,b,dx,r)=>{const [k,f]=limb([hx+dx,hy-1],a,-b,11,11,6,r);blob(g,k[0]+.8,k[1],2.6,2.4,r);blob(g,f[0]+2,f[1]-.5,4,2.2,r);return f};
  const sword=()=>{if(q.sw==null)return;const a=q.sw,dx=Math.cos(a),dy=Math.sin(a),px=-dy,py=dx,h=q.hand;
   seg(g,h[0]-dx*4,h[1]-dy*4,h[0]+dx*2,h[1]+dy*2,3,LR);blob(g,h[0]-dx*5,h[1]-dy*5,1.8,1.8,SR,false);
   seg(g,h[0]+dx*2-px*5,h[1]+dy*2-py*5,h[0]+dx*2+px*5,h[1]+dy*2+py*5,2,SR,false);
   const len=q.slen||34;seg(g,h[0]+dx*3,h[1]+dy*3,h[0]+dx*(len-6),h[1]+dy*(len-6),4,SR);seg(g,h[0]+dx*(len-7),h[1]+dy*(len-7),h[0]+dx*len,h[1]+dy*len,2.4,SR);
   seg(g,h[0]+dx*6,h[1]+dy*6,h[0]+dx*(len-9),h[1]+dy*(len-9),1,[11,12,12,13],false);
   for(let i=8;i<len-10;i+=7)put(g,Math.round(h[0]+dx*i),Math.round(h[1]+dy*i),13)};
  // cape (behind)
  if(!q.nocape){const cl=q.cape||0,f=q.flut||0,t=P(-5,-19),t2=P(4,-18),bot=Math.min(78,hy+21-cl*7),x0=hx+3-cl*5,x1=hx-12-cl*15;
   const pts=[t2,[x0,bot-3]];for(let i=0;i<=8;i++){const u=i/8,x=x0+(x1-x0)*u,y=bot-5*u*cl+(i%2?-4:1)+Math.sin(f+i*1.7)*1.5;pts.push([x,y])}pts.push([x1-2,hy-4-cl*6]);pts.push(P(-9,-14));pts.push(t);poly(g,pts,CR);
   seg(g,x0-1,bot-6,x1+3,bot-6-5*cl,1,[10,10,11,11],false)}
  const hold=()=>{const [e,hn]=limb(sh,q.aF??.3,q.eF??.25,8,8,5,AR);blob(g,hn[0],hn[1],2.3,2.3,AR);q.hand=hn};
  if(q.swBack){hold();sword()}
  leg(q.lB??-.15,q.kB??.1,-2,AD);
  blob(g,shB[0]-1,shB[1],5.2,4,AD);const [, hb]=limb(shB,q.aB??-.1,q.eB??.3,8,8,5,AD);blob(g,hb[0],hb[1],2.2,2.2,AD);
  poly(g,[P(-8,-18),P(9,-18),P(6,-2),P(-5,-2)],AR);
  poly(g,[P(-3,-16),P(6,-16),P(4,-7),P(-1,-7)],[3,4,5,5]);
  seg(g,...P(-6,-3),...P(6,-3),2,LR,false);blob(g,...P(4,-3),1.4,1.2,SR,false);
  for(const fx of [-4,0,4])blob(g,...P(fx,1),2.4,3,AR);
  const tb=P(2,-3);seg(g,tb[0],tb[1],hx+2+(q.tab||0),hy+13,4,RR);
  leg(q.lF??.2,q.kF??.12,2,AR);
  // helm + crown
  poly(g,[P(-5,-31),P(7,-31),P(7.5,-21),P(5,-19.5),P(-4.5,-19.5)],AR);
  seg(g,...P(2,-26),...P(7.5,-26),2,[12,12,13,13],false);seg(g,...P(3,-23),...P(7,-23),1,[3,3],false);
  seg(g,...P(-5.5,-31.5),...P(7.5,-31.5),2,[3,4,5],false);
  [[-5,5],[-3,8],[-1,4],[1,10],[3,5],[5,8],[7,4]].forEach(([x,h])=>{const b=P(x,-32),t=P(x,-32-h);seg(g,b[0],b[1],t[0],t[1],1.6,[3,4,5],false);put(g,Math.round(t[0]),Math.round(t[1]),17)});
  // pauldrons
  blob(g,sh[0]+1,sh[1],6.4,4.6,AR);blob(g,sh[0]+2,sh[1]+4,5.2,3.6,AR);blob(g,sh[0]+2.6,sh[1]+7.2,4,2.8,AR);seg(g,sh[0]-4,sh[1]-2,sh[0]+6,sh[1]-3,1,[5,5],false);
  if(!q.swBack){hold();sword()}
  return g}

 const base={};const pose=o=>Object.assign({},base,o);
 const sm=(g,a0,a1,r0,r1,dy)=>{smear(g,44,37+(dy||0),r0||20,r1||33,a0,a1);return g};
 const rows={};
 rows.idle=[0,1,2,3].map(i=>draw(pose({oy:i>1?1:0,aF:.35,eF:.2,sw:.78,aB:-.18,cape:.1,flut:i*1.5,lF:.22,lB:-.14})));
 rows.run=[0,1,2,3,4,5].map(i=>{const ph=i/6*PI*2,s=Math.sin(ph);return draw(pose({lean:.16,oy:-Math.round(Math.abs(s)*2),lF:s*.75,kF:Math.max(0,-s)*.9+.1,lB:-s*.75,kB:Math.max(0,s)*.9+.1,aF:-.35+s*.2,eF:.2,sw:2.35,aB:.3-s*.4,cape:.7+.15*Math.cos(ph),flut:ph*2,tab:-3}))});
 rows.s1=[draw(pose({lean:-.1,aF:-.2,eF:.3,sw:2.7,slen:32,swBack:true,aB:.2,lF:.2,lB:-.3,cape:.2,flut:0})),
  draw(pose({lean:.22,cr:2,aF:1.55,eF:.05,sw:-.08,aB:.7,lF:.55,kF:.2,lB:-.45,cape:.45,flut:1,tab:-2})),
  draw(pose({lean:.3,cr:2,aF:1.15,eF:.1,sw:.65,aB:.8,lF:.5,kF:.2,lB:-.45,cape:.55,flut:2,tab:-2}))];
 rows.s2=[draw(pose({lean:.15,cr:4,aF:.55,eF:.2,sw:1.4,slen:32,aB:.3,lF:.4,kF:.4,lB:-.4,cape:.3,flut:1})),
  draw(pose({lean:-.08,cr:1,aF:2.55,eF:.05,sw:-1.05,slen:31,aB:.4,lF:.35,lB:-.3,cape:.35,flut:2})),
  draw(pose({lean:-.16,aF:3.0,eF:.05,sw:-1.55,slen:30,aB:.2,lF:.25,lB:-.25,cape:.25,flut:3}))];
 rows.s3=[draw(pose({lean:-.22,cr:2,aF:3.0,eF:.1,sw:-2.35,slen:32,swBack:true,aB:.5,lF:.3,lB:-.4,cape:.25,flut:0})),
  draw(pose({lean:.3,cr:3,aF:1.65,eF:0,sw:.2,aB:.9,lF:.65,kF:.25,lB:-.55,cape:.6,flut:2,tab:-3})),
  draw(pose({lean:.38,cr:4,aF:1.05,eF:.1,sw:1.0,aB:.9,lF:.65,kF:.35,lB:-.55,cape:.6,flut:3,tab:-3}))];
 rows.atk=[
  draw(pose({lean:.22,cr:2,aF:1.55,eF:.05,sw:-.08,aB:.7,lF:.55,kF:.2,lB:-.45,cape:.45,flut:1,tab:-2})),
  draw(pose({lean:-.08,cr:1,aF:2.55,eF:.05,sw:-1.05,slen:31,aB:.4,lF:.35,lB:-.3,cape:.35,flut:2})),
  draw(pose({lean:.38,cr:4,aF:1.05,eF:.1,sw:1.0,aB:.9,lF:.65,kF:.35,lB:-.55,cape:.6,flut:3,tab:-3}))];
 rows.heavy=[
  draw(pose({lean:-.22,cr:2,aF:3.0,eF:.1,sw:-2.35,slen:32,swBack:true,aB:.5,lF:.3,lB:-.4,cape:.25,flut:0})),
  draw(pose({lean:.34,cr:3,aF:1.7,eF:0,sw:.05,aB:1,lF:.75,kF:.25,lB:-.6,cape:.7,flut:2,tab:-3})),
  draw(pose({lean:.46,cr:6,aF:.85,eF:.15,sw:1.3,aB:1.1,lF:.8,kF:.6,lB:-.7,kB:.3,cape:.95,flut:4,tab:-4}))];
 const crouch=draw(pose({lean:.55,cr:8,aF:.9,eF:.6,sw:1.75,slen:30,aB:.9,lF:1.1,kF:1.6,lB:.3,kB:1.6,cape:.5}));
 const curl=draw(pose({lean:1.0,cr:12,aF:1.6,eF:1.4,sw:null,aB:1.5,eB:1.4,lF:1.5,kF:2.4,lB:1.2,kB:2.4,cape:.2,nocape:false}));
 rows.roll=[crouch,rotA(curl,1),rotA(curl,2),draw(pose({lean:.35,cr:5,aF:.6,eF:.3,sw:1.2,aB:.5,lF:.6,kF:.9,lB:-.2,kB:.6,cape:.8,flut:2}))];
 rows.hurt=[draw(pose({lean:-.38,ox:-2,cr:1,aF:.9,eF:.5,sw:.2,aB:-.6,lF:.1,lB:-.35,cape:.1,flut:1})),draw(pose({lean:-.22,ox:-1,aF:.6,eF:.4,sw:.5,aB:-.4,lF:.15,lB:-.25,cape:.15,flut:2}))];
 const kneel=draw(pose({lean:.3,cr:10,aF:1.15,eF:.2,sw:1.45,slen:30,aB:.2,lF:1.4,kF:1.5,lB:-.2,kB:2.2,cape:.05,flut:0}));
 rows.death=[draw(pose({lean:-.42,ox:-2,cr:3,aF:.4,eF:.6,sw:.9,aB:-.8,lF:.2,lB:-.5,cape:.1})),kneel,rotA(draw(pose({lean:.6,cr:12,aF:.5,eF:.3,sw:1.6,slen:30,aB:.3,lF:1.2,kF:1.4,lB:-.2,kB:2,cape:.05})),3),rotA(draw(pose({lean:0,aF:.2,eF:.1,sw:.4,aB:-.1,lF:.1,lB:-.1,cape:.05})),3)];
 const order=['idle','run','s1','s2','s3','heavy','roll','hurt','death'],out={};
 for(const k of order)out[k]=rows[k].map(finish);
 sm(out.s1[1],-1.5,.35,27,33,4);sm(out.s2[1],1.1,-1.15,26,32);sm(out.s3[1],-2.3,.5,26,35);sm(out.heavy[1],-2.2,.35,27,36,2);
 return {FW,FH,PAL,order,rows:out};
}
if(typeof module!=='undefined')module.exports=buildVael;
