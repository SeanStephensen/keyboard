import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
const $=i=>document.getElementById(i), esc=s=>String(s??'').replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
const fail=m=>{$('load').hidden=false;$('load').textContent=m};
const PITCH=new URLSearchParams(location.search).get('s')==='18x17'?'18x17':'19';
let D;
try{D=await (await fetch(`model-${PITCH}.json`)).json()}catch(e){fail('The 3D model did not load. Reload the page to try again.');throw e}

// ---- scene: x right, y away from the typist, z up, in mm.
let R;try{R=new T.WebGLRenderer({canvas:$('c'),antialias:true})}catch(e){fail('This browser can’t show 3D. Try the page in Safari or Chrome.');throw e}
R.setPixelRatio(Math.min(devicePixelRatio,2));R.localClippingEnabled=true;R.setClearColor(0,0);
const scene=new T.Scene(),cam=new T.PerspectiveCamera(28,1,5,6000);cam.up.set(0,0,1);
scene.add(new T.HemisphereLight(0xffffff,0x9aa0a0,2.1));
const key=new T.DirectionalLight(0xffffff,1.9);key.position.set(-300,-500,700);scene.add(key);
const fill=new T.DirectionalLight(0xffffff,.7);fill.position.set(500,400,150);scene.add(fill);
const rig=new T.Group();scene.add(rig);
const table=new T.Mesh(new T.PlaneGeometry(520,260),new T.MeshBasicMaterial({color:0x7d8583,transparent:true,opacity:.12,side:T.DoubleSide,depthWrite:false}));table.position.set(0,-30,-.3);scene.add(table);
const ctl=new OrbitControls(cam,$('c'));ctl.enableDamping=false;ctl.minDistance=40;ctl.maxDistance=3000;
const plane=new T.Plane(),HI=new T.Color('#c8501e');
const bytes=(s,A)=>{const b=atob(s),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return new A(u.buffer)};
const parts={},meshes=[];
for(const [id,ps] of Object.entries(D.mesh)){
  const inf=D.parts[id],P=parts[id]={id,...inf,pcs:[],on:true};
  for(const m of ps){
    const q=bytes(m.p,Int16Array),v=new Float32Array(q.length);
    for(let i=0;i<q.length;i+=3){v[i]=q[i]/D.q+D.off[0];v[i+1]=q[i+1]/D.q+D.off[1];v[i+2]=q[i+2]/D.q+D.off[2]}
    const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(v,3));g.setIndex(new T.BufferAttribute(bytes(m.i,Uint16Array),1));g.computeVertexNormals();
    const col=new T.Color(m.c),mat=new T.MeshLambertMaterial({color:col.clone(),clippingPlanes:[],polygonOffset:true,polygonOffsetFactor:1,polygonOffsetUnits:1});
    // the inside of a cut solid, drawn flat, reads as a filled section
    const cap=new T.MeshBasicMaterial({color:col.clone().multiplyScalar(.72),side:T.BackSide,clippingPlanes:[]});
    const lm=new T.LineBasicMaterial({color:0x1e1f1d,transparent:true,opacity:.38,clippingPlanes:[]});
    const a=new T.Mesh(g,mat),b=new T.Mesh(g,cap),l=new T.LineSegments(new T.EdgesGeometry(g,28),lm),o=new T.Group();
    o.add(a,b,l);b.visible=false;rig.add(o);a.userData.id=id;meshes.push(a);
    P.pcs.push({o,a,b,l,col,s:m.s});
  }
}
// ---- state
const S={ex:0,ax:'',cut:.5,flip:1,see:false,wire:false,sel:null,iso:null,tab:'problems',step:0,ghost:{},anim:0};
const inStep=()=>S.tab==='assembly';
const caseIds=['tray_L','tray_R','cover_L','cover_R'],seeIds=[...caseIds,'keycaps_L','keycaps_R','switches_L','switches_R','pcb_L','pcb_R','screen','knob'];
function stepOf(){const m={};D.steps.forEach((s,i)=>s.adds.forEach(p=>m[p]=i));return m}
const STEP=stepOf();
const wires=new T.Group();rig.add(wires);
const RNG={x:[D.bounds[0][0],D.bounds[1][0]],y:[D.bounds[0][1],D.bounds[1][1]],z:[D.bounds[0][2],D.bounds[1][2]]};
const MV=D.steps.findIndex(s=>s.moves);
function offsetFor(P,pc){
  const v=new T.Vector3(...(P.ex||[0,0,0]));if(P.sx)v.x+=P.sx*pc.s;return v.multiplyScalar(S.ex)}
let arrows=new T.Group();rig.add(arrows);
function apply(){
  const st=inStep()?D.steps[S.step]:null;
  rig.updateMatrixWorld(true);
  const cutOn=S.ax&&!st;
  if(cutOn){const n=new T.Vector3();n[S.ax]=-S.flip;const [a,b]=RNG[S.ax],c=a+(b-a)*S.cut;plane.set(n,c*S.flip);plane.applyMatrix4(rig.matrixWorld)}
  for(const P of Object.values(parts)){
    let vis=P.on,gh=!!S.ghost[P.id],hi=S.sel===P.id&&!S.isoSel;const base=new T.Vector3();
    if(st){
      const i=STEP[P.id];vis=i<=S.step;gh=false;hi=st.adds.includes(P.id)||(st.moves||[]).includes(P.id);
      if(st.bench&&!D.steps[i].bench)vis=false;
      if(!st.bench&&D.steps[i].bench&&S.step<MV)vis=false;
      if(hi){const d=(st.dirs||{})[P.id]||st.dir;if(d){const k=S.anim*(st.dist||50);base.x-=d[0]*k;base.y-=d[1]*k;base.z-=d[2]*k;if((st.lift||{})[P.id]&&S.anim>.04)base.z+=st.lift[P.id]}}
      if(st.fixed&&st.fixed.includes(P.id)){base.set(0,0,0);hi=false}
    }else{
      if(S.iso&&!S.iso.includes(P.id)){if(S.isoSel)vis=false;else gh=true}
      if(S.see&&seeIds.includes(P.id)&&S.sel!==P.id)gh=true;
    }
    P.gh=gh;P.vis=vis;
    for(const pc of P.pcs){
      pc.o.visible=vis;pc.o.position.copy(st?base:offsetFor(P,pc));
      const m=pc.a.material;if(m.transparent!==gh){m.transparent=gh;m.needsUpdate=true}m.opacity=gh?(caseIds.includes(P.id)?.1:.07):1;m.depthWrite=!gh;
      m.color.copy(pc.col);m.emissive.set(0);
      if(hi&&!gh){m.color.lerp(HI,.55);m.emissive.copy(HI).multiplyScalar(.18)}
      pc.l.material.opacity=gh?(caseIds.includes(P.id)?.22:.06):.42;pc.l.material.color.set(hi&&!gh?0x7a2c0c:0x1e1f1d);
      pc.b.visible=!!cutOn&&!gh;pc.b.material.color.copy(hi?HI:pc.col).multiplyScalar(.72);
      const c=cutOn?[plane]:[];for(const x of [m,pc.b.material,pc.l.material])x.clippingPlanes=c;
    }
  }
  drawWires(st);draw();
}
function centre(id){const P=parts[id],v=new T.Vector3(...P.c);return v.add(P.pcs[0].o.position)}
function drawWires(st){
  wires.children.forEach(w=>{w.geometry.dispose();w.material.dispose()});wires.clear();
  if(!(st?st.wires:S.wire))return;
  D.wires.forEach(([a,b,c],i)=>{
    const A=parts[a],B=parts[b];if(!A.vis||!B.vis)return;
    if(st&&(STEP[a]>S.step||STEP[b]>S.step))return;
    const p=centre(a),q=centre(b),m=p.clone().add(q).multiplyScalar(.5);m.y-=5+i%4*1.5;m.z+=(i%3-1)*4;
    const t=new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3([p,m,q]),20,.55,6),new T.MeshBasicMaterial({color:c,depthTest:false,transparent:true}));t.renderOrder=5;wires.add(t)})}
function draw(){R.render(scene,cam)}
function size(){const r=$('stage').getBoundingClientRect();if(!r.width||!r.height)return;R.setSize(r.width,r.height,false);const o=cam.aspect;cam.aspect=r.width/r.height;cam.updateProjectionMatrix();draw();return o}
function bounds(ids){const b=new T.Box3();rig.updateMatrixWorld(true);for(const P of Object.values(parts))if(P.vis&&(!ids||ids.includes(P.id)))for(const pc of P.pcs)b.expandByObject(pc.a);return b}
let tw=0;
function look(dir,ids,pad=1){
  const b=bounds(ids);if(b.isEmpty())return;const c=b.getCenter(new T.Vector3()),r=Math.max(b.getSize(new T.Vector3()).length()/2,22);
  const h=Math.tan(cam.fov*Math.PI/360),d=r/Math.sin(Math.atan(h*Math.min(1,cam.aspect)))*.84*pad;
  const to=c.clone().add(new T.Vector3(...dir).normalize().multiplyScalar(d)),p0=cam.position.clone(),t0=ctl.target.clone(),n=++tw,s=performance.now(),dur=calm||!ready?0:380;
  const go=t=>{if(n!==tw)return;const k=dur?Math.min(1,(t-s)/dur):1,e=k*k*(3-2*k);
    ctl.target.lerpVectors(t0,c,e);
    const a=p0.clone().sub(t0),z=to.clone().sub(c),L=a.length()+(z.length()-a.length())*e;const v=a.normalize().lerp(z.normalize(),e);if(v.length()<.05)v.x+=.3;
    cam.position.copy(ctl.target).add(v.normalize().multiplyScalar(L));cam.lookAt(ctl.target);ctl.update();draw();if(k<1)requestAnimationFrame(go)};
  dur?requestAnimationFrame(go):go(s)}
let ready=false;ctl.addEventListener('change',draw);ctl.addEventListener('start',()=>tw++);
// ---- picking
const ray=new T.Raycaster();let down=null;
$('c').addEventListener('pointerdown',e=>{down=[e.clientX,e.clientY]});
$('c').addEventListener('pointerup',e=>{if(!down||Math.hypot(e.clientX-down[0],e.clientY-down[1])>6)return;down=null;
  const r=$('c').getBoundingClientRect();ray.setFromCamera(new T.Vector2((e.clientX-r.left)/r.width*2-1,1-(e.clientY-r.top)/r.height*2),cam);
  const cutOn=S.ax&&!inStep(),ms=meshes.filter(m=>{const P=parts[m.userData.id];return P.vis&&!P.gh});
  meshes.forEach(m=>m.material.side=cutOn?T.DoubleSide:T.FrontSide);
  const h=ray.intersectObjects(ms,false).find(h=>!cutOn||plane.distanceToPoint(h.point)>=0);
  meshes.forEach(m=>m.material.side=T.FrontSide);
  select(h?h.object.userData.id:null)});
// ---- panels
function select(id,list){S.sel=id;if(list||!id||S.isoSel){S.isoSel=false;S.iso=id&&list&&!S.ex&&!S.ax?[id]:null}card();if(S.tab==='parts')mark();apply()
  if(id&&innerWidth>860)$('scroll').scrollTop=0;else if(id){const y=$('side').offsetTop-$('left').offsetHeight;if(scrollY>y)scrollTo({top:y})}}
const ST={clash:'Doesn’t fit yet',placeholder:'Placeholder: size or design not final',proposed:'Proposed, not approved by you yet'};
const stages={0:'Owner’s spares, nothing to buy',1:'First order, once this review is approved (DigiKey and holykeebs)',2:'After the iPad test (switches, keycap print)',3:'By about 20 January (boards, sockets, case print, screws)'};
function card(){
  const c=$('card'),P=parts[S.sel];c.hidden=!P;if(!P)return;
  const r=(k,v)=>v?`<dt>${k}</dt><dd>${v}</dd>`:'';
  c.innerHTML=`<h2>${esc(P.n)}</h2>${P.st?`<p class="warn"><b>${ST[P.st]}</b></p>`:''}<p>${esc(P.what)}</p>
  <dl>${r('Part number',esc(P.pn))}${r('Quantity',P.q>1?P.q+' in this half':P.q)}${r('Exact part',esc(P.maker))}${r('Made by',esc(P.made))}${r('Material',esc(P.mat))}${r('Size, mm',esc(P.size))}${r('Size from',esc(P.src))}${r('Size is',P.basis?esc({drawing:'From a drawing',['maker page']:'From the maker’s page, not a drawing',guessed:'Guessed, check on a real part',ours:'Ours to design'}[P.basis]+(P.basisNote?': '+P.basisNote:'')):'')}${r('Weight',P.w?`${P.w} g${P.q>1?' in total':''}${P.est||!P.src&&P.maker?' (estimate)':''}`:'')}${r('Shop',P.link?`<a href="${esc(P.link)}">${esc(P.shop)}</a>`:esc(P.shop))}${r('Shop number',esc(P.dk))}${r('Price, CAD',esc(P.price))}${r('Stock',esc(P.checked))}${r('Order',stages[P.stage])}${r('Ordered for',esc(P.test))}${r('Goes in at',`<button data-goto="${STEP[P.id]}">Step ${STEP[P.id]+1}</button>`)}</dl>
  ${P.flag?`<p class="warn">${esc(P.flag)}</p>`:''}
  <div class="row"><button data-act="iso" aria-pressed="${!!S.isoSel}">Isolate</button><button data-act="ghost" aria-pressed="${!!S.ghost[P.id]}">See through</button><button data-act="hide">${P.on?'Hide':'Show'}</button><button data-act="close">Close</button></div>`}
$('card').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;const id=S.sel;
  if(b.dataset.goto){S.sel=null;card();tab('assembly',+b.dataset.goto);return}
  const a=b.dataset.act;if(inStep()&&a!=='close'){tab('parts');S.sel=id}
  if(a==='iso'){S.isoSel=!S.isoSel;S.iso=S.isoSel?[id]:null;if(!S.isoSel)setTimeout(()=>look([1,-1.5,.8]))}
  if(a==='ghost')S.ghost[id]=!S.ghost[id];
  if(a==='hide'){parts[id].on=!parts[id].on}
  if(a==='close'){select(null);return}
  card();if(S.tab==='parts')mark();apply();if(a==='iso'&&S.isoSel)look([1,-1.2,.7],S.iso)});
function partsHtml(){
  return `<p>${Object.keys(parts).length} kinds of part, about ${D.total} g in all. Click one to find it.</p><div class="row"><button id="allon">Show all</button><button id="alloff">Hide all</button></div>`+D.groups.map(g=>`<h3>${esc(g)}</h3>`+Object.values(parts).filter(P=>P.g===g).map(P=>`<div class="li" data-row="${P.id}"><button class="nm" data-sel="${P.id}">${esc(P.n)}${P.q>1?` <span class="s">x ${P.q}</span>`:''}${P.st==='clash'?' <span class="warn">(doesn’t fit yet)</span>':P.st==='placeholder'?' <span class="s">(placeholder)</span>':''}</button><button class="ey" data-eye="${P.id}"></button></div>`).join('')).join('')+
  `<p class="s">For the hexagon-accent trials, Escape, the left click, the stick openings and the knob can each be switched to a hexagon in the model.</p><h3>On the order list but not in the model</h3><ul>${D.notModelled.map(n=>`<li><b>${esc(n[1])}</b> <span class="s">${esc(n[0])}</span><br>${esc(n[2])}</li>`).join('')}</ul>
  <p class="s">Prices are CAD unless marked; stock dates are when it was read. 3D view made with three.js (MIT licence).</p>`}
function mark(){document.querySelectorAll('[data-row]').forEach(r=>{const P=parts[r.dataset.row];r.classList.toggle('off',!P.on);r.firstChild.setAttribute('aria-pressed',S.sel===P.id);const e=r.lastChild;e.textContent=P.on?'Hide':'Show';e.setAttribute('aria-label',(P.on?'Hide ':'Show ')+P.n)})}
function problemsHtml(){
  const n=D.problems.length;return `<h2>${n} things found while building this model</h2><p>Each one is solved in the model or has a proposed solution. Spacing shown: <b>${PITCH==='19'?'19 mm':'18 \u00d7 17 mm'}</b> (open until your iPad test; switch it under the view). Halves: left ${esc(D.sizes.L)}, right ${esc(D.sizes.R)}, ${D.checks.clear.L.key_top} mm from the desk to the key tops.</p>`+
  D.problems.map((p,i)=>`<section class="pb"><h3>${i+1}. ${esc(p.t)}</h3><p class="st ${/^(F|Solved|Closed)/.test(p.lvl)?'':'warn'}">${esc(p.lvl)}</p><p>${esc(p.d)}</p><p><b>Solution:</b> ${esc(p.s)}</p>${p.t2?`<p class="s"><b>Backup or still open:</b> ${esc(p.t2)}</p>`:''}<button data-prob="${i}">Show me</button></section>`).join('')+
  `<h3>What was checked</h3><p>Every part against every other part (${D.checks.overlaps.length?'the only overlaps are the hexagon caps on the switches, in the accent problem':'no overlaps'}), and the straight path each part takes into place in assembly order (nothing blocked). Both halves together weigh about ${D.total} g.</p><p class="s">Not checked: wire routes, the board layout itself (not drawn yet), how tight printed parts fit, and sizes marked as estimates.</p>`+(D.notes||[]).map(n=>`<h3>${esc(n.h)}</h3>${n.p?`<p>${esc(n.p)}</p>`:''}${n.rows?`<table class="nt">${n.rows.map((r,i)=>`<tr>${r.map(c=>i?`<td>${esc(c)}</td>`:`<th>${esc(c)}</th>`).join('')}</tr>`).join('')}</table>`:''}${n.li?`<ul>${n.li.map(x=>`<li>${esc(x)}</li>`).join('')}</ul>`:''}`).join('')}
function stepHtml(){const s=D.steps[S.step],i=S.step,ns=[...s.adds,...(s.moves||[])];
  return `<div class="row"><button id="prev" ${i?'':'disabled'}>Previous</button><button id="next" class="go" ${i<D.steps.length-1?'':'disabled'}>Next step</button><button id="again" ${s.dir?'':'hidden'}>Replay</button></div>
  <h2 style="margin-top:16px">Step ${i+1} of ${D.steps.length}: ${esc(s.title)}</h2>${s.warn?`<p class="warn">${esc(s.warn)}</p>`:''}<p>${esc(s.do)}</p>
  ${s.adds.length?`<h3>Parts</h3><ul>${s.adds.map(p=>`<li>${esc(parts[p].n)}${parts[p].q>1?', '+parts[p].q:''} <span class="s">${esc(parts[p].pn)}</span></li>`).join('')}</ul>`:''}
  <h3>Tools</h3><p>${esc(s.tools)}</p><h3>Check before moving on</h3><p>${esc(s.check)}</p>
  <ol class="steps">${D.steps.map((q,j)=>`<li><button data-step="${j}" ${j===i?'aria-current="step"':''}>${j+1}. ${esc(q.title)}</button></li>`).join('')}</ol>`}
let an=0;
function play(){const st=D.steps[S.step],n=++an;if(calm||!st.dir){S.anim=0;apply();return}
  const t0=performance.now()+650,dur=1300;S.anim=1;apply();
  const go=t=>{if(n!==an||!inStep())return;const k=Math.max(0,Math.min(1,(t-t0)/dur));S.anim=1-(1-(1-k)**3);apply();if(k<1)requestAnimationFrame(go);else{S.anim=0;apply()}};requestAnimationFrame(go)}
function showStep(i){S.step=i;$('body').innerHTML=stepHtml();S.anim=0;apply();look(D.steps[i].view,null,1.12);play();$('scroll').scrollTop=0;sync()}
function tab(t,step){const was=S.tab;S.tab=t;an++;S.anim=0;
  for(const x of ['problems','parts','assembly'])$('t-'+x).setAttribute('aria-selected',x===t);
  $('bar').querySelectorAll('button,input').forEach(b=>{if(b.id!=='reset')b.disabled=t==='assembly'});
  $('tip').textContent=t==='assembly'?'New parts are orange.':'Drag to turn, scroll or pinch to zoom. Click a part for its details.';
  if(t==='assembly'){clear();controls();showStep(step??S.step)}
  else{$('body').innerHTML=t==='parts'?partsHtml():problemsHtml();if(t==='parts')mark();controls();apply();if(was==='assembly')look([1,-1.5,.8])}
  $('scroll').scrollTop=0;try{history.replaceState(null,'','#'+t)}catch{}}
function sync(){if(innerWidth<=860){const y=$('side').offsetTop-$('left').offsetHeight;if(scrollY>y)scrollTo({top:y})}}
$('body').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;const d=b.dataset;
  if(d.sel)select(S.sel===d.sel?null:d.sel,true);
  else if(d.eye){parts[d.eye].on=!parts[d.eye].on;card();mark();apply()}
  else if(b.id==='allon'||b.id==='alloff'){for(const P of Object.values(parts))P.on=b.id==='allon';S.iso=null;S.isoSel=false;S.ghost={};card();mark();apply()}
  else if(d.step)showStep(+d.step);
  else if(b.id==='prev')showStep(S.step-1);else if(b.id==='next')showStep(S.step+1);else if(b.id==='again')play();
  else if(d.prob){const p=D.problems[d.prob];clear();S.iso=p.p;S.ex=p.explode||0;if(p.slice){S.ax=p.slice[0];const [a,z]=RNG[S.ax];S.cut=(p.slice[1]-a)/(z-a);S.flip=p.view['xyz'.indexOf(S.ax)]>0?1:-1}
    controls();apply();look(p.view,p.p,p.explode?1.1:1.45)}});
function clear(){S.ex=0;S.ax='';S.cut=.5;S.flip=1;S.see=false;S.wire=false;S.sel=null;S.iso=null;S.isoSel=false;S.ghost={};for(const P of Object.values(parts))P.on=true;card()}
function controls(){const a=inStep();$('ex').value=S.ex*100;$('cut').value=S.cut*1000;$('cut').disabled=$('flip').disabled=a||!S.ax;
  document.querySelectorAll('[data-ax]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.ax===S.ax));
  $('see').setAttribute('aria-pressed',S.see);$('wire').setAttribute('aria-pressed',S.wire)}
$('ex').oninput=e=>{S.ex=e.target.value/100;apply()};$('ex').onchange=()=>look(cam.position.clone().sub(ctl.target).toArray());
$('cut').oninput=e=>{S.cut=e.target.value/1000;apply()};
$('flip').onclick=()=>{S.flip*=-1;apply()};
document.querySelectorAll('[data-ax]').forEach(b=>b.onclick=()=>{S.ax=b.dataset.ax;S.flip=S.ax==='x'?(cam.position.x>0?1:-1):S.ax==='y'?(cam.position.y>-30?1:-1):1;controls();apply()});
document.querySelectorAll('[data-s]').forEach(b=>{b.setAttribute('aria-pressed',b.dataset.s===PITCH);b.onclick=()=>{if(b.dataset.s!==PITCH)location.search='?s='+b.dataset.s}});
$('see').onclick=()=>{S.see=!S.see;controls();apply()};$('wire').onclick=()=>{S.wire=!S.wire;if(S.wire)S.see=true;controls();apply()};
$('reset').onclick=()=>{clear();if(inStep()){showStep(S.step);return}controls();if(S.tab==='parts')mark();apply();look([1,-1.5,.8])};
document.querySelectorAll('[data-v]').forEach(b=>b.onclick=()=>look(b.dataset.v.split(',').map(Number)));
for(const t of ['problems','parts','assembly'])$('t-'+t).onclick=()=>tab(t);
$('c').addEventListener('keydown',e=>{const k={ArrowLeft:[1,0],ArrowRight:[-1,0],ArrowUp:[0,-1],ArrowDown:[0,1]}[e.key];if(!k)return;e.preventDefault();const s=new T.Spherical(),v=cam.position.clone().sub(ctl.target);const q=new T.Quaternion().setFromUnitVectors(cam.up,new T.Vector3(0,1,0));v.applyQuaternion(q);s.setFromVector3(v);s.theta+=k[0]*.15;s.phi=Math.min(3.1,Math.max(.05,s.phi+k[1]*.15));v.setFromSpherical(s).applyQuaternion(q.invert());cam.position.copy(ctl.target).add(v);ctl.update();draw()});
const ro=new ResizeObserver(()=>{size()});ro.observe($('stage'));
$('rev').textContent=`${D.rev}, ${D.date}, ${PITCH==='19'?'19 mm':'18 × 17 mm'} spacing. Nothing has been ordered.`;
cam.position.set(300,-500,350);size();
const h=location.hash.slice(1);tab(['parts','assembly'].includes(h)?h:'problems');if(!inStep())look([1,-1.5,.8]);
ready=true;$('load').hidden=true;
window.lim={S,parts,apply,look};
