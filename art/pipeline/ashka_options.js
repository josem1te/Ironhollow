// trial Ashkas: patch(html, 'A'|'B'|'C'|'0'). Never loaded by the game
module.exports=(s,v)=>{if(v==='0')return s;const a=s.indexOf('const buildAshkaRows=robeRows({'),e=s.indexOf('return {kit:pxKit',a);let h=s.slice(0,a),m=s.slice(a,e),t=s.slice(e);
 const r=(x,y)=>{if(m.split(x).length!==2)throw Error('patch '+(m.split(x).length-1)+' '+x.slice(0,60));m=m.replace(x,()=>y)};
 const PAL=o=>{const i=m.indexOf("PAL:["),j=m.indexOf(']',i),p=eval(m.slice(i+4,j+1));for(const k in o)p[k]=o[k];m=m.slice(0,i)+'PAL:'+JSON.stringify(p)+m.slice(j+1)};
 // B trails with the cape below the shoulders; fl = one pixel flame (x,y base, h height, w half width, s sway)
 const L="const {seg,poly,put,blob}=K_,f=q.flut||0,k=(q.cape||0)*8,B=(x,y)=>{const a=P(x,y);return[a[0]-k*Math.max(0,y+18)/26,a[1]]},L=(x0,y0,x1,y1,w,c)=>seg(g,...B(x0,y0),...B(x1,y1),w,[c,c],false),fl=(x,y,h,w,s,hot,ln)=>{const b=B(x,y),tx=Math.sin(f*1.3+s)*2-k*.35+(ln||0);const T=(u,W,c)=>poly(g,[[b[0]-W,b[1]-h*.18],[b[0]-W*.7,b[1]+1],[b[0]+W*.7,b[1]+1],[b[0]+W,b[1]-h*.22],[b[0]+tx*u+.4,b[1]-h*u]],[c,c,c,c],false);T(1,w,11);T(.72,w*.66,12);if(hot)T(.42,w*.4,13)};";
 // all three: ash and charcoal robes, pale gold fire, a bigger censer
 PAL({2:'#1a1718',3:'#322d2e',4:'#544c4b',5:'#8a7f7a',6:'#141112',7:'#282324',8:'#463f3e',9:'#7c716c',10:'#8a4a14',11:'#e39a2e',12:'#ffd272',13:'#fff5d4',14:'#1c1a1e',15:'#3c383e',16:'#767078',17:'#b8b0b0',18:'#b8a898',25:'#6a6260'});
 r("cl=13,","cl=14,");r("blob(g,c[0],c[1],3.3,3,SR);seg(g,c[0]-3,c[1]-1,c[0]+3,c[1]-1,1,[17],false);","blob(g,c[0],c[1],4.6,4.2,SR);seg(g,c[0]-4,c[1]-2,c[0]+4,c[1]-2,1,[17],false);blob(g,c[0],c[1]+.6,2.4,1.6,[11,12,12,13],false);");
 const hooks=x=>r("behind:null,","behind:null,"+x);
 if(v==='A'){ // The Censer: a great iron censer chained to her back, fire in its slots, smoke rising
  const cen="const cen=()=>{const c=[0,-6];"
   +"for(let i=0;i<7;i++){const u=(i/7+f*.09)%1,y=-26-u*22,x=Math.sin(u*7+f*.5)*(2+u*4);blob(g,...B(x,y),3.6*(1-u*.6),3*(1-u*.6),[25,25,25,18],false)}"
   +"L(-7,-20,-3,-15,1.4,17);L(8,-20,3,-15,1.4,17);blob(g,...B(0,-5),13,11.5,[14,15,15,16]);poly(g,[B(-7,-14),B(-3,-18),B(0,-26),B(3,-18),B(7,-14)],[15,16,16,17]);"
   +"for(let i=0;i<5;i++){const x=-8+i*4,h=6.8-Math.abs(x)*.42;L(x,-4-h,x,-4+h,2.6,11);L(x,-4-h*.7,x,-4+h,1.4,Math.round(i+f)%2?12:13)}"
   +"for(let i=-12;i<12;i++){const y=q=>-3.5+Math.sqrt(1-q*q/169)*2.4;L(i,y(i),i+1,y(i+1),1.4,17)}L(0,6,0,10,3,16);put(g,...B(0,11.5),12);put(g,...B(0,12.5),11)};";
  hooks("under:(g,q,P,back)=>{if(!back){"+L+cen+"cen()}},over:(g,q,P,back)=>{if(back){"+L+cen+"cen()}},");
 }
 if(v==='B'){ // The Pyre: she carries her own stakes on her back, each one burning at the tip
  const py="const py=()=>{for(const [x,y,s] of [[-19,-28,1],[19,-31,4],[-13,-42,2],[6,-39,3],[13,-46,5],[-4,-49,0]]){const x0=x*.14,y0=2;L(x0,y0,x,y,3.4,19);L(x0+.6,y0,x+.5,y,1.4,20);const n=3;for(let i=0;i<n;i++){const u=.8+i*.08;put(g,...B(x0+(x-x0)*u,y0+(y-y0)*u),i%2?11:12)}fl(x,y,11,3.6,s*1.7,true)}L(-5,-7,6,-7,2.4,16);L(-5,-9.4,6,-5,1.2,17);L(-4,-2,5,-2,1.8,16)};";
  hooks("under:(g,q,P,back)=>{if(!back){"+L+py+"py()}},over:(g,q,P,back)=>{if(back){"+L+py+"py()}},");
 }
 if(v==='C'){ // The Wick: no hood; her hair is one long pale flame
  hooks("top:(g,q,P,back)=>{"+L
   +"if(back){blob(g,...B(1,-25),7,7.4,[11,11,12,12],false);fl(-6,-20,13,4.4,1,false,-9);fl(7,-21,12,4,4,false,8);fl(-5,-24,19,5,2,false,-8);fl(5.5,-24,18,4.8,3,false,7);fl(0,-24,25,5.6,0,true,-3);fl(-3,-19,17,4.4,5,true,-6);fl(4,-19,16,4.2,2,true,5);fl(0,-13,13,4.6,4,true,1)}"
   +"else{poly(g,[B(3,-28),B(8,-26.5),B(8,-21),B(4,-19.5)],[22,23,24,24],false);seg(g,...P(4.5,-25),...P(8,-24.5),1,[13,13],false);fl(-6,-19,14,4.4,1,false,-9);fl(-5,-23,19,5,2,true,-8);fl(0,-27,21,5,0,true,-4);fl(4,-28,14,3.4,3,true,3);fl(-4,-16,12,3.4,4,true,-4)}"
   +"L(-8,-17.5,9,-17.5,4,8);L(-7,-19,8,-19,1.4,9)},");
  r("poly(g,[P(-5,-30),P(0,-32.5),P(-8,-35)],CR)}","}");
 }
 return h+m+t}
