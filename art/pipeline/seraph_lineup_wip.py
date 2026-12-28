# writes the Seraph into a scratch copy of the game (sys.argv[1] = where)
import sys
s=open('/home/user/Ironhollow/game/index.html',newline='').read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:80]);s=s.replace(a,b)
r("/^flap/.test(n)?n:","/^flap/.test(n)?n:/^w[LR]\\d/.test(n)?n.slice(0,3):")
r("// v1.70 the Pale Wraith (Alonzo's","""const SERAPH3D=true,E3L={file:'seraph3d.json',vx:{size:.044,jit:.05,form:.8,con:1.05,gain:1,out:.008},on:true,sc:1.75,lit:1.3,blend:.16,out:.012,ready:false,st:0,g:null,cur:null,bw:1,yaw:0,y0:0,ih:0,iref:2.9,vf:null,wp:0,op:0};
const e3lOn=()=>SERAPH3D&&E3L.on;function e3lReady(){if(!e3lOn())return true;kpSync(E3L);w3lLoad(E3L);if(E3L.ready&&E3L.g&&!E3L.smooth)e3lVox();return E3L.ready}
KVOX.eOk=true;KVOX.eOn=true;
const EFX={U:{eSt:{value:0}}};
// the stain on her white wings: painted from their resting shape, block by block, so phase 2 can spread it (eSt 0..1). Old and dull, never the warnings' red
function e3Stain(m){const f=m.onBeforeCompile;m.onBeforeCompile=sh=>{if(f)f(sh);Object.assign(sh.uniforms,EFX.U);sh.vertexShader='varying vec3 vEp;\\n'+sh.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\\nvEp=position;');
  sh.fragmentShader='varying vec3 vEp;uniform float eSt;\\n'+sh.fragmentShader.replace('#include <color_fragment>','#include <color_fragment>\\n{vec3 vc=vColor.rgb;if(vc.r>vc.b*1.06&&vc.b>vc.r*.62){vec3 q=floor(vEp/.044+.25);float h=fract(sin(dot(q,vec3(12.99,78.23,37.72)))*43758.5453),st=fract(sin(floor((vEp.x*.8+vEp.y*.6)/.07)*17.3)*913.7);vec2 e=vec2(abs(vEp.x),1.9-vEp.y);float d=length(e)*.62+e.y*.34+(st-.5)*.16+(h-.5)*.10,a=mix(1.02,.36,eSt),k=smoothstep(a-.10,a+.16,d);float l=dot(vc,vec3(.333));vec3 b=vec3(.040,.014,.022)+vec3(.225,.062,.088)*l*(.75+.5*h);diffuseColor.rgb=mix(diffuseColor.rgb,b,k);}}')};
 m.customProgramCacheKey=()=>'e3s'+(f?f.toString().length:0);m.needsUpdate=true}
function e3lVox(){const Z=E3L,want=KVOX.ok&&KVOX.eOk&&KVOX.eOn;voxFor(Z,want,()=>{KVOX.eOk=false});if(!Z.fz){Z.fz=1;e3Stain(Z.mat)}}
// seen from behind, the wings lean the other way, so their faces still meet the high camera. w 0..1 = how open they are
const EWG=[28,44,78],_eq=new THREE.Quaternion(),_ex=new THREE.Vector3(1,0,0);
function e3Lean(w){const Z=E3L;if(Z.wb!==undefined&&Z.wbg===Z.g){}else{Z.wbg=Z.g;Z.wb=[];{const m=new THREE.Matrix4().fromArray(Z.data.H.inv[Z.bones.indexOf(Z.bones.find(b=>b.name==='Spine'))]);_ex.set(1,0,0).transformDirection(m)}for(let i=0;i<3;i++)for(const s of 'LR')Z.wb.push([Z.bones.find(b=>b.name==='w'+s+i+'h'),EWG[i]*PI/180])}
 const cx=cam.position.x-Z.g.position.x,cz=cam.position.z-Z.g.position.z,l=Math.hypot(cx,cz)||1,d=(Math.sin(Z.g.rotation.y)*cx+Math.cos(Z.g.rotation.y)*cz)/l,k=Math.max(0,Math.min(1,(.35-d)/.9)),q=k*k*(3-2*k)*w;if(q>.001)for(const [b,a] of Z.wb)b.quaternion.premultiply(_eq.setFromAxisAngle(_ex,a*q))}
const CASTE=[['Floating','idle',null,1,4],['Beating','flap',null,1,3],['Folding','fold',0,1,3],['Dive','dive',0,1,3]];
function castSeraph(dt,tt){const Z=E3L,ok=e3lReady()&&e3lOn()&&!!Z.g,cv=$('castVox');cv.hidden=!(ok&&KVOX.ok&&KVOX.eOk);cv.textContent='Look: '+(KVOX.eOn?'voxel':'smooth');kpBtn(null);for(const k in BSPR)BSPR[k].sp.visible=false;
 castBT+=dt;const [nm,c,a,e,hold]=CASTE[castTurn?0:castBI%CASTE.length];if(!castTurn&&castBT>hold){castBT=0;castBI++}bContact.visible=ok;$('castP2').hidden=false;$('castLbl').textContent='The Crimson Seraph'+(castP2?' (phase 2)':'')+' · '+(ok?(castTurn?'turning':nm):'loading');if(!ok){castBT=0;return}
 const g=Z.g,du=Z.dur[c],u=a==null?0:Math.min(1,castBT/du),t=a==null?(tt/e)%du:Math.min(du-.01,du*u);e3lVox();const T=window.__pose;if(T)w3lApply(T[0],T[1],9,Z);else w3lApply(c,t,dt,Z);const f=T?T[2]:castTurn?Math.floor(castBT/1.1)*PI/4:PI/4-.30;Z.vf=T||Z.vf==null?f:lerpAng(Z.vf,f,1-Math.exp(-7*dt));
 g.position.set(.3,0,.3);g.rotation.y=Z.vf+Z.yaw;g.scale.setScalar(Z.sc);g.visible=true;for(const m of [Z.mat,Z.om,Z.om2])if(m){m.transparent=false;m.opacity=1}{const C=T?T[0]:c,tq=T?T[1]:t;e3Lean(C==='dive'?0:1)}bContact.position.set(.3,.03,.3);bContact.scale.setScalar(2);
 Z.op+=((castP2?1:0)-Z.op)*(T?1:1-Math.exp(-2.5*dt));EFX.U.eSt.value=Z.op;Z.mat.emissive.setRGB(.030,.028,.034)}
// v1.70 the Pale Wraith (Alonzo's""")
r("if(R3L.g)r3Hide();","if(R3L.g)r3Hide();if(E3L.g)E3L.g.visible=false;")
r("&&castList()[castB].id==='wraith'&&r3lOn())return castWraith(dt,tt);","&&castList()[castB].id==='wraith'&&r3lOn())return castWraith(dt,tt);if(UI==='cast'&&castList()[castB].id==='seraph'&&e3lOn())return castSeraph(dt,tt);")
r(":R3L.g&&R3L.g.visible?R3L:W3L;",":R3L.g&&R3L.g.visible?R3L:E3L.g&&E3L.g.visible?E3L:W3L;")
open(sys.argv[1],'w',newline='').write(s)
