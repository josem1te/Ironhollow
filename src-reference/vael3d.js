// ---------- 3D Vael v2 (stylized low-poly, 128px canvas-painted pixel textures) — alternate to sprite Vael
const V3PAL={a:['#17131c','#27222e','#3a3443','#5a5368'],c:['#0d0a10','#1a141f','#29202e','#3a2e40'],cr:'#e0404e',cr2:'#ff8f90',gold:'#e8c25a',st:['#24222a','#424049','#77757f','#b9b7c3'],lt:['#2e1d14','#4a3020','#6a4630']};
const V3R=(()=>{let s=11;return()=>{s=(s*16807)%2147483647;return s/2147483647}})();
function pxTex(w,h,paint){const c=document.createElement('canvas');c.width=w;c.height=h;const x=c.getContext('2d');paint(x,w,h);const t=new THREE.CanvasTexture(c);t.magFilter=t.minFilter=THREE.NearestFilter;t.generateMipmaps=false;t.wrapS=t.wrapT=THREE.RepeatWrapping;return t}
const px1=(x,c,a,b,w,h)=>{x.fillStyle=c;x.fillRect(a,b,w||1,h||1)};
// armor plate: seams, rivets, scratches, worn edges (top/middle/bottom), AO band
function paintPlate(x,w,h,o){o=o||{};const A=V3PAL.a;px1(x,A[2],0,0,w,h);px1(x,'#443d4f',0,0,w,h*.45|0);
 for(let y=0;y<h;y++){const v=y/h;if(v>.8)px1(x,v>.92?A[0]:'#201b27',0,y,w,1)}
 const seamY=o.seams||[h*.5|0];for(const sy of seamY){px1(x,A[0],0,sy,w,2);px1(x,A[3],0,sy+2,w,1);px1(x,A[2],0,sy+3,w,1);for(let rx=6;rx<w;rx+=14){px1(x,A[3],rx,sy+6,2,2);px1(x,A[0],rx+1,sy+7,2,1)}}
 for(let sx=w/2|0;sx<w;sx+=w){px1(x,A[0],sx,0,1,h);px1(x,A[3],sx+1,0,1,h)}
 for(let i=0;i<22;i++){let sx=V3R()*w|0,sy=V3R()*h*.8|0;const l=3+V3R()*7|0,d=V3R()<.5?1:-1;for(let k=0;k<l;k++){px1(x,k%3?A[2]:A[3],sx,sy);sx+=d;sy+=V3R()<.6?1:0}}
 for(const ey of [0,h/2|0,h-4]){for(let xx=0;xx<w;xx++){const j=(xx*13+ey)%5;px1(x,A[3],xx,ey,1,1+(j>2?1:0));if(j===0)px1(x,'#7a7290',xx,ey,1,1)}}
}
function paintCloth(x,w,h,dark){const C=V3PAL.c,k=dark?1:0;px1(x,C[1-k>0?1-k:0],0,0,w,h);
 for(let xx=0;xx<w;xx++){const ph=xx%22;const c=ph<3?C[3-k]:ph<6?C[2-k]:ph>18?C[0]:C[1-k>=0?1-k:0];px1(x,c,xx,0,1,h)}
 for(let y=0;y<h;y+=5)for(let xx=(y/5|0)%2;xx<w;xx+=4)px1(x,C[0],xx,y,1,1);
 for(let y=0;y<h;y++){const v=y/h;if(v<.08)px1(x,C[0],0,y,w,1)}
 px1(x,'#3a0a14',0,h-30,w,2);
 for(let xx=0;xx<w;xx++){const cut=6+((xx*37)%11)+(xx%9<2?14:0)+(xx%23<3?8:0);x.clearRect(xx,h-cut,1,cut)}
 for(let i=0;i<6;i++){const hx=V3R()*w|0,hy=(.55+V3R()*.3)*h|0;x.clearRect(hx,hy,2+V3R()*3|0,2+V3R()*4|0)}}
function paintBlade(x,w,h){const S=V3PAL.st;px1(x,S[1],0,0,w,h);for(let y=0;y<h;y++){px1(x,V3PAL.cr,0,y,2,1);px1(x,V3PAL.cr,w-2,y,2,1);px1(x,S[3],2,y,2,1);px1(x,S[2],w-4,y,2,1);px1(x,S[2],4,y,3,1);px1(x,S[0],w/2-1|0,y,3,1)}
 for(let y=8;y<h-20;y+=10){px1(x,V3PAL.cr2,w/2|0,y,1,3);px1(x,V3PAL.cr,w/2-1|0,y+1,1,1)}for(let i=0;i<30;i++)px1(x,S[2],5+V3R()*(w-10)|0,V3R()*h|0,2,1)}
function paintBladeE(x,w,h){px1(x,'#000',0,0,w,h);for(let y=0;y<h;y++){px1(x,V3PAL.cr,0,y,2,1);px1(x,V3PAL.cr,w-2,y,2,1)}for(let y=8;y<h-20;y+=10)px1(x,'#ff6a6a',w/2|0,y,1,3)}
function paintLeather(x,w,h){for(let y=0;y<h;y++)px1(x,y%4<1?V3PAL.lt[0]:y%4<3?V3PAL.lt[1]:V3PAL.lt[2],0,y,w,1)}
function paintGold(x,w,h){px1(x,'#3a2c14',0,0,w,h);px1(x,'#6a5226',0,0,w,h*.6|0);px1(x,'#9a7a3a',0,0,w,h*.25|0);for(let xx=0;xx<w;xx+=5)px1(x,V3PAL.gold,xx,0,1,1)}
function paintSkinDark(x,w,h){px1(x,'#0a080c',0,0,w,h)}
function bladeGeo(len,w0,w1,th,tip){// diamond cross-section, tapered, pointed; u across (edge→ridge→edge), v along
 const segs=6,pos=[],uv=[],idx=[];const ring=(z,wd,t)=>{const r=[[-wd/2,0,0],[0,t/2,.5],[wd/2,0,1],[0,-t/2,.5]];return r.map(([x,y,u])=>[x,y,z,u])};
 const rings=[];for(let i=0;i<=segs;i++){const f=i/segs,z=f*(len-tip),wd=w0+(w1-w0)*f;rings.push(ring(z,wd,th))}
 const addQ=(a,b,c,d,ua,ub,va,vb)=>{const n=pos.length/3;[a,b,c,d].forEach(p=>pos.push(p[0],p[1],p[2]));uv.push(ua,va,ub,va,ub,vb,ua,vb);idx.push(n,n+1,n+2,n,n+2,n+3)};
 for(let i=0;i<segs;i++){const A=rings[i],B=rings[i+1],v0=i/segs,v1=(i+1)/segs;for(let k=0;k<4;k++){const k2=(k+1)%4;addQ(A[k],A[k2],B[k2],B[k],A[k][3],A[k2][3]||(k2===0?0:1),v0,v1)}}
 const L=rings[segs],tp=[0,0,len];for(let k=0;k<4;k++){const k2=(k+1)%4,n=pos.length/3;pos.push(...L[k].slice(0,3),...L[k2].slice(0,3),...tp);uv.push(L[k][3],.95,L[k2][3],.95,.5,1);idx.push(n,n+1,n+2)}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));g.setIndex(idx);g.computeVertexNormals();return g}
const lathe=(pts,seg)=>new THREE.LatheGeometry(pts.map(([r,y])=>new THREE.Vector2(r,y)),seg||8);
const olHero=new THREE.MeshBasicMaterial({color:0x1a0f12,side:THREE.BackSide});
function makeVael3D(){
 const tP=pxTex(128,128,paintPlate),tPd=pxTex(128,128,(x,w,h)=>{paintPlate(x,w,h);x.globalAlpha=.35;px1(x,'#000',0,0,w,h)}),tCf=pxTex(128,192,(x,w,h)=>paintCloth(x,w,h,false)),tCb=pxTex(128,192,(x,w,h)=>paintCloth(x,w,h,true)),tB=pxTex(32,256,paintBlade),tBe=pxTex(32,256,paintBladeE),tBw=pxTex(32,256,(x,w,h)=>{px1(x,'#000',0,0,w,h);for(let y=0;y<h;y++){px1(x,'#fff',0,y,3,1);px1(x,'#fff',w-3,y,3,1)}for(let y=8;y<h-20;y+=10)px1(x,'#fff',w/2|0,y,1,3)}),tL=pxTex(16,32,paintLeather),tG=pxTex(16,16,paintGold),tK=pxTex(4,4,paintSkinDark),tTab=pxTex(32,128,(x,w,h)=>{px1(x,'#3a0a14',0,0,w,h);for(let xx=0;xx<w;xx+=6)px1(x,'#5a1220',xx,0,2,h);for(let xx=0;xx<w;xx++){const c=4+((xx*29)%9);x.clearRect(xx,h-c,1,c)}});
 const lift=0x1c1724,L=(map,o)=>new THREE.MeshLambertMaterial(Object.assign({map,flatShading:true,emissive:lift},o||{}));
 const mA=L(tP),mAd=L(tPd),mG=L(tG),mL=L(tL),mK=L(tK,{emissive:0}),mVis=new THREE.MeshBasicMaterial({color:0x7a1222}),bladeM=L(tB,{emissive:0xffffff,emissiveMap:tBe,emissiveIntensity:.8}),chestM=new THREE.MeshBasicMaterial({color:0xe0404e,transparent:true,opacity:.35});
 const g=new THREE.Group(),m=new THREE.Group(),i=new THREE.Group();m.position.y=.98;i.position.y=-.98;g.add(m);m.add(i);
 const mk=(geo,mat,x,y,z,par)=>{const o=new THREE.Mesh(geo,mat);o.position.set(x||0,y||0,z||0);o.castShadow=true;par.add(o);return o};
 const cyl=(rt,rb,h,s)=>new THREE.CylinderGeometry(rt,rb,h,s||7);
 // legs: long, tapered, pointed knees and sabatons
 const leg=x=>{const l=new THREE.Group();l.position.set(x,1.0,0);i.add(l);mk(new THREE.SphereGeometry(.12,7,5),mAd,0,0,0,l);mk(cyl(.13,.088,.52),mA,0,-.27,0,l);
  const sh=new THREE.Group();sh.position.y=-.53;l.add(sh);mk(new THREE.SphereGeometry(.085,6,4),mAd,0,0,0,sh);const kc=mk(new THREE.ConeGeometry(.1,.2,5),mA,0,.02,.07,sh);kc.rotation.x=PI/2;
  mk(cyl(.085,.115,.46,7),mA,0,-.24,0,sh);const rg=mk(new THREE.ConeGeometry(.03,.4,3),mA,0,-.22,.085,sh);rg.rotation.x=PI;
  const ft=new THREE.Group();ft.position.y=-.47;sh.add(ft);mk(cyl(.085,.11,.1,7),mAd,0,-.0,0,ft);const sb=mk(new THREE.ConeGeometry(.1,.38,6),mA,0,-.07,.16,ft);sb.rotation.x=PI/2;sb.scale.set(1,1,.55);
  l.userData.sh=sh;return l};
 const legL=leg(.14),legR=leg(-.14);
 const T=new THREE.Group();T.position.y=1.05;i.add(T);
 mk(lathe([[.0,-.1],[.2,-.1],[.24,-.02],[.22,.08],[.17,.14],[.0,.14]],8),mAd,0,0,0,T);
 {const sk=mk(lathe([[.225,0],[.25,-.1],[.27,-.12],[.29,-.24],[.31,-.27]],8),mA,0,-.08,0,T);sk.material=mA;sk.scale.z=.85;const sk2=new THREE.Mesh(sk.geometry,new THREE.MeshLambertMaterial({map:tPd,side:THREE.BackSide,flatShading:true}));sk.add(sk2)}
 const tb=new THREE.Mesh(new THREE.PlaneGeometry(.16,.66),new THREE.MeshLambertMaterial({map:tTab,alphaTest:.5,side:THREE.DoubleSide,flatShading:true}));tb.position.set(0,-.33,.25);T.add(tb);
 mk(lathe([[.16,0],[.15,.1],[.19,.18]],7),mK,0,.12,0,T);
 const ch=mk(lathe([[.19,0],[.27,.12],[.36,.3],[.37,.4],[.29,.5],[.18,.55],[0,.56]],7),mA,0,.26,0,T);ch.rotation.y=PI/7;ch.scale.z=.82;
 const keel=mk(new THREE.ConeGeometry(.05,.34,3),mA,0,.56,.27,T);keel.rotation.x=PI;keel.rotation.z=PI/2*0;
 const cg=mk(new THREE.OctahedronGeometry(.06),chestM,0,.62,.29,T);cg.castShadow=false;
 mk(lathe([[.13,0],[.2,.03],[.21,.1],[.12,.16]],8),mAd,0,.8,0,T);
 const hd=new THREE.Group();hd.position.y=1.0;hd.scale.setScalar(.88);T.add(hd);
 mk(lathe([[.15,-.17],[.19,-.13],[.195,.06],[.17,.14],[.09,.18],[0,.185]],7),mA,0,0,0,hd).rotation.y=PI/7;
 const rid=mk(new THREE.ConeGeometry(.03,.3,3),mA,0,0,.18,hd);rid.rotation.x=PI;
 mk(cyl(.012,.012,.2,4),mVis,.05,-.01,.18,hd).rotation.z=PI/2;mk(cyl(.012,.012,.2,4),mVis,-.05,-.01,.18,hd).rotation.z=PI/2;
 mk(lathe([[.17,0],[.205,.02],[.205,.07],[.17,.08]],8),mA,0,.12,0,hd);
 [.2,.3,.18,.44,.18,.3,.2,.24].forEach((hh,k)=>{const a=k/8*PI*2+PI/2,o=mk(new THREE.ConeGeometry(.032,hh,4),mA,Math.cos(a)*.185,.2+hh/2,Math.sin(a)*.185,hd);o.rotation.z=-Math.cos(a)*.12;o.rotation.x=Math.sin(a)*.12});
 for(const sd of [1,-1]){const pg=new THREE.Group();pg.position.set(.4*sd,.76,0);pg.rotation.z=-.3*sd;T.add(pg);
  [[.27,0,0],[.24,-.1,.01],[.21,-.19,.02]].forEach(([r,y,z],k)=>{const o=mk(new THREE.SphereGeometry(r,8,4,0,PI*2,0,PI/2),mA,.05*sd*k,y,z,pg);o.scale.set(1,.72,.95);o.rotation.z=-sd*.12*k});
  const sp=mk(new THREE.ConeGeometry(.035,.2,4),mA,.05*sd,.16,0,pg);sp.rotation.z=-.3*sd}
 const arm=x=>{const a=new THREE.Group();a.position.set(x,.66,0);T.add(a);mk(new THREE.SphereGeometry(.1,6,5),mAd,0,0,0,a);mk(cyl(.085,.07,.34),mAd,0,-.18,0,a);
  const fo=new THREE.Group();fo.position.y=-.36;a.add(fo);mk(new THREE.SphereGeometry(.075,6,4),mA,0,0,0,fo);const ec=mk(new THREE.ConeGeometry(.07,.16,4),mA,0,0,-.06,fo);ec.rotation.x=-PI/2;
  mk(cyl(.105,.075,.3,7),mA,0,-.16,0,fo);mk(cyl(.07,.06,.12,6),mAd,0,-.34,0,fo);a.userData.fo=fo;return a};
 const armL=arm(.44),armR=arm(-.44);
 // weapons (greatsword default; others swapped by the armory)
 const hand=new THREE.Group();hand.position.set(0,-.36,0);armR.userData.fo.add(hand);const sw=new THREE.Group();hand.add(sw);const W={};
 {const gs=new THREE.Group();sw.add(gs);W.gsword=gs;mk(cyl(.028,.032,.34,6).rotateX(PI/2),mL,0,0,-.05,gs);mk(new THREE.OctahedronGeometry(.055),mG,0,0,-.25,gs);
  for(const sd of [1,-1]){const q=mk(new THREE.ConeGeometry(.032,.22,5),mG,.12*sd,-.02,.12,gs);q.rotation.z=-sd*PI/2;q.rotation.x=.25}mk(new THREE.OctahedronGeometry(.06),mG,0,0,.12,gs);
  mk(bladeGeo(1.8,.15,.1,.045,.22),bladeM,0,0,.15,gs)}
 {const ax=new THREE.Group();sw.add(ax);W.axe=ax;mk(cyl(.03,.035,1.5,6).rotateX(PI/2),mL,0,0,.45,ax);const sh=new THREE.Shape();sh.moveTo(0,-.05);sh.quadraticCurveTo(.25,-.32,.42,-.28);sh.lineTo(.36,0);sh.lineTo(.42,.28);sh.quadraticCurveTo(.25,.32,0,.05);
  const bg=new THREE.ExtrudeGeometry(sh,{depth:.04,bevelEnabled:true,bevelThickness:.012,bevelSize:.012,bevelSegments:1});bg.translate(0,0,-.02);bg.applyMatrix4(new THREE.Matrix4().set(0,0,1,0,1,0,0,0,0,1,0,0,0,0,0,1));bg.scale(1,.8,.8);const uvA=bg.attributes.uv.array;for(let k=0;k<uvA.length;k+=2){uvA[k]=Math.min(1,Math.max(0,uvA[k]/.42));uvA[k+1]=.5+uvA[k+1]*.4}mk(bg,bladeM,0,0,1.05,ax);mk(new THREE.ConeGeometry(.04,.16,4),mG,0,0,1.24,ax).rotation.x=PI/2}
 {const spr=new THREE.Group();sw.add(spr);W.spear=spr;mk(cyl(.025,.03,2.1,6).rotateX(PI/2),mL,0,0,.7,spr);mk(bladeGeo(.5,.1,.06,.04,.18),bladeM,0,0,1.74,spr);mk(new THREE.OctahedronGeometry(.05),mG,0,0,1.74,spr)}
 {const xb=new THREE.Group();sw.add(xb);W.xbow=xb;mk(cyl(.05,.07,.7,5).rotateX(PI/2),mL,0,0,.3,xb);for(const sd of [1,-1]){const lm=mk(cyl(.02,.035,.55,5),mA,.27*sd,0,.6,xb);lm.rotation.z=PI/2;lm.rotation.y=-sd*.35}mk(cyl(.006,.006,.9,3),mVis,0,0,.5,xb).rotation.z=PI/2;mk(bladeGeo(.35,.04,.03,.03,.1),bladeM,0,.05,.55,xb)}
 // cape: front + darker back faces, folds baked into rest pose
 const capeGeo=new THREE.PlaneGeometry(.86,1.85,6,14).translate(0,-.925,0);const pa=capeGeo.attributes.position.array;for(let k=0;k<pa.length;k+=3){const v=-pa[k+1]/1.95;pa[k]*=1+v*.25;pa[k+2]=Math.sin(pa[k]*14)*.03*(.3+v)}const cbase=pa.slice();
 const capeF=new THREE.Mesh(capeGeo,new THREE.MeshLambertMaterial({map:tCf,side:THREE.BackSide,alphaTest:.5,flatShading:true,emissive:lift})),capeB=new THREE.Mesh(capeGeo,new THREE.MeshLambertMaterial({map:tCb,side:THREE.FrontSide,alphaTest:.5,flatShading:true}));
 const cape=new THREE.Group();cape.position.set(0,.8,-.27);cape.add(capeF,capeB);capeF.castShadow=capeB.castShadow=true;T.add(cape);
 const capeOl=new THREE.Mesh(capeGeo,new THREE.MeshBasicMaterial({color:0x1a0f12,side:THREE.DoubleSide,alphaMap:tCf,alphaTest:.5}));capeOl.position.set(0,.81,-.3);capeOl.scale.set(1.05,1.025,1);T.add(capeOl);
 outline(g,.035,olHero);
 const trailGeo=new THREE.BufferGeometry(),TN=14;trailGeo.setAttribute('position',new THREE.BufferAttribute(new Float32Array(TN*6),3));trailGeo.setAttribute('color',new THREE.BufferAttribute(new Float32Array(TN*6),3));
 const idx=[];for(let k=0;k<TN-1;k++){const a=k*2;idx.push(a,a+1,a+2,a+1,a+3,a+2)}trailGeo.setIndex(idx);
 const trail=new THREE.Mesh(trailGeo,new THREE.MeshBasicMaterial({vertexColors:true,transparent:true,blending:THREE.AdditiveBlending,side:THREE.DoubleSide,depthWrite:false}));trail.frustumCulled=false;S.add(trail);trail.visible=false;
 S.add(g);g.visible=false;
 return {tBe,tBw,g,m,i,T,hd,legL,legR,armL,armR,sw,W,bladeM,chestM,capeGeo,cbase,cdisp:new Float32Array(cbase.length),trail,trailGeo,TN,samples:[],px:0,pz:0,pf:0,dtd:0,twist:0,vb:[[0,0,0],[0,0,0],[0,0,0]],len:1.85};
}
function setV3Weapon(V,wt,col){for(const k in V.W)V.W[k].visible=k===wt;if(!V.W[wt])V.W.gsword.visible=true;V.wlen=wt==='spear'?2.0:wt==='axe'?1.3:wt==='xbow'?.7:1.95;const inf=col!=null&&col!==0xffffff;V.bladeM.emissiveMap=inf?V.tBw:V.tBe;V.bladeM.emissive.set(inf?col:0xffffff);V.bladeM.needsUpdate=true}
const _v3a=new THREE.Vector3(),_v3b=new THREE.Vector3();
const ez=k=>{k=Math.max(0,Math.min(1,k));return k*k*(3-2*k)},ezo=k=>1-Math.pow(1-Math.max(0,Math.min(1,k)),3);
function animV3(V,p,h,run,dt,tt){
 if(!(run&&p.dead))V.dtd=0;
 const s=1-Math.exp(-14*dt),ap2=(o,k,t,r)=>{o[k]+=(t-o[k])*(r||s)};const m=V.m,T=V.T,gp=V.g.position,f=V.g.rotation.y,id=Math.max(dt,1e-3);
 const vx=(gp.x-V.px)/id,vz=(gp.z-V.pz)/id;V.px=gp.x;V.pz=gp.z;let turn=angDiff(V.pf,f)/id;V.pf=f;if(!isFinite(turn)||Math.abs(turn)>30)turn=0;
 let vf=vx*Math.sin(f)+vz*Math.cos(f),vl=vx*Math.cos(f)-vz*Math.sin(f);if(Math.hypot(vf,vl)>40){vf=vl=0}
 V.vb.push([vf,vl,turn]);const lagV=V.vb.shift();
 let mY=.98,mX=0,mZ=0,sq=1,tX=0,tY=0,tZ=0,iY=0,lL=.08,lR=-.16,kL=.02,kR=.22,aLx=.15,aLy=0,aLz=.12,aRx=.4,aRy=-.15,aRz=0,fo=.35,swx=1.2,glow=.8,wrap=0,striking=false;
 const a=p.atk,br=Math.sin(tt*2.1);
 if(run&&p.fell){}
 else if(run&&p.dead){V.dtd+=dt;const k=ezo(V.dtd/.45),k2=ez((V.dtd-.45)/.55);mY=.98-.42*k-.28*k2;lL=-1.35*k;kL=1.5*k;lR=.4*k;kR=1.9*k;tX=.35*k+.3*k2;mX=1.35*k2;aRx=.7;swx=1.6;aLx=.6;aLz=.5*k2}
 else if(run&&p.dodge){const d=p.dodge,k=Math.min(1,d.t/.42);if(d.back){mX=-.4*Math.sin(k*PI);mY=.98+Math.sin(k*PI)*.3;aLx=aRx=-.5}else{const r=Math.min(1,k/.72),e=ez(r),dn=Math.min(1,k*7)*(k<.72?1:1-ez((k-.72)/.28));mX=e*PI*2;mY=.98-.44*dn;sq=1-.28*dn;lL=lR=-1.5*dn;kL=kR=2.1*dn;aLx=aRx=-1.4*dn;swx=1.6;wrap=dn}}
 else if(run&&a&&V.wt==='xbow'&&(a.kind==='light'||a.kind==='heavy')){const k=a.t/a.hits0;aRx=-1.5;aRy=-.1;aLx=-1.45;aLy=.45;aLz=0;fo=0;swx=1.5;tX=k>1?-.12*Math.max(0,1-(a.t-a.hits0)/.2):.05;tY=.15;lL=.35;kL=.25;lR=-.4;kR=.15}
 else if(run&&p.hold&&V.wt==='xbow'){aRx=-1.5;aLx=-1.45;aLy=.45;fo=0;swx=1.5;tY=.15;lL=.35;lR=-.4;glow=1.2+Math.min(1,p.chg/CHG)*1.5}
 else if(run&&a){const t=a.t,h0=a.hits0||.15,lin=(x0,x1,k)=>x0+(x1-x0)*k;
  if(a.kind==='light'){const st=a.step||1,S0={1:[-1.35,1.35,.55,.1],2:[.4,-.35,.25,.25],3:[-2.95,0,-.2,-.1]}[st],S1={1:[-1.35,-1.45,-.7,.25],2:[-2.65,-.35,-.15,-.1],3:[.55,0,.5,.35]}[st];
   let x,y,tw,ln;const q=t/h0;
   if(q<.72){const k=ez(q/.72);x=lin(.4,S0[0],k);y=lin(-.15,S0[1],k);tw=S0[2]*k;ln=S0[3]*k}
   else if(t<h0+.07){const k=ezo((t-h0*.72)/(h0*.28+.07));x=lin(S0[0],S1[0],k);y=lin(S0[1],S1[1],k);tw=lin(S0[2],S1[2],k);ln=lin(S0[3],S1[3],k);striking=true}
   else{const k=ez((t-h0-.07)/Math.max(.05,a.dur-h0-.07)*1.3);x=lin(S1[0],.4,k*.7);y=lin(S1[1],-.15,k);tw=lin(S1[2],0,k);ln=lin(S1[3],0,k)}
   aRx=x;aRy=y;fo=.05;swx=0;tY=tw;iY=-tw*.35;tX=ln;mY=.98-(st===3?.14*Math.max(0,ln/.35):.04);lL=.5;kL=.3;lR=-.45;kR=.15;aLx=.45;aLz=.35;glow=striking?1.7:1.1}
  else if(a.kind==='heavy'||a.kind==='visceral'){const q=t/h0;aRx=q<1?-2.85:lin(-2.85,.6,ezo((t-h0)/.1));fo=.05;swx=0;tX=q<1?-.22:.5;tY=q<1?.25:-.1;mY=q<1?.95:.7;lL=.65;kL=.5;lR=-.65;kR=.3;aLx=.7;aLz=.4;glow=q<1?2.2:2.8;striking=t>=h0*.85&&t<h0+.16}
  else if(a.kind==='skill'){aRx=-1.45;aRy=-1.2;fo=.05;swx=0;aLx=-.8;aLz=.6;glow=2;striking=true}
  else if(a.kind==='build'){const k=t/a.dur;aLx=aRx=k<.4?-2.6*ezo(k/.4):-.6;mY=.98-Math.sin(k*PI)*.22}
  else if(a.kind==='throw'){aRx=t<.13?-2.4:.6;swx=1.2}}
 else if(run&&p.hurt>0){tX=-.4;tZ=.12;aLx=-.5;aLz=.6;aRx=.9;mY=.95}
 else if(run&&p.parry){const k=ezo(p.parry.t/.08);aLx=-1.6*k;aRx=-1.35*k;aRy=.95*k;fo=.2;swx=.2}
 else if(run&&p.drink){aRx=-2.2;aRy=.4;swx=1.6}
 else if(run&&p.hold){const c=Math.min(1,p.chg/CHG);aRx=-2.8;aRy=.15;fo=.05;swx=0;tX=-.18;tY=.2*c;glow=.8+2.2*c+(p.full?Math.sin(tt*24)*.4:0);mY=.98-.05*c;lL=.4;lR=-.5;kR=.3}
 else if(p.moving&&run){const ph=tt*13,w=Math.sin(ph);lL=w*.85;lR=-w*.85;kL=Math.max(0,-w)*1+.1;kR=Math.max(0,w)*1+.1;aLx=-w*.65;aLz=.15;aRx=-.3;swx=2.35;tX=.24;tY=-w*.16;iY=w*.12;mY=.98+Math.abs(Math.sin(ph))*.06-.02;mZ=w*.03}
 else{const sw2=Math.sin(tt*.9);T.position.y=1.05+br*.012;tZ=-.05+sw2*.02;mZ=.035;iY=.08;tY=Math.sin(tt*.6)*.06;aLz=.18+br*.02;aLx=.12;mY=.98-.015}
 if(V.wt==='xbow'&&!(run&&(a||p.hold))){swx=a||p.dodge?swx:.25;fo=.6}
 m.position.y+=(mY-m.position.y)*Math.min(1,dt*18);m.rotation.x=mX;ap2(m.rotation,'z',mZ);ap2(m.scale,'y',sq,1-Math.exp(-30*dt));ap2(V.i.rotation,'y',iY);
 ap2(T.rotation,'x',tX);ap2(T.rotation,'y',tY,1-Math.exp(-20*dt));ap2(T.rotation,'z',tZ);
 ap2(V.legL.rotation,'x',lL);ap2(V.legR.rotation,'x',lR);ap2(V.legL.userData.sh.rotation,'x',kL);ap2(V.legR.userData.sh.rotation,'x',kR);
 const fast=1-Math.exp(-(a&&run?38:14)*dt);ap2(V.armR.rotation,'x',aRx,fast);ap2(V.armR.rotation,'y',aRy,fast);ap2(V.armR.rotation,'z',aRz,fast);ap2(V.armR.userData.fo.rotation,'x',-fo,fast);
 ap2(V.armL.rotation,'x',aLx);ap2(V.armL.rotation,'y',aLy);ap2(V.armL.rotation,'z',aLz);ap2(V.armL.userData.fo.rotation,'x',-.35);ap2(V.sw.rotation,'x',swx,fast);
 V.bladeM.emissiveIntensity+=(glow-V.bladeM.emissiveIntensity)*Math.min(1,dt*12);V.chestM.opacity=.22+.1*Math.sin(tt*2.4)+(p.hurt>0?.3:0);
 // cape: driven by velocity from ~3 frames ago so cloth trails the body
 const pos=V.capeGeo.attributes.position.array,b=V.cbase,cd=V.cdisp,whip=(T.rotation.y-(V.twist||0))/id;V.twist=T.rotation.y;
 const [lf,ll,lt]=lagV,spd=Math.hypot(lf,ll),lag=Math.max(0,Math.min(.85,lf*.09+Math.abs(lt)*.04+(a&&run?.2:0))),lat=Math.max(-.6,Math.min(.6,-ll*.07+lt*.06-whip*.025)),flut=Math.min(1,spd/3),r=Math.min(1,dt*8);
 for(let k=0;k<pos.length;k+=3){const x0=b[k],y0=b[k+1],v=Math.min(1,-y0/V.len),v2=Math.pow(v,1.4);
  const tz=-(.03+v*.12)-v2*lag-Math.sin(tt*9-v*7+x0*3)*.08*v*flut+wrap*v*.55,ty=v*v*lag*.5+wrap*v*.5,tx=v2*lat*.6+Math.sin(tt*1.6+v*2.5+x0*2)*.03*v;
  cd[k]+=(tx-cd[k])*r;cd[k+1]+=(ty-cd[k+1])*r;cd[k+2]+=(tz-cd[k+2])*r;pos[k]=x0+cd[k];pos[k+1]=y0+cd[k+1];pos[k+2]=b[k+2]+cd[k+2]}
 V.capeGeo.attributes.position.needsUpdate=true;V.capeGeo.computeVertexNormals();
 // world-space trail ribbon along the weapon
 const S2=V.samples,wl=V.wlen||1.95;if(striking&&run){V.sw.localToWorld(_v3a.set(0,0,.25));V.sw.localToWorld(_v3b.set(0,0,wl));S2.push([_v3a.x,_v3a.y,_v3a.z,_v3b.x,_v3b.y,_v3b.z]);if(S2.length>V.TN)S2.shift()}else if(S2.length)S2.splice(0,Math.max(1,Math.ceil(S2.length*dt*14)));
 if(S2.length>1){const P2=V.trailGeo.attributes.position.array,C2=V.trailGeo.attributes.color.array,n=S2.length,ec=V.bladeM.emissive;for(let k=0;k<V.TN;k++){const q=S2[Math.min(n-1,k)],fa=k<n?Math.min(1,k/(n-1)):0;P2.set(q,k*6);const r1=ec.r===1&&ec.g===1?[.88,.25,.3]:[ec.r,ec.g,ec.b];C2.set([r1[0]*fa*.8,r1[1]*fa*.8,r1[2]*fa*.8,Math.min(1,r1[0]+.2)*fa,Math.min(1,r1[1]+.3)*fa,Math.min(1,r1[2]+.3)*fa],k*6)}V.trailGeo.attributes.position.needsUpdate=true;V.trailGeo.attributes.color.needsUpdate=true;V.trail.visible=true}else V.trail.visible=false;
}
