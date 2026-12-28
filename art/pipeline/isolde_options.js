// trial Isoldes: patch(html, 'A'|'B'|'C'|'0'). Never loaded by the game
module.exports=(s,v)=>{if(v==='0')return s;const one=(x,y)=>{if(s.split(x).length!==2)throw Error('patch '+(s.split(x).length-1)+' '+x.slice(0,60));s=s.replace(x,()=>y)};
 // shared hooks in robeRows (Ashka has none of them, so she doesn't change)
 one("bot=hy-2-cl*3+capeLen()*.5,x0=over?hx+7:hx+3,x1=hx-9-cl*9;","bot=hy-2-cl*3+capeLen()*.5+(cfg.mL||0),x0=(over?hx+7:hx+3)+(cfg.mW||0),x1=hx-9-cl*9-(cfg.mW||0);");
 one("  // back arm\n  {const [, hb]","  cfg.under&&!q.curl&&cfg.under(g,q,P,back);\n  // back arm\n  {const [, hb]");
 one("  if(back)mantle(true);\n  capeTop","  if(back)mantle(true);cfg.over&&!q.curl&&cfg.over(g,q,P,back,hy);\n  capeTop");
 one("else cfg.head(g,q,P,back);\n  // front arm","else cfg.head(g,q,P,back);cfg.top&&!q.curl&&cfg.top(g,q,P,back);\n  // front arm");
 const a=s.indexOf('const buildIsoldeRows=robeRows({'),e=s.indexOf('// ================= ASHKA',a);let h=s.slice(0,a),m=s.slice(a,e),t=s.slice(e);
 const r=(x,y)=>{if(m.split(x).length!==2)throw Error('patch '+(m.split(x).length-1)+' '+x.slice(0,60));m=m.replace(x,()=>y)};
 const PAL=o=>{const i=m.indexOf("PAL:["),j=m.indexOf(']',i),p=eval(m.slice(i+4,j+1));for(const k in o)p[k]=o[k];m=m.slice(0,i)+'PAL:'+JSON.stringify(p)+m.slice(j+1)};
 const L="const {seg,poly,put}=K_,L=(x0,y0,x1,y1,w,c)=>seg(g,...P(x0,y0),...P(x1,y1),w,[c,c],false),k=(q.cape||0)*8,B=(x0,y0,x1,y1,w,c)=>{const a=P(x0,y0),b=P(x1,y1);seg(g,a[0]-k*Math.max(0,y0+18)/26,a[1],b[0]-k*Math.max(0,y1+18)/26,b[1],w,[c,c],false)};";
 const hooks=x=>r("hemJag:(i,q)=>0,",x);
 // all three: a bigger crystal on the staff
 r("poly(g,[[t[0]+dx*5,t[1]+dy*5],[t[0]+px*2.6,t[1]+py*2.6],[t[0]-dx*4,t[1]-dy*4],[t[0]-px*2.6,t[1]-py*2.6]],RR)","poly(g,[[t[0]+dx*8,t[1]+dy*8],[t[0]+px*3.8,t[1]+py*3.8],[t[0]-dx*5,t[1]-dy*5],[t[0]-px*3.8,t[1]-py*3.8]],RR)");
 r("put(g,t[0]+dx*6,t[1]+dy*6,13)","put(g,t[0]+dx*9,t[1]+dy*9,13)");
 if(v==='A'){ // The Glacier: tall ice crown, shards bursting from the shoulders, ice climbing the robe
  PAL({2:'#0e1a2c',3:'#1a3048',4:'#2a4a66',5:'#4a7a98',6:'#0c1626',7:'#16283e',8:'#24405c',9:'#3c6484'});
  r("[[-3,3],[0,5],[3,4],[5,2]]","[[-4.5,5],[-1.8,10],[1,14],[3.6,8],[6,4]]");
  hooks("hemJag:(i,q)=>i%2?-2:1,"
   +"over:(g,q,P,back,hy)=>{"+L+"const tri=(a,b,c,k0,k1)=>{poly(g,[a,b,c],[k0,k0,k0,k0],false);const m=[(b[0]+c[0])/2,(b[1]+c[1])/2];seg(g,...m,...a,1.2,[k1,k1],false);put(g,...a,13)},sp=(x,y,X,Y,w)=>{const n=Math.hypot(X-x,Y-y),ux=(Y-y)/n*w,uy=-(X-x)/n*w;tri(P(X,Y),P(x+ux,y+uy),P(x-ux,y-uy),11,12)};"
   +"sp(-5,-16,-17,-17,2.4);sp(-4,-18,-15,-32,3.6);sp(6,-16,17,-20,2.6);sp(6,-18,13,-29,3);"
   +"if(back){const c=(x,y,w)=>{const a=P(x,y),b=P(x-w,16),d=P(x+w,16),z=f=>k*Math.max(0,f+18)/26;tri([a[0]-z(y),a[1]],[b[0]-z(14),b[1]],[d[0]-z(14),d[1]],11,12)};c(-5.5,3,2.4);c(6,0,2.4);c(2.4,5,2);c(-1.5,-8,2.8)}},");
 }
 if(v==='B'){ // The Frozen Saint: a broken rose-window halo of ice, pale vestments, one long glowing stole
  PAL({2:'#232a44',3:'#3d4868',4:'#64739a',5:'#9aaccc',6:'#1a2038',7:'#2e3858',8:'#4c5a84',9:'#7e90ba'});
  const halo="const hal=()=>{const c=[1,-29],R=14.5,n=30,pt=(a,r)=>[c[0]+Math.cos(a)*r,c[1]+Math.sin(a)*r];for(let i=0;i<n;i++){if(i>=2&&i<=3||i>=19&&i<=20)continue;const a=i/n*6.283,b=(i+1)/n*6.283,p=pt(a,R),z=pt(b,R);L(...p,...z,3.2,11)}for(let i=0;i<n;i++){if(i>=2&&i<=3||i>=19&&i<=20)continue;L(...pt(i/n*6.283,R+.4),...pt((i+1)/n*6.283,R+.4),1.3,i%5<3?12:13)}for(let i=0;i<8;i++){const a=i/8*6.283+.2;if(i!==4){L(...pt(a,R),...pt(a,R+5),1.8,12);const e=pt(a,R+5.4);put(g,...P(...e),13)}}};";
  hooks("hemJag:(i,q)=>0,mL:7,"
   +"under:(g,q,P,back)=>{if(back)return;"+L+halo+"hal()},"
   +"over:(g,q,P,back)=>{if(!back)return;"+L+"B(-1.5,-17,-1.5,14,6,10);B(-1.5,-17,-1.5,14,4,12);for(let y=-13;y<13;y+=8){B(-1.5,y,-1.5,y+4,1.4,10);B(-3,y+1.5,0,y+1.5,1.2,10)}},"
   +"top:(g,q,P,back)=>{if(!back)return;"+L+halo+"hal()},");
 }
 if(v==='C'){ // The Long Winter: a great white fur cloak and a frozen braid
  PAL({2:'#141a30',3:'#22304e',4:'#38507a',5:'#5c7eac',6:'#4a5468',7:'#8a96aa',8:'#bcc8d6',9:'#eef4fa'});
  hooks("hemJag:(i,q)=>0,mL:16,mW:5,"
   +"over:(g,q,P,back)=>{"+L+"L(-12,-16,13,-16,8,8);L(-11,-19.5,12,-19.5,3.4,9);for(let i=0;i<9;i++)L(-12+i*3,-14,-13+i*3,-9.5-(i%2)*2,2.6,i%2?9:7);"
   +"if(back){for(const [x,y] of [[-9,-4],[-5,2],[5,-3],[8,4],[-9,7],[2,8]]){B(x,y,x-1,y+3.5,1.4,7);B(x+1,y-1,x,y+2,1,9)}}},"
   +"top:(g,q,P,back)=>{if(!back)return;"+L+"B(0,-22,0,11,5.4,6);for(let i=0;i<6;i++){const y=-21+i*5.4;B(-1.6,y,.4,y+2.6,2.4,11);B(1.8,y,-.2,y+2.6,2.4,12);B(0,y+3.4,0,y+3.6,2.2,10)}B(0,11.5,0,13,3.4,13);B(0,14,0,17,2,12)},");
 }
 return h+m+t}
