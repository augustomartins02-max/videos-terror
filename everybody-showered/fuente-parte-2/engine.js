import * as T from './node_modules/three/build/three.module.min.js';
import {mergeGeometries} from './node_modules/three/examples/jsm/utils/BufferGeometryUtils.js';
export {T,mergeGeometries};
export const PI=Math.PI,sin=Math.sin,cos=Math.cos;
export const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),sm=(t,a,b)=>{const x=cl((t-a)/(b-a));return x*x*(3-2*x)},mix=(a,b,k)=>a+(b-a)*k;
export const rng=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
export const RIM={value:new T.Color(0xffffff)},RIMK={value:.5};
// ---------- textures ----------
export function cv(w,h,f){const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);return c}
export function tex(c,rx=1,ry=1){const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.wrapS=t.wrapT=T.RepeatWrapping;t.repeat.set(rx,ry);t.anisotropy=4;return t}
function vnoise(w,h,cx,cy,r){const g=[];for(let i=0;i<(cx+1)*(cy+1);i++)g.push(r());return(x,y)=>{const u=x/w*cx,v=y/h*cy,i=Math.floor(u),j=Math.floor(v),a=u-i,b=v-j,s=a*a*(3-2*a),t=b*b*(3-2*b),G=(p,q)=>g[(p%cx)+Math.min(cy,q)*(cx+1)];return mix(mix(G(i,j),G(i+1,j),s),mix(G(i,j+1),G(i+1,j+1),s),t)}}
export function sky(stops,cloud,ck=.6,seed=1,stars=0){
  const w=1024,h=512,r=rng(seed);const c=cv(w,h,(x)=>{const g=x.createLinearGradient(0,0,0,h);stops.forEach(([p,q])=>g.addColorStop(p,q));x.fillStyle=g;x.fillRect(0,0,w,h);
   for(let i=0;i<stars;i++){x.fillStyle=`rgba(255,255,255,${.3+.7*r()})`;const s=.6+1.1*r();x.fillRect(r()*w,r()*h*.42,s,s)}
   const d=x.getImageData(0,0,w,h),n=[[7,12],[15,26],[34,58],[80,120]].map(([a,b])=>vnoise(w,h,a,b,r)),C=new T.Color(cloud);const cr=C.r**(1/2.2)*255,cg=C.g**(1/2.2)*255,cb=C.b**(1/2.2)*255;
   for(let j=0;j<h*.56;j++)for(let i=0;i<w;i++){let v=n[0](i,j)*.5+n[1](i,j)*.27+n[2](i,j)*.15+n[3](i,j)*.08;v=sm(v,.46,.70)*ck*(1-sm(j,h*.40,h*.54));const k=(j*w+i)*4;d.data[k]=mix(d.data[k],cr,v);d.data[k+1]=mix(d.data[k+1],cg,v);d.data[k+2]=mix(d.data[k+2],cb,v)}
   x.putImageData(d,0,0)});
  const m=new T.Mesh(new T.SphereGeometry(90,40,24),new T.MeshBasicMaterial({map:tex(c),side:T.BackSide,fog:false,depthWrite:false}));m.renderOrder=-10;return m}
export function noiseTex(base,amt,seed=1,n=512,cells=[[6,6],[24,24],[90,90]],extra){const r=rng(seed);return cv(n,n,x=>{const N=cells.map(([a,b])=>vnoise(n,n,a,b,r)),d=x.createImageData(n,n),W=[.45,.3,.25];for(let j=0;j<n;j++)for(let i=0;i<n;i++){let v=0;N.forEach((f,q)=>v+=f(i,j)*W[q]);const e=.5-Math.abs(i/n-.5),k=(j*n+i)*4,s=1+(v-.5)*amt*2;for(let q=0;q<3;q++)d.data[k+q]=base[q]*s;d.data[k+3]=255}x.putImageData(d,0,0);extra&&extra(x,n,r)})}
export function planks(base,n=8,seed=1,horiz=false,dark=.55){const r=rng(seed);return cv(512,512,(x)=>{const s=512/n;for(let i=0;i<n;i++){const k=.78+.4*r(),c=base.map(v=>Math.min(255,v*k)|0);x.save();if(horiz){x.translate(0,i*s)}else{x.translate(i*s+s,0);x.rotate(PI/2)}x.fillStyle=`rgb(${c})`;x.fillRect(0,0,512,s);for(let j=0;j<22;j++){x.strokeStyle=`rgba(0,0,0,${.05+.12*r()})`;x.lineWidth=1+2*r();x.beginPath();const y=r()*s;x.moveTo(0,y);x.bezierCurveTo(170,y+8*r()-4,340,y+8*r()-4,512,y);x.stroke()}x.fillStyle=`rgba(0,0,0,${dark})`;x.fillRect(0,s-5,512,5);x.fillStyle='rgba(255,255,255,.08)';x.fillRect(0,0,512,3);x.restore()}})}
export const soft=(()=>{let t;return()=>t||(t=tex(cv(128,128,x=>{const g=x.createRadialGradient(64,64,0,64,64,64);g.addColorStop(0,'rgba(255,255,255,1)');g.addColorStop(.4,'rgba(255,255,255,.45)');g.addColorStop(1,'rgba(255,255,255,0)');x.fillStyle=g;x.fillRect(0,0,128,128)})))})();
// ---------- materials ----------
export function M(col,o={}){const m=new T.MeshPhongMaterial({color:col,shininess:o.sh??28,specular:o.sp??0x333333,map:o.map||null,emissive:o.em??0,emissiveIntensity:o.ei??1,emissiveMap:o.emap||null,side:o.side??T.FrontSide,transparent:!!o.tr,opacity:o.op??1,vertexColors:!!o.vc,flatShading:!!o.flat});
  const k=o.rim??1;m.onBeforeCompile=s=>{s.uniforms.rimC=RIM;s.uniforms.rimK=RIMK;s.fragmentShader=s.fragmentShader.replace('void main() {','uniform vec3 rimC;uniform float rimK;\nvoid main() {').replace('#include <opaque_fragment>',`float rr=pow(1.-clamp(dot(normalize(normal),normalize(vViewPosition)),0.,1.),2.6);outgoingLight+=rimC*rr*rimK*${k.toFixed(2)};\n#include <opaque_fragment>`)};m.customProgramCacheKey=()=>'rim'+k;return m}
const OUT={};function outMat(w){const k=w.toFixed(4);return OUT[k]||(OUT[k]=(()=>{const m=new T.MeshBasicMaterial({color:0x140b0d,side:T.BackSide,fog:true});m.onBeforeCompile=s=>{s.vertexShader=s.vertexShader.replace('#include <begin_vertex>',`vec3 transformed=position+normalize(normal)*${k};`)};m.customProgramCacheKey=()=>'o'+k;m.userData.keep=1;return m})())}
export function mesh(g,m,par,p,o={}){const a=new T.Mesh(g,m);if(p)a.position.set(...p);if(o.r)a.rotation.set(...o.r);if(o.s)a.scale.set(...o.s);a.castShadow=o.cast??true;a.receiveShadow=o.recv??true;if(o.out!==0&&o.out!==undefined||o.ol){const b=new T.Mesh(g,outMat(o.out||.014));b.castShadow=false;a.add(b);a.userData.ol=b}par&&par.add(a);return a}
const cap=(r,l)=>new T.CapsuleGeometry(r,l,6,18);
const cyl=(a,b,h,n=28,open=false)=>new T.CylinderGeometry(a,b,h,n,1,open);
export {cap,cyl};
export const grp=(par,p)=>{const g=new T.Group();if(p)g.position.set(...p);par&&par.add(g);return g};
// ---------- face ----------
function drawFace(x,f,o){const W=512;x.clearRect(0,0,W,W);const cx=256,ey=222,R=o.er||86,gap=o.gap??80;
  const bl=cl(f.blink??1,0,1.35);
  if(o.blush){x.fillStyle=o.blush;for(const s of[-1,1]){x.beginPath();x.ellipse(cx+s*150,330,36,22,0,0,7);x.fill()}}
  if(o.bang){x.fillStyle=o.hairC;x.strokeStyle='#0c0709';x.lineWidth=9;x.beginPath();if(o.bang===1){x.moveTo(-20,-20);x.lineTo(532,-20);x.lineTo(532,330);x.quadraticCurveTo(470,120,256,34);x.quadraticCurveTo(42,120,-20,330)}else{x.moveTo(-20,-20);x.lineTo(532,-20);x.lineTo(532,190);for(let i=0;i<7;i++){const X=512-i*85;x.quadraticCurveTo(X-20,120-(i%2)*14,X-42,102);x.lineTo(X-85+ -4,112)}x.lineTo(-20,190)}x.closePath();x.fill();x.stroke()}
  if(o.lines){x.strokeStyle='rgba(40,20,14,.55)';x.lineWidth=6;for(const s of[-1,1]){x.beginPath();x.arc(cx+s*96,330,62,s>0?.2:PI-.9,s>0?.9:PI-.2);x.stroke()}for(const y of[62,84]){x.beginPath();x.moveTo(cx-60,y);x.quadraticCurveTo(cx,y-12,cx+60,y);x.stroke()}}
  for(const s of[-1,1]){const X=cx+s*gap,ry=R*Math.max(.05,Math.min(1.12,bl));
    if(bl<.14){x.strokeStyle='#140b0d';x.lineWidth=15;x.lineCap='round';x.beginPath();x.arc(X,ey-26,R*.82,.5,PI-.5);x.stroke();if(o.lash){for(const q of[.62,.85]){x.beginPath();const a=s>0?q:PI-q;x.moveTo(X+cos(a)*R*.82,ey-26+sin(a)*R*.82);x.lineTo(X+cos(a)*R*1.12,ey-26+sin(a)*R*1.12);x.stroke()}}continue}
    x.save();x.beginPath();x.ellipse(X,ey,R,ry,0,0,7);x.fillStyle=f.glow?mixc('#ffffff',f.glowC||'#9fe8ff',f.glow):'#fffdf6';x.fill();x.clip();
    const px=X+(f.lx||0)*R*.46,py=ey+(f.ly||0)*R*.46,pr=(f.pupil??1)*R;
    x.fillStyle=o.iris||'#4a2a18';x.beginPath();x.arc(px,py,pr*.40,0,7);x.fill();x.fillStyle='#0b0608';x.beginPath();x.arc(px,py,pr*.27,0,7);x.fill();x.fillStyle='#fff';x.beginPath();x.arc(px-pr*.12,py-pr*.14,pr*.10,0,7);x.fill();
    const g=x.createLinearGradient(0,ey-ry,0,ey);g.addColorStop(0,'rgba(20,10,20,.38)');g.addColorStop(1,'rgba(20,10,20,0)');x.fillStyle=g;x.fillRect(X-R,ey-ry,2*R,ry);
    if(f.lid){x.fillStyle=o.skin;x.save();x.translate(X,ey-ry);x.rotate(-s*(f.lidA||0));x.fillRect(-2*R,-R,4*R,R+f.lid*2*ry);x.fillStyle='#140b0d';x.fillRect(-2*R,f.lid*2*ry-6,4*R,11);x.restore()}
    x.restore();x.strokeStyle='#140b0d';x.lineWidth=14;x.beginPath();x.ellipse(X,ey,R,ry,0,0,7);x.stroke();
    if(o.lash){x.lineWidth=10;x.lineCap='round';for(const q of[.18,.42,.66]){const a=s>0?-q:PI+q;x.beginPath();x.moveTo(X+cos(a)*R,ey+sin(a)*ry);x.lineTo(X+cos(a-.12*s)*(R+26),ey+sin(a-.12*s)*(ry+24));x.stroke()}}
    if(f.tear){x.fillStyle='rgba(170,225,255,.95)';const ty=ey+ry+10+((f.tear*140));if(s>0||f.tear>.3){x.beginPath();x.ellipse(X+s*22,ty,10,17,0,0,7);x.fill()}}
  }
  // brows
  x.strokeStyle=o.brow||'#1a1010';x.lineCap='round';x.lineWidth=o.browW||15;for(const s of[-1,1]){const X=cx+s*gap,y=ey-R*Math.min(1.1,Math.max(.75,bl))-26-(f.by||0)*26,a=(f.ba||0);x.beginPath();x.moveTo(X-s*46,y+a*26);x.quadraticCurveTo(X,y-16,X+s*50,y-a*20+6);x.stroke()}
  if(o.stitch){x.strokeStyle='#7a3b22';x.lineWidth=6;for(let i=-2;i<=2;i++){x.beginPath();x.moveTo(cx+i*24,380);x.lineTo(cx+i*24,406);x.stroke()}x.beginPath();x.moveTo(400,60);x.lineTo(440,150);x.stroke();for(let i=0;i<4;i++){x.beginPath();x.moveTo(392+i*10,84+i*20);x.lineTo(420+i*10,72+i*20);x.stroke()}}
  if(f.wet!=null){for(let i=0;i<9;i++){const X=70+i*46+(i%2)*9,sp=.10+.05*(i%4),y=40+((f.wet*sp+i*.37)%1)*440;x.strokeStyle='rgba(190,232,255,.50)';x.lineWidth=7;x.lineCap='round';x.beginPath();x.moveTo(X,Math.max(20,y-70));x.lineTo(X+3,y);x.stroke();x.fillStyle='rgba(215,243,255,.92)';x.beginPath();x.ellipse(X+3,y,9,14,0,0,7);x.fill();x.fillStyle='#fff';x.beginPath();x.arc(X,y-4,3,0,7);x.fill()}}
  // nose
  x.strokeStyle='rgba(60,20,16,.65)';x.lineWidth=8;x.beginPath();x.arc(cx,322,15,.2,PI-.2);x.stroke();
  // mouth
  const my=392,mw=(f.mw??1)*58,op=cl(f.open||0),sl=f.smile||0;
  if(op<.08){x.strokeStyle=o.lip||'#2a0e10';x.lineWidth=o.lip?17:12;x.beginPath();x.moveTo(cx-mw,my-sl*18);x.quadraticCurveTo(cx,my+sl*34,cx+mw,my-sl*18);x.stroke()}
  else{const h=12+op*64;x.fillStyle='#3a0a10';x.strokeStyle=o.lip||'#1a0a0c';x.lineWidth=o.lip?13:10;x.lineJoin='round';const mp=new Path2D();mp.moveTo(cx-mw,my-sl*16);mp.quadraticCurveTo(cx,my-h*.35+sl*16,cx+mw,my-sl*16);mp.bezierCurveTo(cx+mw*.95,my+h*.75,cx+mw*.45,my+h,cx,my+h);mp.bezierCurveTo(cx-mw*.45,my+h,cx-mw*.95,my+h*.75,cx-mw,my-sl*16);mp.closePath();x.fill(mp);x.save();x.clip(mp);if(o.iron){x.fillStyle='#aeb7c2';x.strokeStyle='#1a1416';x.lineWidth=5;const n=7,W2=mw*2/n;for(let i=0;i<n;i++){const X=cx-mw+i*W2;x.beginPath();x.moveTo(X,my-90);x.lineTo(X+W2,my-90);x.lineTo(X+W2,my-h*.10+4);x.lineTo(X+W2/2,my+h*.42);x.lineTo(X,my-h*.10+4);x.closePath();x.fill();x.stroke();x.beginPath();x.moveTo(X-W2/2,my+h+40);x.lineTo(X+W2/2,my+h+40);x.lineTo(X,my+h*.50);x.closePath();x.fill();x.stroke()}x.strokeStyle='#1a0a0c';x.lineWidth=11}else{x.fillStyle='#fffaf0';x.fillRect(cx-mw*.62,my-h*.35-12,mw*1.24,h*.30+14)}x.fillStyle='#c4505a';x.beginPath();x.ellipse(cx,my+h*1.02,mw*.55,h*.4,0,0,7);x.fill();x.restore();x.stroke(mp)}
}
function mixc(a,b,k){const A=new T.Color(a),B=new T.Color(b);A.lerp(B,k);return '#'+A.getHexString()}
// ---------- characters ----------
const GEO={};const G=(k,f)=>{if(!GEO[k]){GEO[k]=f();GEO[k].userData.keep=1}return GEO[k]};
export function kimono(base,trim,pat){return tex(cv(512,512,(x)=>{x.fillStyle=base;x.fillRect(0,0,512,512);const r=rng(5);if(pat)pat(x,r);
  // front is at u=.25 for a cylinder seen from +z
  for(const c of[0,512]){x.fillStyle='#f6efe2';x.beginPath();x.moveTo(c-46,0);x.lineTo(c+46,0);x.lineTo(c,210);x.closePath();x.fill();x.fillStyle=trim;for(const[s,k]of[[1,.56],[-1,1]]){const X=y=>c+s*(66-84*y/390),Y=390*k;x.beginPath();x.moveTo(X(0)-s*30,0);x.lineTo(X(0),0);x.lineTo(X(Y),Y);x.lineTo(X(Y)-s*28,Y);x.closePath();x.fill();x.stroke()}}}))}
const hairM=(bc='#0d0b16',hc='120,140,200')=>{const m=M(0xffffff,{map:tex(cv(512,256,x=>{x.fillStyle=bc;x.fillRect(0,0,512,256);const r=rng(9);for(let i=0;i<190;i++){x.strokeStyle=r()>.45?`rgba(${hc},${.10+.22*r()})`:'rgba(0,0,0,.5)';x.lineWidth=1+3*r();const a=r()*512;x.beginPath();x.moveTo(a,0);x.quadraticCurveTo(a+6-12*r(),128,a+10-20*r(),256);x.stroke()}}),1,1),sh:30,sp:0x334066,rim:.5});m.side=T.DoubleSide;return m};
export function person(o){
  const S={o},root=grp(null),sk=M(o.skin,{sh:20}),body=grp(root,[0,o.robe?.74:.70,0]);S.root=root;S.body=body;S.mats=[];
  const OL=.013,cloth=M(0xffffff,{map:o.map}),slv=M(o.sleeve),leg=M(o.leg||0x3a3230),shoe=M(o.shoe||0x8a6a3c,{sh:8});
  // torso
  const tor=mesh(G('tor',()=>cyl(.205,.255,.56,32)),cloth,body,[0,.27,0],{out:OL,r:[0,0,0]});tor.rotation.y=PI/2*0;S.torso=tor;
  mesh(G('shou',()=>new T.SphereGeometry(.205,28,12,0,7,0,PI/2)),slv,body,[0,.548,0],{out:OL,s:[1,.42,1]});
  mesh(G('belt',()=>cyl(.262,.268,.13,32)),M(o.belt||0x222222),body,[0,.07,0],{out:OL});
  if(o.obi)mesh(new T.BoxGeometry(.34,.26,.13),M(o.obi),body,[0,.14,-.27],{out:OL});
  // legs / robe
  S.leg=[];if(o.robe){S.robe=mesh(G('robe',()=>new T.LatheGeometry([[.255,0],[.275,-.15],[.30,-.35],[.345,-.58],[.385,-.72]].map(p=>new T.Vector2(...p)).reverse(),36)),M(0xffffff,{map:o.robeMap||null,color:0,side:T.DoubleSide}),body,[0,.02,0],{out:OL});S.robe.material.color.set(o.robe)}
  if(!o.robe||o.feet)for(const s of[-1,1]){const h=grp(body,[s*.125,0,0]);mesh(G('th',()=>cap(.105,.22)),leg,h,[0,-.17,0],{out:OL});const k=grp(h,[0,-.34,0]);mesh(G('shn',()=>cap(.092,.19)),leg,k,[0,-.14,0],{out:OL});mesh(G('sho',()=>new T.SphereGeometry(.125,22,14)),shoe,k,[0,-.31,.045],{out:OL,s:[.92,.55,1.35]});h.k=k;S.leg.push(h)}
  // arms
  S.arm=[];for(const s of[-1,1]){const a=grp(body,[s*.255,.49,0]);a.s=s;mesh(G('ua',()=>cap(.085,.17)),slv,a,[0,-.12,0],{out:OL});const e=grp(a,[0,-.26,0]);mesh(G('fa',()=>cap(.076,.15)),o.bare?sk:slv,e,[0,-.10,0],{out:OL});
    if(o.wide)mesh(G('wide',()=>{const g=new T.BoxGeometry(.13,.30,.34,1,4,4);return g}),slv,e,[0,-.10,-.12],{out:OL});
    const h=grp(e,[0,-.235,0]);mesh(G('hand',()=>new T.SphereGeometry(.074,18,14)),sk,h,[0,-.02,0],{out:OL});for(let i=0;i<4;i++)mesh(G('fin',()=>cap(.0185,.05)),sk,h,[(i-1.5)*.034,-.093,.004],{out:.009,r:[0,0,(i-1.5)*.13]});mesh(G('thu',()=>cap(.02,.04)),sk,h,[-s*.072,-.045,.03],{out:.009,r:[0,0,-s*.8]});a.e=e;e.h=h;S.arm.push(a)}
  // head
  const hd=grp(body,[0,.60,0]);S.head=hd;const HR=.33;mesh(G('neck',()=>cyl(.085,.095,.12,18)),sk,hd,[0,-.0,0],{out:OL});
  const hb=grp(hd,[0,.34,0]);S.hb=hb;mesh(G('head',()=>new T.SphereGeometry(HR,40,30)),sk,hb,[0,0,0],{out:.016,s:[1,1.03,.94]});
  if(!o.hideEars)for(const s of[-1,1])mesh(G('ear',()=>new T.SphereGeometry(.075,18,14)),sk,hb,[s*.325,-.02,0],{out:OL,s:[.55,1,.8]});
  const fc=document.createElement('canvas');fc.width=fc.height=512;S.fx=fc.getContext('2d');S.ft=new T.CanvasTexture(fc);S.ft.colorSpace=T.SRGBColorSpace;S.ft.anisotropy=4;
  S.fm=new T.MeshPhongMaterial({map:S.ft,transparent:true,shininess:60,specular:0x222222,emissive:0xffffff,emissiveMap:S.ft,emissiveIntensity:.30,polygonOffset:true,polygonOffsetFactor:-2});
  const fg=G('face',()=>new T.SphereGeometry(HR*1.012,40,40,PI/2-1.02,2.04,PI/2-.98,1.96));mesh(fg,S.fm,hb,[0,0,0],{cast:false,recv:false,s:[1,1.03,.94]});S.fm.map.repeat.set(1,1);
  // hair
  const hm=M(o.hair||0x17100f,{sh:40,sp:0x2c2c34});S.hm=hm;
  if(o.hs!=='none')mesh(G('hcap',()=>new T.SphereGeometry(HR*1.055,36,20,0,7,0,PI*.5)),hm,hb,[0,.045,-.03],{out:OL,r:[-.36,0,0],s:[1,1.0,.98]});
  if(o.hs==='bun'||o.hs==='knot')mesh(G('bun',()=>new T.SphereGeometry(.12,20,16)),hm,hb,o.hs==='knot'?[0,.38,-.08]:[0,.36,-.16],{out:OL,s:o.hs==='knot'?[.6,.8,.6]:[1.1,.9,1]});
  if(o.hs==='long'||o.hs==='lowtail'){S.hairB=mesh(G('hlong',()=>{const N=44,V=[],I=[],U=[],H=10;for(let i=0;i<=N;i++)for(let j=0;j<=H;j++){const u=i/N,v=j/H,a=PI+(u-.5)*PI*1.16,R=.385+.035*sin(v*PI)-.05*v+.012*sin(u*70)*v,ln=1.02+.07*sin(u*41)+.05*sin(u*97)-.30*Math.abs(u-.5);V.push(sin(a)*R,.12-v*ln,cos(a)*R*(1-.18*v));U.push(u,1-v);if(i<N&&j<H){const k=i*(H+1)+j;I.push(k,k+H+1,k+1,k+1,k+H+1,k+H+2)}}const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(V,3));g.setAttribute('uv',new T.Float32BufferAttribute(U,2));g.setIndex(I);g.computeVertexNormals();return g}),hairM(o.hb1,o.hb2),hb,[0,0,0],{});for(const s of[-1,1])mesh(G('hside',()=>cap(.055,.55)),hm,hb,[s*.325,-.24,.05],{out:OL,r:[0,0,s*.03]});if(o.hs==='lowtail')S.hairB.scale.set(.62,.72,.8)}
  if(o.hat){const st=M(0xffffff,{map:strawTex(),sh:6});const h=grp(hb,[0,.20,0]);mesh(G('kasa',()=>new T.ConeGeometry(.56,.30,40,1,false)),st,h,[0,.13,0],{out:.015});if(o.snowhat)mesh(G('kasas',()=>new T.ConeGeometry(.40,.215,32)),M(0xeaf4ff),h,[0,.185,0]);S.hat=h;h.rotation.x=-.12}
  if(o.cape){const st=M(0xffffff,{map:strawTex(),sh:4,side:T.DoubleSide});for(const[y,r1,r2,h]of[[.44,.235,.44,.34],[.25,.32,.47,.36]])mesh(cyl(r1,r2,h,30,true),st,body,[0,y,-.03],{out:.012})}
  if(o.beard){const b=M(0xe8e4dc,{sh:6});mesh(G('brd',()=>{const g=new T.ConeGeometry(.11,.26,18);g.rotateX(PI);return g}),b,hb,[0,-.40,.20],{out:.011,r:[-.25,0,0],s:[1,1,.6]});for(const s of[-1,1])mesh(cap(.032,.10),b,hb,[s*.075,-.185,.325],{out:.009,r:[0,0,s*1.15]})}
  root.scale.setScalar(o.scale||1);
  S.face=(f={})=>{drawFace(S.fx,{...S.fdef,...f},{bang:o.hs==='kid'?2:(o.hs==='long'||o.hs==='bun')?1:0,hairC:'#'+new T.Color(o.hair||0x17100f).getHexString(),skin:'#'+new T.Color(o.skin).getHexString(),brow:'#'+new T.Color(o.hair||0x17100f).getHexString(),...o.f});S.ft.needsUpdate=true};S.fdef={};S.face();
  S.arms=(L,R)=>{[L,R].forEach((p,i)=>{if(!p)return;const a=S.arm[i];a.rotation.set(p[0],0,(p[1]||0)*a.s);a.e.rotation.set(p[2]||0,0,(p[3]||0)*a.s);a.e.h.rotation.set(p[4]||0,0,0)})};
  S.walk=(ph,am=.55)=>{S.leg.forEach((l,i)=>{const s=sin(ph+i*PI);l.rotation.x=-s*am;l.k.rotation.x=Math.max(0,sin(ph+i*PI+1.9))*am*1.5});body.position.y=(o.robe?.74:.70)+Math.abs(cos(ph))*.03*am*2;if(!S.lockArms){const s=sin(ph)*am*.7;S.arms([s,.10,-.35],[-s,.10,-.35])}body.rotation.z=.03*sin(ph)*am*2};
  S.sit=()=>{S.leg.forEach((l,i)=>{l.rotation.x=-1.45;l.rotation.z=(i?1:-1)*.38;l.k.rotation.x=1.5;});};
  S.kneel=()=>{S.leg.forEach(l=>{l.rotation.x=-1.35;l.k.rotation.x=2.45});body.position.y=.30};
  S.arms([.05,.12,-.25],[.05,.12,-.25]);
  S.fade=v=>{root.traverse(q=>{if(q.isMesh&&q.material){if(!q.userData.m0){q.userData.m0=q.material;q.material=q.material.clone();q.material.onBeforeCompile=q.userData.m0.onBeforeCompile;q.material.customProgramCacheKey=q.userData.m0.customProgramCacheKey;q.material.transparent=true;q.castShadow=false}q.material.opacity=v;q.visible=v>.01;if(q.material.side===T.BackSide&&q.material.isMeshBasicMaterial)q.visible=v>.75}})};
  return S}
let ST;export function strawTex(){return ST||(ST=tex(cv(512,512,x=>{x.fillStyle='#b98f4a';x.fillRect(0,0,512,512);const r=rng(9);for(let i=0;i<900;i++){const v=r();x.strokeStyle=`rgba(${v>.5?'245,214,140':'84,54,20'},${.25+.4*r()})`;x.lineWidth=1.5+2*r();const a=r()*512,y=r()*512;x.beginPath();x.moveTo(a,y);x.lineTo(a+12*r()-6,y+70+60*r());x.stroke()}}),2,1))}
// ---------- nature ----------
function colored(g,c){const C=new T.Color(c),n=g.attributes.position.count,a=new Float32Array(n*3);for(let i=0;i<n;i++)a.set([C.r,C.g,C.b],i*3);g.setAttribute('color',new T.BufferAttribute(a,3));if(g.index)g=g.toNonIndexed();g.deleteAttribute('uv');return g}
export function pineGeo(green='#1f4a4a',snow='#e6f1fb',tr='#3a2622'){const p=[];p.push(colored(cyl(.12,.17,1,10).translate(0,.5,0),tr));for(let i=0;i<5;i++){const r=1.15-.2*i,y=1.0+i*.62;p.push(colored(new T.ConeGeometry(r,1.05,14).translate(0,y+.3,0),green));if(snow)p.push(colored(new T.ConeGeometry(r*.80,.74,14).translate(.03,y+.50,.02),snow))}return mergeGeometries(p)}
export function bareGeo(seed=1,col='#2b1f22',snow){const r=rng(seed),p=[],q=new T.Quaternion(),up=new T.Vector3(0,1,0);(function br(o,d,l,w,n){const g=cyl(w*.62,w,l,7);g.translate(0,l/2,0);q.setFromUnitVectors(up,d);g.applyQuaternion(q);g.translate(o.x,o.y,o.z);p.push(colored(g,col));if(snow&&w<.09&&Math.abs(d.y)<.85){const s=cyl(w*.4,w*.6,l*.9,5);s.translate(0,l/2,0);s.applyQuaternion(q);s.translate(o.x,o.y+w*.7,o.z);p.push(colored(s,snow))}if(n<=0)return;const e=o.clone().addScaledVector(d,l),k=n>3?2:2+(r()>.6);for(let i=0;i<k;i++){const v=d.clone().add(new T.Vector3((r()-.5)*1.7,(r()-.25)*.75,(r()-.5)*1.7)).normalize();br(e,v,l*(.62+.22*r()),w*.62,n-1)}})(new T.Vector3(),new T.Vector3(.06,1,0).normalize(),1.25,.15,4);return mergeGeometries(p)}
export function inst(g,m,list,cast=true){const n=new T.InstancedMesh(g,m,list.length),o=new T.Object3D();list.forEach(([x,y,z,s=1,ry=0],i)=>{o.position.set(x,y,z);o.scale.set(s,s,s);o.rotation.set(0,ry,0);o.updateMatrix();n.setMatrixAt(i,o.matrix)});n.castShadow=cast;n.receiveShadow=true;n.frustumCulled=false;return n}
export function mountains(par,col,dist,h,seed,low,yb=-1){const r=rng(seed),N=vnoise(100,1,14,1,r),N2=vnoise(100,1,46,1,r),v=[],ix=[],n=240;for(let i=0;i<=n;i++){const a=i/n*2*PI,q=(i%n)/n*100,y=h*(.25+.75*N(q,0))+h*.22*N2(q,0);v.push(cos(a)*dist,yb,sin(a)*dist,cos(a)*dist,y,sin(a)*dist);if(i<n){const k=i*2;ix.push(k,k+1,k+2,k+1,k+3,k+2)}}const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(v,3));g.setIndex(ix);const A=new T.Color(low??col),B=new T.Color(col),C=[];for(let i=0;i<v.length/3;i++){const c=i%2?B:A;C.push(c.r,c.g,c.b)}g.setAttribute('color',new T.Float32BufferAttribute(C,3));const m=new T.Mesh(g,new T.MeshBasicMaterial({vertexColors:true,side:T.DoubleSide,fog:false}));m.renderOrder=-5;par.add(m);return m}
export function ground(par,map,rep=24,size=120,amp=.25,flat=3.2,seed=3){const g=new T.PlaneGeometry(size,size,120,120);g.rotateX(-PI/2);const r=rng(seed),N=vnoise(size,size,26,26,r),p=g.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),z=p.getZ(i),k=sm(Math.abs(x),flat*.5,flat*2.2);p.setY(i,(N(cl(x+size/2,0,size-.02),cl(z+size/2,0,size-.02))-.35)*amp*2*k)}g.computeVertexNormals();const t=tex(map,rep,rep);const m=mesh(g,M(0xffffff,{map:t,sh:6,rim:0}),par,[0,0,0],{cast:false});return m}
export function snowfall(par,n=1400,box=[14,9,16],size=.06,seed=7,col=0xffffff){const r=rng(seed),b=[];for(let i=0;i<n;i++)b.push([r(),r(),r(),.6+.8*r(),r()*7]);const g=new T.BufferGeometry(),a=new Float32Array(n*3);g.setAttribute('position',new T.BufferAttribute(a,3));const p=new T.Points(g,new T.PointsMaterial({map:soft(),size,transparent:true,depthWrite:false,color:col,opacity:.95}));p.frustumCulled=false;par.add(p);
  p.tick=(t,c,wind=1,fall=1.1)=>{for(let i=0;i<n;i++){const q=b[i];const f=(v,L)=>((v%L)+L)%L;a[i*3]=c.x-box[0]/2+f(q[0]*box[0]+t*wind*q[3]+.25*sin(t*1.3+q[4])-c.x,box[0]);a[i*3+1]=c.y-box[1]/2+f(q[1]*box[1]-t*fall*q[3]-c.y,box[1]);a[i*3+2]=c.z-box[2]/2+f(q[2]*box[2]+.2*cos(t+q[4])+t*wind*.25-c.z,box[2])}g.attributes.position.needsUpdate=true};return p}
export function puffs(par,n,col=0xffffff,op=.5){const a=[];for(let i=0;i<n;i++){const s=new T.Sprite(new T.SpriteMaterial({map:soft(),color:col,transparent:true,opacity:op,depthWrite:false}));par.add(s);a.push(s)}return a}
