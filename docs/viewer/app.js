// SPDX-License-Identifier: GPL-3.0-only
import {clamp, corners, fit, frame, plus, rad, readModel} from './geometry.js';
import {engine} from './engine.js';

const el = id => document.getElementById(id);
const stage = el('stage'), canvas = el('campus');
const smallMotion = matchMedia('(prefers-reduced-motion: reduce)');
const scene = {
  // The default x/y bearing and elevation are those of the Blender cover camera.
  all:    ['双校区全景', '01', 'all',    [-1,55.5,6.1], -51,40.2, 0, .018],
  north:  ['郸城一高',   '03', 'north',  [-2,238,8],    -51,43,   0, .12],
  south:  ['郸城一中',   '50', 'south',  [0,-205,9],    133,43,   0, .14],
  street: ['校园路',     '74', 'street', [0,-21.5,4],   -88,35,  38, .39],
  nclass: ['一高教学区', '03', 'north',  [0,76,8],      -16,31,  76, .30],
  bridge: ['状元桥',     '07', 'north',  [0,218,3],     -38,37,  24, .34],
  track:  ['一高田径场', '08', 'north',  [-45,388,1],   -53,45,  84, .25],
  sclass: ['一中教学区', '50', 'south',  [0,-107,10],   165,30,  77, .29],
  dining: ['风华苑',     '60', 'south',  [61,-170,9],   -142,28, 39, .31],
  courts: ['一中运动场', '63', 'south',  [-39,-244,2],  20,51,   89, .26],
  gate1:  ['一高南门',   '02', 'north',  [0,7,4],       -16,19,  22, .38],
  gate2:  ['一中北门',   '44', 'south',  [0,-47,5],     171,18,  21, .39],
  flats:  ['星海楼',     '68', 'south',  [48,-231,10],  -121,27, 36, .32],
};
const zones = {
  all: corners([-121,-375,-5.4],[113,486,24]),
  north: corners([-121,-8,0],[113,485,23]),
  south: corners([-117,-375,0],[113,-35,24])
};
const stops = ['all','nclass','bridge','track','street','sclass','dining','courts'];
const photos = [
  ['01','双校区全景'],['02','一高南门'],['03','一高教学区'],['05','一高教学楼'],
  ['07','状元桥'],['08','一高田径场'],['74','校园路'],['44','一中北门'],['46','一中校名墙'],
  ['50','一中教学区'],['54','一中教学楼'],['60','风华苑'],['63','一中运动场'],['68','星海楼'],['76','双校区中轴']
];
const pins = {
  all: [['north',77,233,32],['street',63,-21,9],['south',77,-185,33]],
  north: [['track',-49,390,4],['bridge',0,218,6],['nclass',26,88,20],['gate1',0,0,6]],
  south: [['gate2',0,-44,5],['sclass',18,-103,19],['dining',64,-174,19],['courts',-45,-258,4],['flats',55,-231,22]],
  street: [['gate1',0,2,5],['gate2',0,-44,6]]
};
const photoUrl = n => 'images/DC_'+n+'.jpg';
const labels = [];
let selected = validHash(), cam, viewport, renderer, manifest, frameID=0, animation;
let mode='overview', wantDetail=false, manual=false, loadingExtra, ready=false;
let movement, noticeTimer, wheelTimer, tap, dirty=false;
let pinMode=true, white=false, galleryIndex=0, topMode=false, originalAngle;
const active = new Map();
const width = () => Math.max(1,stage.clientWidth);
const height = () => Math.max(1,stage.clientHeight);
const ratio = () => width()/height();
const pressed = (button, value) => button.setAttribute('aria-pressed',String(!!value));

function validHash() {
  const name = location.hash.slice(1);
  return Object.hasOwn(scene,name) ? name : 'all';
}
function showMessage(text, duration=3200) {
  clearTimeout(noticeTimer);
  el('message').textContent = text;
  el('message').hidden = false;
  noticeTimer = setTimeout(() => {el('message').hidden = true}, duration);
}
function defaultView(id) {
  const [, , , at, yaw, pitch, base, slope] = scene[id];
  const c = {at:at.slice(),yaw,pitch,h:base,slope};
  const aspect=ratio();
  if (zones[id]) {
    if (aspect < 1.33) {
      const k=clamp((1.33-aspect)/.78,0,1);
      c.yaw += ((id==='south'?173:-7)-c.yaw)*k;
      c.pitch += 18*k;
    } else if (aspect>1.8) {
      const k=clamp((aspect-1.8)/1.55,0,1);
      c.yaw -= 20*k;
      c.pitch -= 9*k;
    }
    c.h=fit(c,zones[id],aspect,aspect<.85?.83:.915);
  } else {
    const broad=id==='nclass'||id==='sclass';
    c.h=base*Math.max(1,Math.pow((broad?1.42:1.17)/aspect,.72));
  }
  return c;
}
function constrain(c) {
  c.h=clamp(c.h,6,Math.max(740,defaultView('all').h*1.55));
  c.pitch=clamp(c.pitch,9,89.96);
  c.at[0]=clamp(c.at[0],-128,124);
  c.at[1]=clamp(c.at[1],-381,492);
  c.at[2]=clamp(c.at[2],0,36);
}
function paint() {
  frameID=0;
  if (!ready) return;
  if (animation) {
    const {from,to,start,duration} = animation;
    const p=clamp((performance.now()-start)/duration,0,1);
    const e=p*p*(3-2*p);
    const lerp = (a,b) => a+(b-a)*e;
    cam={at:from.at.map((v,i)=>lerp(v,to.at[i])), yaw:lerp(from.yaw,to.yaw),
         pitch:lerp(from.pitch,to.pitch),slope:lerp(from.slope,to.slope),
         h:Math.exp(lerp(Math.log(from.h),Math.log(to.h)))};
    if (p>=1) {cam=to;animation=null}
  }
  viewport=frame(cam,width(),height());
  renderer.render(viewport,mode,white,!!(animation||active.size||wheelTimer));
  const degrees=Math.atan2(viewport.right[1],viewport.up[1])/rad;
  el('needle').style.transform='rotate('+degrees+'deg)';
  drawPins();
  if (animation) draw();
}
function draw() {
  if (!frameID && ready) frameID=requestAnimationFrame(paint);
}
function fly(to, smooth=true) {
  animation=null;
  if (smooth && ready && !smallMotion.matches) {
    to.yaw+=Math.round((cam.yaw-to.yaw)/360)*360;
    animation={from:cam,to,start:performance.now(),duration:720};
  } else cam=to;
  draw();
}
function makePin(id) {
  const p=document.createElement('button');
  p.type='button';
  p.className='pin';
  p.dataset.scene=id;
  p.textContent=scene[id][0];
  p.title='切换至'+scene[id][0];
  p.hidden=true;
  el('pins').appendChild(p);
  return p;
}
function updatePins() {
  el('pins').replaceChildren();
  labels.length=0;
  const roster=pins[selected] || pins[scene[selected][2]];
  for (const [id, ...xyz] of roster) if (id!==selected)
    labels.push({node:makePin(id),xyz});
}
function drawPins() {
  const taken=[], w=viewport.width, h=viewport.height;
  const busy=animation||active.size||wheelTimer;
  for (const {node,xyz} of labels) {
    const anchor=selected==='all' && ratio()<1 ? [xyz[0]*.25,xyz[1],xyz[2]] : xyz;
    const p=viewport.project(anchor);
    if (!pinMode || busy || !p || (!zones[selected] && selected!=='street' && cam.h<95)) {
      node.hidden=true;continue;
    }
    const x=Math.round(p[0]),y=Math.round(p[1])-20;
    const dock=w<800?68:78;
    if (x<48 || x>w-46 || y<39 || y>h-50 ||
        (y<98 && (x<360||x>w-117)) || (x>w-dock-45 && Math.abs(y-h*.5)<151) ||
        taken.some(([a,b])=>Math.abs(a-x)<100&&Math.abs(b-y)<56)) {
      node.hidden=true;continue;
    }
    node.hidden=false;
    node.style.left=x+'px'; node.style.top=y+'px';
    taken.push([x,y]);
  }
}
function select(id,smooth=true,updateUrl=true) {
  if (!Object.hasOwn(scene,id)) return;
  selected=id; dirty=false; topMode=false;
  pressed(el('top'),false);
  document.querySelectorAll('#areas button').forEach(b=>pressed(b,b.dataset.scene===scene[id][2]));
  document.querySelectorAll('#views button').forEach(b=>pressed(b,b.dataset.scene===id));
  const current=el('views').querySelector('[aria-pressed="true"]');
  if (current) current.scrollIntoView({block:'nearest',inline:'nearest',behavior:'instant'});
  if (updateUrl && location.hash!=='#'+id) history.replaceState(null,'','#'+id);
  el('still').src=photoUrl(scene[id][1]);
  el('still').alt=scene[id][0];
  updatePins();
  fly(defaultView(id),smooth);
  if (ready) requestDetail();
}
function requestDetail() {
  if (!manual && !wantDetail && !navigator.connection?.saveData &&
      !/2g/.test(navigator.connection?.effectiveType || '') &&
      (cam.h<152 || !zones[selected])) detailMode(true);
}
function detailLabel(text) {el('detail').querySelector('span').textContent=text}
async function detailMode(enabled) {
  if (!ready) return;
  wantDetail=enabled;
  pressed(el('detail'),enabled);
  if (!enabled) {
    mode='overview'; detailLabel('增强细节'); draw(); return;
  }
  if (!renderer.has('detail')) {
    if (!loadingExtra) {
      const progress=n=>{if (wantDetail) detailLabel('载入 '+Math.round(n*100)+'%')};
      progress(0);
      el('detail').setAttribute('aria-busy','true');
      loadingExtra=readModel(manifest.detail,progress).then(m=>renderer.upload('detail',m));
    }
    try {await loadingExtra}
    catch (e) {
      wantDetail=false; manual=true; mode='overview';
      showMessage('增强版暂时无法加载，仍可查看轻量模型。');
      pressed(el('detail'),false);detailLabel('重试增强');
      return;
    } finally {loadingExtra=null;el('detail').removeAttribute('aria-busy')}
  }
  if (wantDetail) {mode='detail';detailLabel('增强细节');draw()}
}

function interact() {
  dirty=true;animation=null;
  if (topMode) {topMode=false;pressed(el('top'),false)}
}
function pointOf(e) {
  const r=canvas.getBoundingClientRect();
  return [e.clientX-r.left,e.clientY-r.top];
}
function atScreen(x,y) {
  return frame(cam,width(),height()).ground(x,y);
}
function pan(before,after) {
  const a=atScreen(...before), b=atScreen(...after);
  cam.at=plus(cam.at,plus(a,b,-1));
}
function zoom(scale, center, mark=true) {
  if (!ready) return;
  if (mark) interact();
  const target=center?atScreen(...center):cam.at.slice();
  const old=cam.h;
  cam.h*=scale;
  constrain(cam);
  cam.at=plus(target,plus(cam.at,target,-1),cam.h/old);
  constrain(cam); draw();
  requestDetail();
}
function midpoint([a,b]) {return [(a[0]+b[0])*.5,(a[1]+b[1])*.5]}
function dist([a,b]) {return Math.hypot(a[0]-b[0],a[1]-b[1])}
canvas.addEventListener('pointerdown',e=>{
  if (!ready||e.button>2) return;
  canvas.setPointerCapture(e.pointerId);
  active.set(e.pointerId,pointOf(e));
  movement={time:performance.now(),start:pointOf(e),moved:active.size!==1};
  animation=null;
  canvas.classList.add('dragging');
});
canvas.addEventListener('pointermove',e=>{
  if (!active.has(e.pointerId)) return;
  const p=pointOf(e),old=active.get(e.pointerId),before=[...active.values()];
  const dx=p[0]-old[0],dy=p[1]-old[1];
  if (Math.hypot(...plus(movement.start,p,-1))>4) movement.moved=true;
  if (!movement.moved && active.size===1) return;
  active.set(e.pointerId,p);
  const after=[...active.values()];
  interact();
  if (active.size===2) {
    const a=midpoint(before), b=midpoint(after);
    pan(a,b);
    zoom(clamp(dist(before)/Math.max(2,dist(after)),.66,1.5),b,false);
  } else if (active.size===1) {
    if (e.shiftKey || (e.buttons&6)) pan(old,p);
    else {cam.yaw-=dx*.28;cam.pitch+=dy*.25}
  }
  constrain(cam);draw();
});
function endPointer(e) {
  if (!active.has(e.pointerId)) return;
  const p=active.get(e.pointerId);
  active.delete(e.pointerId);
  if (e.type==='pointerup' && movement && !movement.moved && !active.size &&
      performance.now()-movement.time<320 && e.button===0) {
    if (tap && performance.now()-tap.time<335 && dist([tap.p,p])<26) {
      zoom(.5,p); tap=null;
    } else tap={p,time:performance.now()};
  }
  if (!active.size) canvas.classList.remove('dragging');
  else movement.moved=true;
  draw();
}
for (const k of ['pointerup','pointercancel','lostpointercapture']) canvas.addEventListener(k,endPointer);
canvas.addEventListener('contextmenu',e=>e.preventDefault());
canvas.addEventListener('wheel',e=>{
  e.preventDefault();
  const n=e.deltaY*(e.deltaMode?16:1);
  clearTimeout(wheelTimer);
  wheelTimer=setTimeout(()=>{wheelTimer=null;draw()},140);
  zoom(Math.exp(clamp(n*.0015,-.58,.58)),pointOf(e));
},{passive:false});

function toggleTop() {
  if (!ready) return;
  topMode=!topMode;dirty=true;pressed(el('top'),topMode);
  if (topMode) {
    originalAngle={yaw:cam.yaw,pitch:cam.pitch,slope:cam.slope,h:cam.h};
    const target={...cam,pitch:89.96,slope:.025};
    if (zones[selected]) target.h=Math.max(cam.h,fit(target,zones[selected],ratio(),.92));
    fly(target);
  } else fly({...cam,...originalAngle});
}
function keys(e) {
  if (el('gallery').open) {
    if (e.key==='ArrowRight') picture(galleryIndex+1);
    if (e.key==='ArrowLeft') picture(galleryIndex-1);
    return;
  }
  if (!ready||el('about').open||e.altKey||e.ctrlKey||e.metaKey) return;
  if (e.key==='Home') select('all');
  else if (['+','='].includes(e.key)) zoom(.78);
  else if (e.key==='-') zoom(1.28);
  else if (e.key.startsWith('Arrow')) {
    interact();
    const dx=(e.key==='ArrowRight')-(e.key==='ArrowLeft'),dy=(e.key==='ArrowUp')-(e.key==='ArrowDown');
    if (e.shiftKey) pan([width()/2,height()/2],[width()/2-dx*50,height()/2+dy*50]);
    else {cam.yaw+=dx*8;cam.pitch+=dy*6}
    constrain(cam);draw();
  } else return;
  e.preventDefault();
}
function picture(num) {
  galleryIndex=(num+photos.length)%photos.length;
  const [n,title]=photos[galleryIndex];
  el('photoTitle').textContent=title+' · Blender 渲染';
  el('photo').alt=title; el('photo').src=photoUrl(n);
  el('counter').textContent=String(galleryIndex+1).padStart(2,'0')+' / '+photos.length;
}

for (const name of stops) {
  const button=document.createElement('button'),img=document.createElement('img');
  button.dataset.scene=name;img.src=photoUrl(scene[name][1]);img.alt='';img.decoding='async';
  img.fetchPriority='low';
  button.append(img,document.createTextNode(scene[name][0]));
  el('views').append(button);
}
document.addEventListener('click',e=>{
  const target=e.target.closest('[data-scene]');
  if (target) {e.preventDefault();select(target.dataset.scene)}
  if (e.target.closest('.close')) e.target.closest('dialog').close();
  if (e.target.tagName==='DIALOG') {
    const r=e.target.getBoundingClientRect();
    if (e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom) e.target.close();
  }
});
el('in').onclick=()=>zoom(.7);
el('out').onclick=()=>zoom(1/.7);
el('reset').onclick=()=>select(selected);
el('top').onclick=toggleTop;
el('north').onclick=()=>{interact();fly({...cam,yaw:0})};
el('labels').onclick=()=>{pinMode=!pinMode;pressed(el('labels'),pinMode);draw()};
el('clay').onclick=()=>{white=!white;pressed(el('clay'),white);draw()};
el('detail').onclick=()=>{manual=true;detailMode(!wantDetail)};
el('help').onclick=()=>el('about').showModal();
el('original').onclick=()=>{
  picture(photos.findIndex(t=>t[0]===scene[selected][1]));el('gallery').showModal();
};
el('prev').onclick=()=>picture(galleryIndex-1);
el('nextPic').onclick=()=>picture(galleryIndex+1);
el('retry').onclick=()=>location.reload();
if (!document.fullscreenEnabled) el('fullscreen').hidden=true;
el('fullscreen').onclick=async()=>{
  try {
    if (document.fullscreenElement) await document.exitFullscreen();
    else await document.documentElement.requestFullscreen();
  } catch {showMessage('当前浏览器未启用全屏功能。')}
};
document.addEventListener('fullscreenchange',()=>{
  const label=document.fullscreenElement?'退出全屏':'全屏';
  el('fullscreen').title=label;el('fullscreen').setAttribute('aria-label',label);
});
window.addEventListener('keydown',keys);
window.addEventListener('hashchange',()=>select(validHash(),true,false));
new ResizeObserver(()=>{
  if (!dirty) {animation=null;cam=defaultView(selected)}
  draw();
}).observe(stage);

function usePhotos(reason) {
  ready=false;
  el('loading').hidden=true;
  el('fallback').hidden=false;
  el('reason').textContent=reason;
  stage.classList.add('offline');
}
canvas.addEventListener('webglcontextlost',e=>{
  e.preventDefault();usePhotos('三维视图已暂停');
});
async function start() {
  document.body.classList.remove('poster');
  select(selected,false,false);
  try {
    renderer=engine(canvas);
    const paintImage=new Image();
    paintImage.src='./model/paint.png';
    paintImage.decode().then(()=>{renderer.uploadPaint(paintImage);draw()}).catch(()=>{});
    const response=await fetch('./model/manifest.json');
    if (!response.ok) throw Error('Manifest '+response.status);
    manifest=await response.json();
    const model=await readModel(manifest.overview,n=>{
      el('progress').textContent='载入双校区 '+Math.min(99,Math.floor(n*100))+'%';
      el('loading').querySelector('progress').value=n;
    });
    renderer.upload('overview',model);
    ready=true;
    paint();
    requestAnimationFrame(()=>{
      el('loading').classList.add('gone');
      setTimeout(()=>{el('loading').hidden=true},460);
      requestDetail();
    });
  } catch (e) {
    console.warn('3D preview unavailable',e.message);
    usePhotos(e.message==='WebGL 2'?'当前浏览器未启用 WebGL 2':'暂时无法载入三维模型');
  }
}
start();
