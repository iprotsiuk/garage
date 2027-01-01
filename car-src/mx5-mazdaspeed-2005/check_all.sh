#!/bin/sh
# ./check_all.sh [--no-build]                   build every model file, check the whole car, print what is new (40 s without the build; 25 s when run again, only changed parts are worked out)
# ./check_all.sh --no-build --add FOLDER       a job that isn't merged yet (anchors.json and x_<key>.blend): only its joints and what it touches, and that everything still hangs together
# ./check_all.sh --no-build --with FILE.blend  the same for remodeled parts that keep their joints
# The first lines are the ones to look at: parts beside their seat, largest gap first.
# Known failures: spec/known_failures.json, {id: [largest value allowed, reason]}. Exit code 1 for anything that isn't on it or has got worse.
# Full reports in work/: check.txt (line ends, what shows when a part is off), joints.txt (each joint, and parts that cut into each other),
# attach.txt (does everything hang on the body), graph.txt (is each joint complete), steps.txt (every step of every job, needs the app: APP=folder of the car)
cd "$(dirname "$0")" || exit 1; mkdir -p work out
B=1; [ "$1" = --no-build ] && { B=; shift; }
if [ $B ]; then
  ./b.sh model/solids.py > work/b_solids.log 2>&1 || { echo "BUILD FAILED solids"; tail -5 work/b_solids.log; exit 1; }
  rm -f work/build_failed
  for f in model/sys_*.py; do n=$(basename "$f" .py); (./b.sh "$f" > "work/b_$n.log" 2>&1 || { echo "BUILD FAILED $n"; tail -5 "work/b_$n.log"; touch work/build_failed; }) & done; wait
  [ -e work/build_failed ] && { rm work/build_failed; exit 1; }
fi
rm -f work/check.txt work/joints.txt work/attach.txt work/graph.txt work/steps.txt
[ "$1" ] || ./b.sh model/check.py -- --all --max 9999 > work/check.txt 2>&1 &
./b.sh model/joints.py -- --max 9999 "$@" > work/joints.txt 2>&1 &
./b.sh model/attach.py -- "$@" > work/attach.txt 2>&1 &
[ "$1" = --with ] || python3 model/graph.py check "$@" > work/graph.txt 2>&1 &
A="${APP:-../../cars/$(basename "$PWD")}"; [ "$1" = --with ] || [ ! -e "$A/data/jobs.js" ] || ./b.sh model/steps.py -- "$A" "$@" > work/steps.txt 2>&1 &
wait
exec python3 - "$@" <<'P'
import json,os,re,sys
known=json.load(open('spec/known_failures.json'));new=[];seen=set();dead=[]
ran=[c for c in('check','joints','attach','graph','steps') if os.path.exists(f'work/{c}.txt')]
for c in ran:
    end=None;n=k=0
    for l in open(f'work/{c}.txt',errors='replace'):
        l=l.rstrip()
        if l.startswith('-- '):end=l
        if re.match(r'[abcd] .*: PASS',l):print('   ',l)
        if c=='check':m=re.match(r'FAIL ([^|]+?) \| (.*?) \|()',l) or re.match(r'FAIL ([^|]+?) \| (.*)()',l)
        elif c=='graph':m=re.match(r'(DATA) \| (.*)()',l)
        else:m=re.match(r'([A-Z][A-Z ]+[A-Z]) \| (.*?) \| ([\d.]+)',l)
        if not m:continue
        i=f'{c}: {m[1].strip()} | {m[2].strip()}';n+=1;v=float(m[3] or 0)
        if i in known:
            seen.add(i)
            if v<=known[i][0]*1.1+.05:k+=1;continue
            l+=f'   WORSE, was {known[i][0]}'
        new.append((i,l))
    if not end:dead.append(c)
    print(f'{c}: {n} failures, {k} known.',end or 'DID NOT FINISH, see the end of work/'+c+'.txt')
twin=lambda i:re.sub(r'(_r|:r)(?= |$)','',i);ids={i for i,_ in new}
new=[(i,l) for i,l in new if twin(i)==i or twin(i) not in ids]          # both sides fail alike: one line
gap=lambda l:float((re.match(r'[A-Z ]+\| .*? \| ([\d.]+)',l) or [0,0])[1])
SEAT=[(gap(l),l) for i,l in new if ': NO SEAT |' in i];old=[i.split(' | ')[1] for i in known if i in seen and ': NO SEAT |' in i]
if SEAT:
    print(f'\nLOOK HERE FIRST: {len(SEAT)} new places where a part stands beside its seat, in cm')
    for g,l in sorted(SEAT,reverse=True):print(f'NEW NO SEAT {g:7.2f}  '+' | '.join(l.split(' | ')[3:])+f'   [attach: NO SEAT | {l.split(" | ")[1]}]')
if old:print('NO SEAT, known and still open:',', '.join(old))
RANK=['FLOATS','IN PIECES','LEFT HANGING','STILL ON','CUTTING IN','NO JOINT','APART','MISALIGNED','POKES IN','WRONG SIZE'];rank=lambda i:next((n for n,k in enumerate(RANK) if k in i),99)     # what can be seen in the app first, what is only missing in the data last
rest=[(i,l) for i,l in new if ': NO SEAT |' not in i];rest.sort(key=lambda q:(rank(q[0]),q[0].split(' | ')[0],-gap(q[1])))
gone=sorted({re.findall(r'part does not exist: (\S+)',l)[0].strip(',') for i,l in rest if 'part does not exist: ' in l});miss=[q for q in rest if 'part does not exist: ' in q[1]];rest=[q for q in rest if q not in miss]
if gone:print(f'\nNEW {len(miss)} joints name parts that no model file has:',', '.join(gone))
open('work/new.txt','w').write('\n'.join(f'NEW {l}   [{i}]' for i,l in rest))
if rest:print(f'\nThe other {len(rest)} new lines, by weight'+(', all of them in work/new.txt:' if len(rest)>40 else ':'))
for i,l in rest[:40]:print('NEW',l,f'   [{i}]')
for i in known:
    if i not in seen and i.split(':')[0] in ran and len(sys.argv)<2:print('no longer fails, take it off spec/known_failures.json:',i)
sys.exit(bool(new or dead))
P
