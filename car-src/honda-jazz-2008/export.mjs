// Reads every mesh of the Jazz model out of its own page and writes them to a folder: node car-src/honda-jazz-2008/export.mjs OUT
// The model: git clone https://github.com/Acorn221/the-jaaaaaazzzzzzzzz && npm install && npm run dev -- --port 5199. Needs the packages in scripts/ and Chrome.
import fs from 'node:fs'; import { createRequire } from 'node:module'
const { default: chrome } = await import(createRequire(new URL('../../scripts/', import.meta.url)).resolve('puppeteer-core'))
const OUT = process.argv[2].replace(/\/?$/, '/'), URL_ = process.env.MODEL || 'http://127.0.0.1:5199/'; fs.mkdirSync(OUT, { recursive: true })
const b = await chrome.launch({ ...(process.env.CHROME ? { executablePath: process.env.CHROME } : { channel: 'chrome' }), args: ['--no-sandbox', '--ignore-gpu-blocklist'], protocolTimeout: 600000 }), p = await b.newPage()
await p.setViewport({ width: 1000, height: 700 }); await p.goto(URL_ + '?quality=phone'); await p.waitForFunction('window.__ready && !window.__batches?.stats.pending', { timeout: 120000 }); await new Promise(r => setTimeout(r, 5000))
// the page's own copy of react-three-fiber knows the scene
await p.evaluate(async () => { const src = await (await fetch('/src/scene/CameraRig.tsx')).text(), m = await import(src.match(/from "([^"]*react-three_fiber[^"]*)"/)[1]); window.__r = (m._roots.get(document.querySelector('canvas')) ?? [...m._roots.values()][0]).store })
const n=await p.evaluate(()=>{
  const s=__r.getState().scene; s.updateMatrixWorld(true); const L=[]; window.__L=L
  let root=null; s.traverse(o=>{if(!root&&o.userData.part==='wheel'){let x=o;while(x.parent&&x.parent!==s)x=x.parent;root=x}})
  window.__root=root
  s.traverse(m=>{ if(!m.isMesh||!m.geometry?.attributes?.position||m.userData.batch||m.name.startsWith('batch'))return
    let vis=true,id=null,panel=null,tap=null,under=false; for(let x=m;x;x=x.parent){if(!x.visible)vis=false;if(x===root)under=true;id??=x.userData.part??null;panel??=x.userData.panel??null;tap??=x.userData.tap??null}
    if(!vis||!under)return; L.push({m,id,panel,tap}) })
  return {n:L.length,root:root.name+'/'+root.type+'/'+root.children.length}
}); console.log(n)
const index=[]; let bytes=0
for(let i=0;i<n.n;i+=60){
  const part=await p.evaluate(([from,to])=>{
    const V=__L[0].m.position.constructor,M4=__L[0].m.matrixWorld.constructor,inv=new M4().copy(__root.matrixWorld).invert()
    const b64=a=>{const u=new Uint8Array(a.buffer,a.byteOffset,a.byteLength);let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode.apply(null,u.subarray(i,i+32768));return btoa(s)}
    const mean=t=>{try{const c=document.createElement('canvas');c.width=c.height=8;const x=c.getContext('2d');const im=t.image;if(im.data){let r=0,g=0,b=0,n=im.width*im.height,k=im.data.length/n,d=im.data;for(let i=0;i<d.length;i+=k){r+=d[i];g+=d[i+1]??d[i];b+=d[i+2]??d[i]}return[r/n,g/n,b/n,1]}x.drawImage(im,0,0,8,8);const d=x.getImageData(0,0,8,8).data;let r=0,g=0,b=0,a=0;for(let i=0;i<256;i+=4){const q=d[i+3]/255;r+=d[i]*q;g+=d[i+1]*q;b+=d[i+2]*q;a+=q}return a?[r/a,g/a,b/a,a/64]:null}catch(e){return null}}
    return __L.slice(from,to).map(({m,id,panel,tap})=>{
      const g=m.geometry,P=g.attributes.position,N=g.attributes.normal,C=g.attributes.color,mats=[m.material].flat(),k=m.isInstancedMesh?m.count:1,ix=g.index,cnt=ix?ix.count:P.count
      const pos=new Float32Array(P.count*3*k),nor=new Float32Array(P.count*3*k),v=new V(),im=new M4(),w=new M4()
      for(let q=0;q<k;q++){ w.copy(inv).multiply(m.matrixWorld); if(m.isInstancedMesh){m.getMatrixAt(q,im);w.multiply(im)}
        const e=w.elements,nm=w.clone().invert().transpose().elements
        for(let j=0;j<P.count;j++){const o=(q*P.count+j)*3; v.fromBufferAttribute(P,j); m.isSkinnedMesh||m.morphTargetInfluences&&m.getVertexPosition?.(j,v); const x=v.x,y=v.y,z=v.z
          pos[o]=e[0]*x+e[4]*y+e[8]*z+e[12];pos[o+1]=e[1]*x+e[5]*y+e[9]*z+e[13];pos[o+2]=e[2]*x+e[6]*y+e[10]*z+e[14]
          if(N){const a=N.getX(j),b=N.getY(j),c=N.getZ(j);let X=nm[0]*a+nm[4]*b+nm[8]*c,Y=nm[1]*a+nm[5]*b+nm[9]*c,Z=nm[2]*a+nm[6]*b+nm[10]*c;const l=Math.hypot(X,Y,Z)||1;nor[o]=X/l;nor[o+1]=Y/l;nor[o+2]=Z/l}}}
      const flip=m.matrixWorld.determinant()<0
      const groups=(g.groups.length&&Array.isArray(m.material)?g.groups:[{start:0,count:cnt,materialIndex:0}]),sets=[]
      for(const r of groups){const a=mats[r.materialIndex]??mats[0];if(!a||a.visible===false)continue;const end=Math.min(r.start+r.count,cnt,(g.drawRange.start+g.drawRange.count)||Infinity),list=new Uint32Array(Math.max(0,end-r.start)*k);let t=0
        for(let q=0;q<k;q++)for(let j=r.start;j+2<end;j+=3){const A=ix?ix.getX(j):j,B=ix?ix.getX(j+1):j+1,D=ix?ix.getX(j+2):j+2,O=q*P.count;list[t++]=A+O;list[t++]=(flip?D:B)+O;list[t++]=(flip?B:D)+O}
        sets.push({ix:b64(list.slice(0,t)),mat:{type:a.type,name:a.name,color:a.color?.toArray(),metal:a.metalness,rough:a.roughness,op:a.opacity,tr:a.transparent,trans:a.transmission??0,side:a.side,coat:a.clearcoat??0,emi:a.emissive?.toArray(),emiI:a.emissiveIntensity,emap:!!a.emissiveMap,map:a.map?mean(a.map):null,alpha:!!a.alphaMap,vc:!!a.vertexColors,test:a.alphaTest}})}
      let col=null;if(C&&mats.some(a=>a.vertexColors)){col=new Float32Array(P.count*3*k);for(let q=0;q<k;q++)for(let j=0;j<P.count;j++){const o=(q*P.count+j)*3;col[o]=C.getX(j);col[o+1]=C.getY(j);col[o+2]=C.getZ(j)}}
      return {id,panel,tap,name:m.name,n:P.count*k,pos:b64(pos),nor:N?b64(nor):null,col:col?b64(col):null,sets}
    })},[i,i+60])
  for(const m of part){const k=index.length,f=`${k}.bin`,buf=[];let off=0;const put=s=>{if(!s)return null;const q=Buffer.from(s,'base64');buf.push(q);const r=[off,q.length];off+=q.length;return r}
    const e={id:m.id,panel:m.panel,tap:m.tap,name:m.name,n:m.n,pos:put(m.pos),nor:put(m.nor),col:put(m.col),sets:m.sets.map(s=>({ix:put(s.ix),mat:s.mat}))};fs.writeFileSync(OUT+f,Buffer.concat(buf));bytes+=off;index.push(e)}
}
// names, part numbers and torques as the model has them
const D = await p.evaluate(async () => { const o = {}; for (const [f, k] of [['numbers', 'NUMBERS'], ['torques', 'TORQUES']]) o[k] = (await import(`/src/data/${f}.ts`))[k]; return o })
const table = t => { const o = {}; let to = []; for (const l of t.trim().split('\n')) if (l[0] === '@') to = l.slice(1).split(','); else if (l.trim()) for (const c of to) (o[c] ??= []).push(l); return o }
fs.writeFileSync(OUT + 'tables.json', JSON.stringify([table(D.TORQUES), table(D.NUMBERS)]))
fs.writeFileSync(OUT + 'index.json', JSON.stringify(index)); console.log(index.length, 'meshes,', (bytes / 1e6).toFixed(0), 'MB'); await b.close()
