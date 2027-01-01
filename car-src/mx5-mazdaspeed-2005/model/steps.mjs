// every step of every job and fix as plain data for steps.py:  node steps.mjs APP OUT.json
import {writeFileSync} from 'fs';import {resolve} from 'path';const A=resolve(process.argv[2]),m=async f=>(await import(A+'/data/'+f+'.js')).default;
const [parts,procs,jobs,checks]=await Promise.all(['parts','procedures','jobs','checks'].map(m));
const fits=j=>[jobs[j],...Object.values(checks[j]?.ends||{})].map(x=>x.installs?.split('/')[0]).filter(Boolean); // the places a job fits a part in
const nodes=L=>(L||[]).flatMap(p=>parts[p]?.nodes||[]),flat=(L,j)=>(L||[]).flatMap(p=>typeof p==='string'?p:fits(j).includes(p.ifFitted?.split('/')[0])?p.proc:[]);
const run=(name,j,list)=>({name,absent:Object.keys(parts).filter(p=>parts[p].spare).flatMap(p=>parts[p].nodes.flatMap(n=>[n,n+'_r'])),steps:list.flatMap(p=>(procs[p]?.steps||[]).map((s,i)=>({id:`${p} ${i+1}`,part:s.part,nodes:nodes([s.part]),with:nodes(s.with),removes:nodes(s.removes),fits:nodes(s.fits)})))});
const out=[];for(const j in jobs){if(jobs[j].procedures?.length)out.push(run(j,j,flat(jobs[j].procedures,j)));for(const [e,x] of Object.entries(checks[j]?.ends||{}))if(x.procedures?.length)out.push(run(`${j}/${e}`,j,flat(x.procedures,j)))}
writeFileSync(process.argv[3],JSON.stringify(out));
