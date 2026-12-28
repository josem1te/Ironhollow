// scratch-only Wren variants: patch(html, 'A'|'B'|'C'|'0')
module.exports=(s,v)=>{const a=s.indexOf('function buildWrenRows(back)'),e=s.indexOf("const base={},pose=o=>",a);let h=s.slice(0,a),m=s.slice(a,e),t=s.slice(e);if(v==='0')return s;
 const r=(x,y)=>{if(m.split(x).length!==2)throw Error('patch '+m.split(x).length+' '+x.slice(0,60));m=m.replace(x,()=>y)};
 const PAL=o=>{const i=m.indexOf("const PAL=["),j=m.indexOf(']',i),p=eval(m.slice(i+10,j+1));for(const k in o)p[k]=o[k];m=m.slice(0,i)+'const PAL='+JSON.stringify(p)+m.slice(j+1)};
 const wave="+capeAdj(i,u);pts.push([x,y])}",hood="  poly(g,[P(-6,-29),P(1,-33),P(6,-30),P(8.5,-24),P(7,-19),P(-5,-18),P(-7,-23)],CR);",over="  if(back){cloak(true);quiver()}\n";
 const L="const L=(x0,y0,x1,y1,w,c)=>seg(g,...P(x0,y0),...P(x1,y1),w,[c,c],false);";
 // every version: a taller, thicker bow with a bright string
 r("x=h[0]+ux*13*s-nx*(4+d*2)*s*s,y=h[1]+uy*13*s-ny*(4+d*2)*s*s","x=h[0]+ux*17*s-nx*(5+d*2)*s*s,y=h[1]+uy*17*s-ny*(5+d*2)*s*s");
 r("seg(g,pr[0],pr[1],x,y,2.2,SR,false)","seg(g,pr[0],pr[1],x,y,3,SR,false)");
 if(v==='A'){ // The Stormcaller: long storm-grey cloak, a lightning bolt down the back, wind-torn hem
  PAL({2:'#1a2128',3:'#2e3a44',4:'#4a5b68',5:'#7890a0',6:'#121822',7:'#263242',8:'#40526a',9:'#6b84a0',18:'#a8c4d8',25:'#dfeaf2'});
  r("bot=Math.min(76,hy+10","bot=Math.min(77,hy+15");r("y=bot-4*u*cl+(i%2?-3:1)","y=bot-6*u*cl+(i%2?-8-(i%4)*1.5:2)");
  r(over,"  if(back){cloak(true);if(!q.curl&&!capeNone()){const k=(q.cape||0)*5,B=(x0,y0,x1,y1,w,c)=>{const p=P(x0,y0),z=P(x1,y1);seg(g,p[0]-k*(y0+18)/26,p[1],z[0]-k*(y1+18)/26,z[1],w,[c,c],false)};"
   +"B(5,-15,-1,-6,3.6,11);B(-1,-6,4,-5,3,11);B(4,-5,-3,8,3,11);B(5,-15,-1,-6,2.2,12);B(-1,-6,4,-5,2,13);B(4,-5,-3,8,1.4,12);B(4,-13,1,-8,1,13)}quiver()}\n");
  r(hood,hood+L+"L(-6,-29,1,-33,1.4,9);L(1,-33,6,-30,1.4,9);");
 }
 if(v==='B'){ // The Antlered: antlers, fur mantle, moss cloak, bone bow
  PAL({2:'#1c2016',3:'#333a26',4:'#525c3c',5:'#7e8a5c',6:'#121a10',7:'#26301f',8:'#404e34',9:'#687a52',14:'#241a12',15:'#4c3824',16:'#80623e',17:'#b8946a',18:'#b0c498',25:'#f0e4c4'});
  r("y=bot-4*u*cl+(i%2?-3:1)","y=bot-4*u*cl+(i%2?-5:1)");
  r("seg(g,pr[0],pr[1],x,y,3,SR,false)","seg(g,pr[0],pr[1],x,y,3,[16,17,25,25],false)");
  r(hood,"  if(!q.curl){"+L+"L(-10,-18,11,-18,5.4,15);L(-9,-19.5,10,-19.5,3,16);for(let i=0;i<8;i++)L(-9+i*2.7,-17,-10+i*2.7,-12.5-(i%2),1.8,i%2?16:17)}\n"+hood
   +L+"for(const s of [-1,1]){const X=s<0?-2:4;L(X,-31,X+s*6,-38,3,17);L(X+s*6,-38,X+s*7,-46,2.6,17);L(X+s*3.5,-35,X+s*10,-37,2,17);L(X+s*6.4,-41,X+s*11.5,-43,1.8,17);L(X+s*6,-39,X+s*2.5,-44,1.8,17);"
   +"L(X,-31.6,X+s*6,-38.6,1.4,25);L(X+s*6,-38,X+s*7,-46,1.4,25);L(X+s*3.5,-35.4,X+s*10,-37.4,1,25);L(X+s*6.4,-41.4,X+s*11.5,-43.4,1,25)}");
 }
 if(v==='C'){ // The Nightbird: feather mantle flaring from the shoulders, two long tails, glowing feather tips
  PAL({2:'#1a1c28',3:'#2c3044',4:'#474e6a',5:'#757f9e',6:'#0e101a',7:'#1e2438',8:'#36405e',9:'#6474a0',18:'#9aa8cc',25:'#dfe6f6'});
  r("bot=Math.min(76,hy+10","bot=Math.min(77,hy+15");
  r("y=bot-4*u*cl+(i%2?-3:1)","y=bot-5*u*cl-Math.max(0,1-Math.abs(u-.5)*3.2)*15+(i%2?-2:1)");
  const W="{const k=(q.cape||0)*5;const w=(sd)=>{const X=sd<0?-3:5,Q=(x,y)=>{const p=P(X+sd*x,y);p[0]-=k*Math.max(0,(y+20)/30);return p};const Z=(x0,y0,x1,y1,wd,c)=>seg(g,...Q(x0,y0),...Q(x1,y1),wd,[c,c],false);"
   +"poly(g,[Q(0,-19),Q(6,-25),Q(10.5,-22),Q(12.5,-10),Q(11.5,3),Q(8,17),Q(5.5,9),Q(3,11),Q(1,0)],[7,7,8,8]);Z(1,-19,6,-24.5,2,9);Z(6,-24.5,10,-21.5,1.6,9);Z(10,-21,12,-10,1,9);"
   +"Z(8.5,-14,11,2,1,6);Z(5.5,-14,7.6,14,1,6);Z(3,-13,4,8,1,6);Z(11.6,-2,11.2,3,1.4,13);Z(8.6,11,8,17,1.6,13);Z(4,6,3.2,11,1.4,12)};if(!q.curl){w(-1);w(1)}}";
  r(over,"  if(back){cloak(true);"+W+L+"quiver()}\n");
  r("  if(!back){cloak(false);quiver()}","  if(!back){"+W+"cloak(false);quiver()}");
  r(hood,hood+L+"L(1,-33,-7,-33,3,8);L(-5,-33,-11,-30.5,2.2,8);L(1,-34,-7,-34,1,9);L(-9,-31.5,-12,-30,1.2,13);if(!back){L(7,-25.5,12,-22,2.8,8);L(8,-26,12,-23,1,9)}");
 }
 return h+m+t}
