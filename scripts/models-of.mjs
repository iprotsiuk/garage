// A fingerprint of a car's 3D files, the same for the real files and for the small pointers of a fresh clone
import fs from 'fs';import {createHash} from 'crypto';
const sha=b=>createHash('sha256').update(b).digest('hex');
export const modelsOf=dir=>sha(fs.readdirSync(dir+'/model').filter(f=>f.endsWith('.glb.txt')).sort().map(f=>{const b=fs.readFileSync(`${dir}/model/${f}`);return f+' '+(b.length<400&&/^version https:\/\/git-lfs[^]*sha256:(\w+)/.exec(b)?.[1]||sha(b))}).join('\n')).slice(0,16);
