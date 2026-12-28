// scratch-only Vael variants: patch(html, 'A'|'B'|'C'|'0')
module.exports=(s,v)=>{const a=s.indexOf('function buildVaelRows(back)'),e=s.indexOf('function buildWrenRows(back)');let h=s.slice(0,a),m=s.slice(a,e),t=s.slice(e);
 const r=(x,y)=>{if(m.split(x).length!==2)throw Error('patch '+m.split(x).length+' '+x.slice(0,60));m=m.replace(x,()=>y)};
 const PAL=o=>{const i=m.indexOf("const PAL=["),j=m.indexOf(']',i),p=eval(m.slice(i+10,j+1));for(const k in o)p[k]=o[k];m=m.slice(0,i)+'const PAL='+JSON.stringify(p)+m.slice(j+1)};
 const capeEnd="seg(g,...P(-4,-17),hx-6-cl*9,bot-5,1,[6,6],false)}};",body="  if(back)cape(true);\n",plate="  if(!back)poly(g,[P(-3,-16),P(6,-16),P(4,-7),P(-1,-7)],[3,4,5,5]);";
 const pau="  blob(g,sh[0]+1,sh[1],6.4,4.6,AR);blob(g,sh[0]+2,sh[1]+4,5.2,3.6,AR);blob(g,sh[0]+2.6,sh[1]+7.2,4,2.8,AR);seg(g,sh[0]-4,sh[1]-2,sh[0]+6,sh[1]-3,1,[5,5],false);";
 if(v==='A'){PAL({2:'#1c1a24',3:'#35323f',4:'#565264',5:'#8d889c',6:'#120e16',7:'#231c2a',8:'#352b3c',9:'#4a3e52',10:'#6a5c46',11:'#a8956e',12:'#ddcfa6',13:'#fff6d8',18:'#c9c2d4',21:'#8f8062',24:'#c8b98e',25:'#f2e7c4'});
  r("y=bot-5*u*cl+(i%2?-4:1)","y=bot-5*u*cl+(i%2?-6-(i%4)*1.5:2)");
  r(capeEnd,capeEnd.slice(0,-2)+`if(over){const k=cl*4,E=(x,y)=>{const p=P(x,y);return[p[0]-k,p[1]]},L=(x0,y0,x1,y1,w,c)=>seg(g,...E(x0,y0),...E(x1,y1),w,[c,c],false);
    ['2.........2','22...1...22','22...1...22','222.....222','222.2.1.222','22222.22222','22222.22222','...........','11111111111'].forEach((w,j)=>[...w].forEach((c,i)=>{if(c!=='.'){const p=E(-10.5+i,-13+j);put(g,p[0],p[1],c==='2'?25:24)}}))}}};`.replace('}}};','}};'));}
 if(v==='B'){PAL({2:'#17131a',3:'#2b2530',4:'#453c48',5:'#75687a',6:'#0e0a10',7:'#1c151c',8:'#2c212a',9:'#403038',10:'#7a3408',11:'#d8700e',12:'#ffb03a',13:'#fff0b0',18:'#a89aa6',21:'#a84a08',24:'#ff9a24',25:'#ffe890'});
  // cape torn open: two long strips either side of a cracked, glowing back plate
  r(body,"  if(back&&!q.curl&&!capeNone()){const cl=q.cape||0,f=q.flut||0,bt=Math.min(78,hy+20-cl*7);poly(g,[P(-7,-18),P(8,-18),P(6.5,1),P(-6,1)],AR);"
   +"const L=(x0,y0,x1,y1,w,c)=>seg(g,...P(x0,y0),...P(x1,y1),w*1.25,[c,c],false);L(1,-17,-1,-12,2.6,21);L(-1,-12,2,-7,2.8,21);L(2,-7,0,-1,2.4,21);L(-1,-12,-5,-9,2,21);L(2,-7,6,-10,2,21);L(2,-7,5,-3,1.8,21);"
   +"L(1,-17,-1,-12,1.2,24);L(-1,-12,2,-7,1.4,25);L(2,-7,0,-1,1.1,24);L(-1,-12,-5,-9,1,24);L(2,-7,6,-10,1,24);L(2,-7,5,-3,1,24);"
   +"const st=(xa,xb,off)=>{const p=[P(xa,-18),P(xb,-18)],n=4,x0=hx+xb+off-cl*10,x1=hx+xa+off-cl*14;p.push([x0,bt-5]);for(let i=0;i<=n;i++){const u=i/n;p.push([x0+(x1-x0)*u,bt+(i%2?-7:1)+Math.sin(f+i*1.7)*1.5])}p.push([x1-1,hy-4-cl*6]);poly(g,p,CR);for(let i=0;i<=n;i+=2){const u=i/n;put(g,x0+(x1-x0)*u,bt+Math.sin(f+i*1.7)*1.5-1,24);put(g,x0+(x1-x0)*u,bt+Math.sin(f+i*1.7)*1.5-2,21)}};st(-10,-7,-3);st(7.5,9.5,2)}\n");
  r(plate,plate+"if(!back){const L=(x0,y0,x1,y1,c)=>seg(g,...P(x0,y0),...P(x1,y1),1.2,[c,c],false);L(2,-16,1,-12,24);L(1,-12,4,-9,25);L(4,-9,2,-5,24);L(1,-12,-3,-10,21)}");
  r("put(g,t[0],t[1],17)})}","put(g,t[0],t[1],25);put(g,t[0],t[1]+1,24)})}");}
 if(v==='C'){PAL({2:'#1b1c25',3:'#343744',4:'#565b6c',5:'#8f97aa',6:'#100c14',7:'#1f1826',8:'#30263a',9:'#453850',18:'#b4bccc',15:'#4e505c',16:'#8e909c',17:'#dcdce6',21:'#2c2622',22:'#4e443c',23:'#7c6e60',24:'#a89a88'});
  r("poly(g,[P(-8,-18),P(9,-18),P(6,-2),P(-5,-2)],AR);","poly(g,[P(-11,-19),P(12,-19),P(8,-1),P(-7,-1)],AR);");
  r(pau,"  for(const [o,s] of [[shB,-1],[sh,1]]){const X=o[0]+(s>0?4:-6),Y=o[1];blob(g,X,Y,8.4,6,AR);blob(g,X+s*1,Y+5,7,4.4,AR);blob(g,X+s*1.6,Y+9,5.2,3.2,AR);seg(g,X-6,Y-3,X+6,Y-3.6,1.2,[5,18],false);seg(g,X+s*2,Y-5,X+s*5,Y-10,2.4,[4,5,17],false)}\n  if(capeK()==='class'&&!q.curl){seg(g,...P(-9,-18.5),...P(10,-18.5),4.6,[21,22,23,24]);for(const x of [-8,-5,-2,1,4,7])seg(g,...P(x,-17),...P(x-1,-13.5),1.6,[23,22],false)}");
  r("[P(-5,-31),P(7,-31),P(7.5,-21),P(5,-19.5),P(-4.5,-19.5)],AR);","[P(-6,-32),P(8,-32),P(8.5,-21),P(6,-19.5),P(-5.5,-19.5)],AR);");
  r("const [k,f]=limb([hx+dx,hy-1],a,-b,11,11,6,r);blob(g,k[0]+.8,k[1],2.6,2.4,r);","const [k,f]=limb([hx+dx*1.6,hy-1],a,-b,11,11,8,r);blob(g,k[0]+.8,k[1],3.6,3.2,r);");
  r("limb(sh,q.aF??.3,q.eF??.25,8,8,5,AR);blob(g,hn[0],hn[1],2.3,2.3,AR);","limb([sh[0]+3,sh[1]],q.aF??.3,q.eF??.25,8.5,8.5,7,AR);blob(g,hn[0],hn[1],3.2,3.2,AR);");
  r("x0=over?hx+9-cl*3:hx+3-cl*5,x1=over?hx-11-cl*14","x0=over?hx+12-cl*3:hx+3-cl*5,x1=over?hx-14-cl*14");
  r("const len=q.slen||34;seg(g,h[0]+dx*3,h[1]+dy*3,h[0]+dx*(len-6),h[1]+dy*(len-6),4,SR);seg(g,h[0]+dx*(len-7),h[1]+dy*(len-7),h[0]+dx*len,h[1]+dy*len,2.4,SR);","const len=(q.slen||34)+3;seg(g,h[0]+dx*3,h[1]+dy*3,h[0]+dx*(len-5),h[1]+dy*(len-5),7.4,SR);seg(g,h[0]+dx*(len-6),h[1]+dy*(len-6),h[0]+dx*len,h[1]+dy*len,4,SR);seg(g,h[0]+dx*3+px*3,h[1]+dy*3+py*3,h[0]+dx*(len-5)+px*3,h[1]+dy*(len-5)+py*3,1,[17,17],false);");}
 return h+m+t}
