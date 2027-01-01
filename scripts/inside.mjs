// Finds what a car hides behind its own parts, closed and with its body hidden, so that the app doesn't draw it: APP=$PWD node scripts/inside.mjs cars/KEY   -> cars/KEY/model/inside.json
// Looks at the car from 900 directions, each mesh in a color of its own, and notes which colors are in the picture. About 8 minutes, in four browsers at once. Again after any change to a 3D file
import fs from 'fs';import path from 'path';import {start} from './serve.mjs';import {modelsOf} from './models-of.mjs';
const dir=process.argv[2].replace(/\/$/,''),N=900,PAGES=2;
// one page's share: every direction from `from` to `to`, of the closed car or of the one without its body
async function look(bare,from,to){
const {g,end}=await start(300,200,false,{car:path.basename(dir)});await g.evaluate(()=>garage.debug.stop());await g.waitForFunction('garage.loaded()&&garage.debug.whole()',{timeout:290000,polling:500});await g.evaluate(()=>garage.debug.stop()); // `whole`: no mesh gives its buffers away in the middle of it
if(bare&&!await g.evaluate(()=>garage.hasBody()&&(garage.stripBody(true),true))){await end();return null}
await g.evaluate(async N=>{
 const {THREE}=await import('/js/scene.js'),{direction}=await import('/js/unseen.js'),d=garage.debug,r=d.renderer,S=2048;
 d.join(false);d.set(9);r.shadowMap.autoUpdate=false;r.shadowMap.needsUpdate=false;let scene=Object.values(d.nodes)[0];while(scene.parent)scene=scene.parent;scene.updateMatrixWorld(true);scene.traverse(o=>o.layers.set(3));
 const color=side=>new THREE.ShaderMaterial({side,uniforms:{id:{value:new THREE.Vector3}},vertexShader:'void main(){gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'uniform vec3 id;void main(){gl_FragColor=vec4(id,1.);}'}),sides=[0,1,2].map(color);
 // what is see-through covers nothing and is always drawn: null. What stands somewhere else than in its 3D file is left out
 const seen={},balls={},list=[],box=new THREE.Box3;
 for(const n in d.nodes){const o=d.nodes[n];if(!o.visible||!d.home[n].p.equals(o.position)||!d.home[n].q.equals(o.quaternion))continue;
  // the ball around the object, for when it is out of place
  const mid=new THREE.Box3().setFromObject(o,true).getCenter(new THREE.Vector3),v=new THREE.Vector3;let far=0;for(const k of ['x','y','z'])mid[k]=+mid[k].toFixed(2);for(const m of o.meshes){const p=m.geometry.attributes.position;for(let i=0;i<p.count;i++)far=Math.max(far,v.fromBufferAttribute(p,i).applyMatrix4(m.matrixWorld).distanceTo(mid))}balls[n]=[...mid.toArray(),Math.ceil(far*100+.01)/100].join();
  seen[n]=o.meshes.map(m=>{const t=[m.material].flat();if(!m.visible||t.some(t=>t.transparent||t.alphaTest||t.alphaMap))return null;const bits=new Uint8Array(Math.ceil(N/8)),k=list.push(bits),id=new THREE.Vector3(k%256,k>>8,0).divideScalar(255);
   m.layers.set(0);box.expandByObject(m);m.material=sides[t[0].side];m.onBeforeRender=()=>{m.material.uniforms.id.value.copy(id);m.material.uniformsNeedUpdate=true};return bits})}
 const c=box.getCenter(new THREE.Vector3),R=box.getSize(new THREE.Vector3).length()/2,cam=new THREE.OrthographicCamera(-R,R,R,-R,.1,4*R),rt=new THREE.WebGLRenderTarget(S,S),seenIds=new Uint32Array(S*S),bytes=new Uint8Array(seenIds.buffer);r.setClearColor(0,0);
 window.lookFrom=i=>{const v=direction(i,N),top=Math.abs(v[1])>.9;cam.position.set(...v).multiplyScalar(2*R).add(c);cam.up.set(0,top?0:1,top?1:0);cam.lookAt(c);r.setRenderTarget(rt);r.clear();r.render(scene,cam);r.readRenderTargetPixels(rt,0,0,S,S,bytes);r.setRenderTarget(null);const e=r.getContext().getError();if(e)throw new Error('the graphics chip reports error '+e+', parts may be missing in the record');let last=0;for(const p of seenIds)if(p!==last){last=p;const k=p&0xffff;if(k)list[k-1][i>>3]|=1<<(i&7)}};
 window.wrapUp=()=>({box:[...box.min.toArray().map(v=>Math.floor(v*10)/10),...box.max.toArray().map(v=>Math.ceil(v*10)/10)],seen:Object.fromEntries(Object.entries(seen).map(([n,l])=>[n,[balls[n],...l.map(b=>!b?'*':btoa(String.fromCharCode(...b)))].join(' ')])),left:Object.keys(d.nodes).filter(n=>d.nodes[n].visible&&!seen[n])});
},N);
const t=Date.now();for(let i=from;i<to;i++){await g.evaluate(i=>window.lookFrom(i),i);if(i%50===49)console.log(`${bare?'without its body':'closed'}: ${i+1-from} of ${to-from} directions, ${Math.round((Date.now()-t)/1000)} s`)}
const found=await g.evaluate(()=>window.wrapUp());await end();return found}
// the shares of one state put together. '' is a mesh that is never in sight
const both=(a,b)=>{if(a==='*')return a;const A=Buffer.from(a,'base64');Buffer.from(b,'base64').forEach((v,i)=>{A[i]|=v});return A.some(v=>v)?A.toString('base64'):''};
const shares=await Promise.all([false,true].flatMap(bare=>Array.from({length:PAGES},(_,i)=>look(bare,Math.round(N*i/PAGES),Math.round(N*(i+1)/PAGES)))));
const states=[0,PAGES].map(i=>shares.slice(i,i+PAGES)).filter(s=>s[0]).map(s=>s.reduce((a,b)=>({...a,seen:Object.fromEntries(Object.entries(a.seen).map(([n,l])=>{const m=b.seen[n].split(' ');return[n,l.split(' ').map((t,i)=>i?both(t,m[i]):t).join(' ')]}))})));
const left=states[0].left;for(const s of states)delete s.left;
fs.writeFileSync(dir+'/model/inside.json',JSON.stringify({of:modelsOf(dir),directions:N,states}).replace(/("seen":\{|",)/g,'$1\n')+'\n');
for(const [i,{seen}] of states.entries()){const all=Object.values(seen).flatMap(s=>s.split(' ').slice(1));console.log(`${i?'without its body':'closed'}: ${all.filter(s=>s==='').length} of ${all.length} meshes are never in sight`)}
if(left.length)console.log('Always drawn, because not in the place of their 3D file: '+left.join(', '));
