import * as THREE from 'three';
import partManifest from './guide/model-parts.js';
import {OrbitControls} from './vendor/OrbitControls.js';
import {GLTFLoader} from './vendor/GLTFLoader.js';
import {guideSteps, hardware, PDF} from './assembly-data.js';
const REPO='https://github.com/boriskozak/orbit-ipad-speaker-case';
const revisionOnly=new Set(['K02R2','K09','P10R2','P15']);
const plateLink=id=>revisionOnly.has(id)?'README.md#revision-files':REPO+(id.startsWith('K')?'/tree/main/print/K1C':'/tree/main/print/P1S');
const $=id=>document.getElementById(id);
const KEY='orbit-assembly-v1', reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
let saved={done:{},step:'overview'};
try { const v=JSON.parse(localStorage.getItem(KEY)); if(v&&typeof v.done==='object')saved=v; }catch{}
let index=Math.max(0,guideSteps.findIndex(s=>s.id===(location.hash.slice(1)||saved.step)));
const save=()=>{try{localStorage.setItem(KEY,JSON.stringify(saved));}catch{$('assembly-storage').textContent='Browser storage is unavailable. Checkmarks last only for this visit.';}};
let modelReady=false, failed=false, mode='3d', nodes={}, manifest={}, activeNodes=[], animation=null, separation=0, dirty=true;
let renderer, scene, camera, controls, focus=new THREE.Vector3(0,70,140), fitRadius=330, fitBox=new THREE.Box3(), cameraView='detail';
const short=['Overview','Prep','Fit tests','Adjuster','Speakers','Bean','Battery','Cartridge','Handle','Roots','Holder','Grilles','Paws','Wiring','Finish'];
const make=(tag,text,className)=>{const e=document.createElement(tag);if(text!==undefined)e.textContent=text;if(className)e.className=className;return e;};
const nav=$('chapter-nav');guideSteps.forEach((s,i)=>{const b=make('button',`${i?String(i).padStart(2,'0')+' · ':''}${short[i]}`);b.dataset.step=s.id;b.onclick=()=>selectStep(i);nav.append(b);});
hardware.forEach(row=>{const tr=make('tr');row.forEach(v=>tr.append(make('td',String(v))));$('hardware-table').append(tr);});
function updateProgress(){const count=guideSteps.slice(1).filter(s=>saved.done[s.id]).length;$('assembly-count').textContent=`${count} / 14`;$('assembly-meter-fill').style.width=`${count/14*100}%`;[...nav.children].forEach((b,i)=>{b.classList.toggle('active',i===index);b.classList.toggle('complete',!!saved.done[guideSteps[i].id]);if(i===index)b.setAttribute('aria-current','step');else b.removeAttribute('aria-current');});}
function selectStep(i){
 index=Math.max(0,Math.min(guideSteps.length-1,i));const s=guideSteps[index];saved.step=s.id;save();history.replaceState(null,'','#'+s.id);stopAnimation();
 $('step-phase').textContent=s.phase;$('step-title').textContent=s.title;$('step-subtitle').textContent=s.subtitle;$('scene-title').textContent=short[index];
 $('step-hardware').replaceChildren(...s.hardware.map(x=>make('li',x)));$('step-hardware').closest('section').hidden=!s.hardware.length;
 $('step-directions').replaceChildren(...s.directions.map(x=>make('li',x)));$('step-note').textContent=s.note;$('step-note').classList.toggle('critical',['fit','adjuster'].includes(s.id));
 $('step-check').textContent=s.check;$('step-complete').checked=!!saved.done[s.id];$('step-complete').closest('label').hidden=index===0;
 $('previous-step').disabled=index===0;$('next-step').disabled=index===guideSteps.length-1;
 $('next-step').textContent=index===guideSteps.length-1?'All steps shown':'Next step';$('step-pdf').href=PDF+'#page='+s.page;
 $('diagram-image').src='guide/'+s.image+'.png';$('diagram-image').alt=s.title+' — source assembly diagram';$('diagram-caption').textContent=s.id==='paws'?'Current P15 overlay illustration':'Original CAD guide illustration · '+short[index];
 $('step-plates').replaceChildren(...s.plates.map(id=>{const a=make('a',id,'plate-pill');a.href=plateLink(id);a.target='_blank';a.rel='noopener';a.title=revisionOnly.has(id)?'Read the current revision file note':'Open public '+(id.startsWith('K')?'K1C':'P1S')+' print files';return a;}));
 $('selection-info').textContent='Tap a part in 3D to identify it and its print plate.';$('part-label').hidden=true;
 updateProgress();separation=0;$('explode').value=0;$('cutaway').checked=false;
 if(modelReady)configureScene();
 setMode(['tests','adjuster','wiring'].includes(s.scene)?'diagram':'3d');
}
$('previous-step').onclick=()=>selectStep(index-1);$('next-step').onclick=()=>selectStep(index+1);
$('step-complete').onchange=e=>{saved.done[guideSteps[index].id]=e.target.checked;save();updateProgress();};
$('pdf-details').addEventListener('toggle',()=>{const f=$('pdf-details').querySelector('iframe');if($('pdf-details').open&&!f.src)f.src=f.dataset.src;});
$('view-3d').onclick=()=>setMode('3d');$('view-diagram').onclick=()=>setMode('diagram');
function setMode(value){mode=failed?'diagram':value;const wiring=guideSteps[index].scene==='wiring'&&mode==='diagram';$('viewer').hidden=mode!=='3d';$('diagram').hidden=mode!=='diagram'||wiring;$('wiring-view').hidden=!wiring;$('model-loader').hidden=modelReady||failed||mode!=='3d';$('gesture-hint').hidden=mode!=='3d';$('viewer-controls').hidden=mode!=='3d';$('view-3d').setAttribute('aria-pressed',String(mode==='3d'));$('view-diagram').setAttribute('aria-pressed',String(mode==='diagram'));if(mode!=='3d')stopAnimation();else resize();dirty=true;}
const bean=n=>n.startsWith('bean_'), handle=n=>n.startsWith('handle_'), tray=n=>n.startsWith('battery_'), grille=n=>n.includes('grille'), saddle=n=>n.startsWith('saddle_')||n.startsWith('nameplate')||n==='ipad_swing_latch', cat=n=>n.startsWith('cat_');
const offsetAll=n=>{
 if(n==='ipad-installed')return [0,-115,40];if(saddle(n))return [0,-100,0];
 if(n==='bean_left'||n.startsWith('left-speaker'))return [-65,0,0];if(n==='bean_right'||n.startsWith('right-speaker')||cat(n)||n==='paw_inlays')return [65,0,0];
 if(n.startsWith('overlay-'))return [85,-40,12];if(n==='cream_knob_cap')return [65,-80,25];
 if(handle(n))return [n.includes('left')?-35:n.includes('right')?35:0,30,85];
 if(tray(n)||n==='battery-reference')return [0,95,50+(n.includes('lid')?55:0)];
 if(grille(n))return [n.startsWith('left')?-65:65,-105,35];
 if(n.includes('clamp_foot'))return [n.startsWith('left')?-65:65,0,45];
 if(n.includes('base_shim'))return [n.startsWith('left')?-65:65,0,0];return [0,-30,20];
};
function config(n){const s=guideSteps[index].scene;let visible=true,off=[0,0,0];
 if(['overview','finish','wiring','tests','adjuster'].includes(s)){off=offsetAll(n);if(s==='finish')off=n==='ipad-installed'?[0,25.36,54.38]:[0,0,0];}
 else if(s==='cleanup'){visible=['battery_bay_left','battery_bay_right','battery_bridge','handle_sleeve_left','handle_sleeve_right'].includes(n);off=[n.includes('left')?-25:n.includes('right')?25:0,0,n.includes('sleeve')?20:0];}
 else if(s==='speakers'){visible=n==='bean_right'||n==='right-speaker-installed'||n.startsWith('right_base_shim')||n.startsWith('right_clamp_foot');off=n==='right-speaker-installed'?[-85,0,6]:n.includes('clamp_foot')?[0,0,45]:[0,0,0];}
 else if(s==='bean'){visible=bean(n)||n.includes('battery_front_clip')||cat(n)||n==='paw_inlays';off=n==='bean_left'?[-65,0,0]:n==='bean_right'||cat(n)||n==='paw_inlays'?[65,0,0]:n.includes('clip')?[0,-50,20]:[0,0,0];}
 else if(s==='battery'){visible=tray(n)||n==='battery-reference';off=n.includes('lid')?[0,0,115]:n.includes('bridge')?[0,0,75]:n==='battery-reference'?[0,0,40]:n.includes('spacer')?[0,-65,0]:n.includes('left')?[-25,0,0]:[25,0,0];}
 else if(s==='cartridge'){visible=bean(n)||tray(n)||n.includes('battery_front_clip');off=tray(n)?[0,0,110]:n.includes('clip')?[0,-45,20]:[0,0,0];}
 else if(s==='handle'){visible=handle(n);off=n.includes('sleeve')?[0,60,0]:n.includes('left')?[-35,0,0]:n.includes('right')?[35,0,0]:[0,0,35];}
 else if(s==='roots'){visible=bean(n)||handle(n);off=handle(n)?[0,0,80]:[0,0,0];}
 else if(s==='holder'){visible=saddle(n);off=n==='saddle_left'?[-22,0,0]:n==='saddle_right'?[22,0,0]:n.startsWith('nameplate')?[0,-45,10]:[30,0,25];}
 else if(s==='grilles'){visible=n.startsWith('right')&&grille(n);const d=n.includes('M3x6')?72:n.includes('nut')?-28:n.includes('mesh')?38:0;off=[0,-.9063*d,.4226*d];}
 else if(s==='paws'){visible=n==='bean_right'||n==='paw_inlays'||n.startsWith('overlay-')||n==='cream_knob_cap';off=n.startsWith('overlay-')?[0,-35,16]:[0,0,0];}
 return {visible,off};
}
function configureScene(){activeNodes=[];for(const [name,node] of Object.entries(nodes)){const c=config(name);node.visible=c.visible;node.userData.offset=new THREE.Vector3(...c.off);node.position.copy(node.userData.base);node.quaternion.copy(node.userData.baseQuaternion);if(c.visible)activeNodes.push(node);}applyPose(0);frameScene(guideSteps[index].scene!=='overview');setCamera(['bean','battery','cartridge','handle','roots','speakers','cleanup'].includes(guideSteps[index].scene)?'rear':'detail');applyCutaway();}
function applyPose(t){separation=t;for(const node of activeNodes){node.position.copy(node.userData.base).addScaledVector(node.userData.offset,t);node.quaternion.copy(node.userData.baseQuaternion);}
 // Open the actual latch around its pivot before the tablet's illustrative upward move.
 if(guideSteps[index].scene==='finish'&&nodes.ipad_swing_latch){const latch=nodes.ipad_swing_latch;const angle=-Math.PI/2*Math.min(1,t*10);const axis=new THREE.Vector3(0,-Math.sin(65*Math.PI/180),Math.cos(65*Math.PI/180));const pivot=new THREE.Vector3(131.5,-2+178.5*Math.cos(65*Math.PI/180),85+178.5*Math.sin(65*Math.PI/180));const q=new THREE.Quaternion().setFromAxisAngle(axis,angle);latch.position.copy(latch.userData.base).sub(pivot).applyQuaternion(q).add(pivot);latch.quaternion.copy(q).multiply(latch.userData.baseQuaternion);}
 $('explode').value=Math.round(t*100);dirty=true;
}
function frameScene(expanded=true){const box=new THREE.Box3();for(const n of activeNodes){const b=new THREE.Box3().setFromObject(n);box.union(b);if(expanded)box.union(b.clone().translate(n.userData.offset));}if(box.isEmpty())return;fitBox.copy(box);box.getCenter(focus);fitRadius=Math.max(45,box.getSize(new THREE.Vector3()).length()/2);controls.target.copy(focus);}
function setCamera(view){if(!camera)return;cameraView=view;const dir=(view==='front'?new THREE.Vector3(0,-1,.13):view==='rear'?new THREE.Vector3(.45,1,.45):new THREE.Vector3(.7,-1.65,.65)).normalize();
 const right=new THREE.Vector3().crossVectors(new THREE.Vector3(0,0,1),dir).normalize(),up=new THREE.Vector3().crossVectors(dir,right).normalize(),tan=Math.tan(camera.fov*Math.PI/360);let distance=50;
 for(const x of [fitBox.min.x,fitBox.max.x])for(const y of [fitBox.min.y,fitBox.max.y])for(const z of [fitBox.min.z,fitBox.max.z]){const p=new THREE.Vector3(x,y,z).sub(focus);distance=Math.max(distance,Math.abs(p.dot(right))/(tan*camera.aspect)+p.dot(dir),Math.abs(p.dot(up))/tan+p.dot(dir));}
 distance*=1.1;camera.position.copy(focus).addScaledVector(dir,distance);camera.near=.5;camera.far=distance+fitRadius*8;camera.updateProjectionMatrix();controls.target.copy(focus);controls.update();dirty=true;}

function applyCutaway(){const yes=$('cutaway').checked;for(const [name,node]of Object.entries(nodes))node.traverse(o=>{if(!o.isMesh)return;o.material.transparent=yes&&bean(name);o.material.opacity=yes&&bean(name)?.16:1;o.material.depthWrite=!(yes&&bean(name));});dirty=true;}
$('cutaway').onchange=applyCutaway;$('explode').oninput=e=>{stopAnimation();if(modelReady)applyPose(Number(e.target.value)/100);};document.querySelectorAll('[data-camera]').forEach(b=>b.onclick=()=>setCamera(b.dataset.camera));
function stopAnimation(){animation=null;$('play-assembly').textContent='Play assembly';}
$('play-assembly').onclick=()=>{if(!modelReady)return;if(animation){stopAnimation();return;}if(reduced){applyPose(separation>.5?0:1);return;}applyPose(0);frameScene();setCamera(cameraView);applyPose(1);animation={start:performance.now(),duration:3300};$('play-assembly').textContent='Pause animation';};
function resize(){if(!renderer||mode!=='3d')return;const r=$('viewer').getBoundingClientRect();if(!r.width||!r.height)return;renderer.setSize(r.width,r.height,false);camera.aspect=r.width/r.height;camera.updateProjectionMatrix();if(modelReady)setCamera(cameraView);dirty=true;}
const partPlate=n=>{if(n==='bean_left')return'P02';if(n==='bean_right'||n==='paw_inlays')return'P03';if(n==='bean_center')return'K06';if(n.startsWith('overlay-'))return'P15';if(n.includes('grille_mesh'))return'K05';if(n==='left_grille')return'K07';if(n==='right_grille')return'K08';if(n.startsWith('handle_sleeve')||n==='battery_bridge'||n.includes('spacer'))return'K09';if(n==='handle_left'||n==='handle_crown')return'K01';if(n==='handle_right')return'K02R2';if(n==='battery_bay_left')return'K03';if(n==='battery_bay_right')return'K04';if(n.includes('lid'))return'P10R2';if(n==='saddle_left'||n.includes('front_clip'))return'P05';if(n==='saddle_right'||n.includes('shim')||n.includes('foot')&&!n.includes('installed')||n.includes('latch'))return'P06';if(cat(n))return'P13';if(n.startsWith('nameplate')||n==='cream_knob_cap')return'P14';return manifest[n]?.kind==='hardware'?'M3 hardware':'Reference hardware';};
const label=n=>n.replace(/^overlay-/,'Cream cap · ').replaceAll('_',' ').replaceAll('-',' ');
async function init(){try{
 renderer=new THREE.WebGLRenderer({antialias:true,alpha:true,powerPreference:'low-power'});renderer.setPixelRatio(Math.min(devicePixelRatio,1.5));renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.25;renderer.domElement.setAttribute('aria-label','Rotatable Orbit CAD assembly. Drag to rotate; use the buttons for camera views.');$('viewer').append(renderer.domElement);
 scene=new THREE.Scene();camera=new THREE.PerspectiveCamera(34,1,.5,6000);camera.up.set(0,0,1);controls=new OrbitControls(camera,renderer.domElement);controls.enableDamping=false;controls.minDistance=35;controls.maxDistance=4000;controls.addEventListener('change',()=>dirty=true);
 scene.add(new THREE.AmbientLight(0xffffff,1.35));const sky=new THREE.HemisphereLight(0xfff5fa,0xb4bad1,1.5);sky.position.set(0,0,500);scene.add(sky);for(const [p,intensity]of [[[0,-500,800],3],[[500,200,300],2]]){const light=new THREE.DirectionalLight(0xffffff,intensity);light.position.set(...p);scene.add(light);}
 new ResizeObserver(resize).observe($('stage'));resize();
 manifest=partManifest;
 const gltf=await new GLTFLoader().loadAsync('guide/orbit-assembly.glb',e=>{$('load-progress').textContent=e.total?`${Math.round(e.loaded/e.total*100)}% loaded`:'Loading real part geometry…';});
 scene.add(gltf.scene);for(const [name,p]of Object.entries(manifest)){const n=gltf.scene.getObjectByName(name);if(!n)throw Error('Missing model part: '+name);nodes[name]=n;n.userData.base=n.position.clone();n.userData.baseQuaternion=n.quaternion.clone();n.userData.partName=name;n.traverse(o=>{if(o.isMesh){o.userData.partName=name;o.material=new THREE.MeshStandardMaterial({color:p.color,roughness:p.kind==='hardware'?.32:.6,metalness:p.kind==='hardware'?.6:0,side:THREE.DoubleSide});}});}
 modelReady=true;$('model-loader').hidden=true;configureScene();
 const ray=new THREE.Raycaster();let down;
 renderer.domElement.addEventListener('pointerdown',e=>down=[e.clientX,e.clientY]);renderer.domElement.addEventListener('pointerup',e=>{if(!down||Math.hypot(e.clientX-down[0],e.clientY-down[1])>6)return;const rect=renderer.domElement.getBoundingClientRect();ray.setFromCamera(new THREE.Vector2((e.clientX-rect.left)/rect.width*2-1,-(e.clientY-rect.top)/rect.height*2+1),camera);const hits=ray.intersectObjects(activeNodes,true).filter(h=>h.object.isMesh&&h.object.material.opacity>.2);if(!hits.length)return;const name=hits[0].object.userData.partName;const msg=`${label(name)} · ${partPlate(name)}`;$('selection-info').textContent=msg;$('part-label').textContent=msg;$('part-label').hidden=false;});
 const tick=time=>{requestAnimationFrame(tick);if(document.hidden||mode!=='3d')return;if(animation){const t=Math.min(1,(time-animation.start)/animation.duration);applyPose(1-t*t*(3-2*t));if(t===1)stopAnimation();}if(dirty){renderer.render(scene,camera);dirty=false;}};requestAnimationFrame(tick);
 }catch(err){failed=true;$('model-loader').hidden=true;$('view-3d').disabled=true;$('visual-note').textContent='3D could not load on this device. The original diagrams and all step instructions remain available.';setMode('diagram');console.error('Assembly viewer:',err);}
}
window.addEventListener('hashchange',()=>{const i=guideSteps.findIndex(s=>s.id===location.hash.slice(1));if(i>=0)selectStep(i);});
selectStep(index);init();
