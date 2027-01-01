"""Plays every step of every job of the app on the graph and the real shapes.
  ./b.sh model/steps.py -- APP [--add FOLDER ...] [--job NAME]
  STILL ON       a step takes a part off while a fastener that holds it is still in
  LEFT HANGING   after a step something is left on the car that nothing holds any more
  OFF TWICE, ON TWICE, NOT BACK   a part is taken off when it's off, fitted when it's on, or still off at the end
Whether a part runs into others on its way is checked for every car: scripts/moves.mjs. Exit code 1 on any failure."""
import os,sys,subprocess;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from check import *
import graph,glob
from joints import open_file
def hung(c,on):
    """parts that a chain of holding joints ties to the body. Hoses hold nothing else"""
    if not hasattr(c,'holding'):
        w={k for k in list(c.of) if c.soft(k)}
        c.holding={k:{m for i in c.of[k] for m in [c.other(i,k)] if (c.holds(i) or i=='block') and not(k in w and m not in w)} for k in list(c.of)}
    up={'body'};st=['body']
    while st:
        new=(c.holding.get(st.pop(),set())&on)-up;up|=new;st+=new
    return up
def main():
    t0=time.time();add,r=graph.args(sys.argv[sys.argv.index('--')+1:]);app=r[0];only=r[r.index('--job')+1] if '--job' in r else None;out=WORK+'/steps.json'
    if subprocess.run(['node',ROOT+'/model/steps.mjs',app,out]).returncode:raise SystemExit('steps.mjs failed')
    use={o.name:o for o in load()}
    for f in [f for d in [ROOT+'/jobs/'+x for x in os.listdir(ROOT+'/jobs')]+add for f in glob.glob(d+'/x_*.blend')]:
        for k,o in open_file(f).items():
            use[k]=o
            if k not in bpy.context.scene.collection.objects:bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update();c=graph.Car(add,use);F={}
    say=lambda kind,s,what,txt,d=0:F.setdefault((kind,s,what),(d,txt))
    for job in json.load(open(out)):
        if only and not job['name'].startswith(only):continue
        on=set(use)-set(job['absent']);had=set(on);free=on-hung(c,on)
        for s in job['steps']:
            off={n for n in s['removes'] if n in use};dead=off-on-set(s['fits'])
            if dead and not off&on:say('OFF TWICE',s['id'],s.get('part'),job['name'])
            for k in sorted(off&on):
                for i in c.of[k]:
                    b=c.by(i)[0];o=c.other(i,k)
                    if o not in on or o in off:continue
                    for x in (b if isinstance(b,list) else [])+([k_ for k_ in [o] if c.fastener(o) and c.type(i) in('thread','clamp') and not c.fastener(k)]):
                        if x in on and x not in off and any(y in on and y not in off for y in c.next(x)-{k}):say('STILL ON',s['id'],k,f'{x} still holds it ({job["name"]})')
            for x in s['fits']:
                if x in use and x in on and s['fits'] and all(y in on for y in s['fits']):say('ON TWICE',s['id'],s.get('part'),job['name'])
            on|={n for n in s['fits'] if n in use};on-=off          # what a step fits and removes is only shown during it
            for k in sorted(on-hung(c,on)-free-set(s['nodes']+s['with'])):say('LEFT HANGING',s['id'],k,job['name'])
            free|=on-hung(c,on)
        for k in sorted(had-on):say('NOT BACK','end',k,job['name'])
    n=defaultdict(int)
    for (k,s,w),(d,t) in sorted(F.items()):n[k]+=1;print(f'{k} | {s}: {w} | {d:.2f} | {t}')
    print('--',', '.join(f'{k} {v}' for k,v in sorted(n.items())) or 'no failures',f'| {time.time()-t0:.0f} s');sys.stdout.flush();os._exit(bool(F))
if __name__=='__main__':main()
