#!/usr/bin/env python3
"""One command for app updates. Run inside a clone of the repo.

  ./update.py check [--model]                     build and check, on any branch; nothing is committed or pushed
  ./update.py approve 7 COMMIT --read-by "Title"  for the thread that read pull request 7 at COMMIT: it goes into main as soon as GitHub's check has passed
  ./update.py publish "What changed" --page ID    main becomes the next version: print what to publish. Checks only what GitHub hasn't
  ./update.py save "What changed"                 build and check the changes in this clone, save them on main as the next version, print what to publish
  ./update.py models [path ...]                   get the real 3D files for these paths (without paths: what the app loads)
  ./update.py release                             on GitHub, after each merge: copy new 3D files from Git LFS to the release that everyone downloads from
  ./update.py busy                                model files that open branches are changing
  ./update.py back v3                             print what to publish to get v3 back on the app page
  ./update.py live v3 --page ID --news "..."      after publishing: note in VERSIONS.md that v3 is on the app page, the version id it got there, and what is new for users, one --news a line
  ./update.py notes                               on GitHub, after that: tag the live version and write its release from its row in VERSIONS.md
  ./update.py list                                versions, and which one is live

--commit "What changed: path path"   put these paths in a commit of their own. Repeat it: one commit per job, fix or tool.
           What is left goes into the last commit, which carries the version
--model    export the first car's engine bay for the app too (slow), otherwise its model/ is taken as delivered
--accept   save even though the checks found something new. Broken data and errors in the app always stop the update."""
import argparse, base64, concurrent.futures as cf, datetime, hashlib, json, os, re, shutil, subprocess, sys, tempfile, time

if os.name == 'nt' and not sys.flags.utf8_mode:                                      # Windows reads files in the computer's own encoding otherwise
    sys.exit(subprocess.call([sys.executable, '-X', 'utf8', *sys.argv]))

ROOT = os.path.dirname(os.path.abspath(__file__))
PAGE = {'slug': '341302d6-9b11-43c9-90df-47ff10bf3afe', 'artifact_title': 'garage', 'shared_live': 'public'}
LINK = 'https://claude.ai/artifact/7RxhpNPdJeXdHXUJUYG62h'
FIRST = 'mx5-mazdaspeed-2005'                                                        # the car the app opens with. Its 3D files are in Git LFS and its Blender sources have checks
CAR, SOURCES = f'cars/{FIRST}', f'car-src/{FIRST}'
JOINS = f'{CAR}/data/joins.js'
APP = ['index.html', 'app.css', 'js', 'cars', 'lib']
BEFORE = ['data', 'model']                                                           # the first car's folders up to v37, for going back to one of those versions
SYNCED = APP + [SOURCES, 'scripts']                                                  # what the checks look at
REPO, OWNER = 'iprotsiuk/garage', 'iprotsiuk'
KNOWN = os.path.join(ROOT, 'checks', 'known.json')
SHARED = os.environ.get('GARAGE_SHARED', '/mnt/project-files/garage-app')             # a folder with the same files, to save downloads
LFS = ('.blend', '.glb.txt', '.xz')                                                  # as in .gitattributes
RELEASE = '3d-files'                                                                 # the GitHub release with a copy of each 3D file, named by its checksum
FILES = f'https://github.com/{REPO}/releases/download/{RELEASE}/'
NPM = shutil.which('npm') or 'npm'                                                   # on Windows it is npm.cmd
MB = 1024 * 1024
CAR_FILE, CAR_ALL = 24, 40                                                           # MB, the 3D files of a car in cars/: one, and all together. They stay in the history of every clone
TRAILERS = [l for l in os.environ.get('GARAGE_TRAILERS', '').split('|') if l]        # lines for the end of each commit message


def run(*cmd, ok=False, **kw):
    r = subprocess.run(cmd, cwd=kw.pop('cwd', ROOT), text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, **kw)
    if r.returncode and not ok:
        stop(f"{' '.join(cmd)[:120]} failed:\n{r.stdout[-1500:]}")
    return r.stdout if not ok else r


def git(*a, **kw):
    return run('git', *a, **kw)


def stop(why):
    sys.exit('STOPPED: ' + why)


# ---- versions: commits named "v2: ...", and VERSIONS.md for people

def versions():
    """{'v1': commit, 'v2': commit ...}, oldest first. v1 is the first commit of the repo."""
    log = [l.split(' ', 1) for l in git('log', '--reverse', '--format=%H %s').strip().split('\n')]
    return {'v1': log[0][0], **{m[1]: h for h, s in log if (m := re.match(r'(v\d+): ', s))}}


def last():
    return list(versions().values())[-1]


def live():
    return re.search(r'^Live: (v\d+)', open(f'{ROOT}/VERSIONS.md').read(), re.M)[1]


def page_id():
    m = re.search(r'^Live: v\d+, page (\S+)', open(f'{ROOT}/VERSIONS.md').read(), re.M)
    return m and m[1]


def edit_versions(change):
    p = f'{ROOT}/VERSIONS.md'
    t = open(p).read()
    open(p, 'w').write(change(t))


def up_to_date(pull=False):
    git('fetch', '-q', 'origin', 'main')
    if git('branch', '--show-current').strip() != 'main':
        stop('this clone is not on main')
    if pull:
        if git('status', '--porcelain').strip():
            stop('there are unsaved changes in this clone')
        git('merge', '-q', '--ff-only', 'origin/main')
        return
    if int(git('rev-list', '--count', 'HEAD..origin/main')):
        stop('GitHub has newer commits. Run "git pull" first')


def commit(message):
    git('commit', '-qF', '-', input=message + ''.join('\n' * (i == 0) + '\n' + l for i, l in enumerate(TRAILERS)))


def push(app=True):
    """app: the checks that just ran only count for these files, so nobody else may have changed them meanwhile."""
    if git('push', '-q', 'origin', 'main', ok=True).returncode == 0:
        return
    git('fetch', '-q', 'origin', 'main')                      # someone pushed while the checks ran
    theirs = git('diff', '--name-only', 'HEAD...origin/main').split()
    if app and any(f.split('/')[0] in SYNCED for f in theirs):
        stop('GitHub got app or model changes in the meantime. Your commits are safe in this clone: run "git pull --rebase", check, and "git push"')
    git('rebase', '-q', 'origin/main')
    git('push', '-q', 'origin', 'main')


# ---- 3D files: docs/3d-files.md. A clone has only small pointers to them. Downloads from the release are free, those from Git LFS count against 10 GB a month

def pointer(p):
    """(sha256, size) if the file is only a pointer."""
    return None if os.path.getsize(p) > 400 else read_pointer(open(p, 'rb').read())


def read_pointer(text):
    m = re.match(rb'version https://git-lfs[^\n]*\noid sha256:(\w+)\nsize (\d+)', text)
    return m and (m[1].decode(), int(m[2]))


def sha(p):
    with open(p, 'rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def stored(oid):
    return f'{ROOT}/.git/lfs/objects/{oid[:2]}/{oid[2:4]}/{oid}'


def keep(oid, get):
    """Stores what get(path) writes, if it is the right file."""
    os.makedirs(os.path.dirname(stored(oid)), exist_ok=True)
    part = stored(oid) + '.part'
    if get(part) and os.path.exists(part) and sha(part) == oid:
        os.replace(part, stored(oid))
    elif os.path.exists(part):
        os.remove(part)


def fetch(need, commit):
    """Gets {file: (sha256, size)} into this clone: from the shared folder, from the release, and only then from Git LFS."""
    missing = lambda: {f: q for f, q in need.items() if not os.path.exists(stored(q[0]))}
    for f, (oid, size) in missing().items():
        s = f'{SHARED}/{f}'
        if os.path.isfile(s) and os.path.getsize(s) == size:
            keep(oid, lambda part: shutil.copyfile(s, part))
    if far := missing():
        print(f'downloading {len(far)} 3D files from GitHub, {sum(size for _, size in far.values()) / MB:.0f} MB', flush=True)
        curl = lambda oid: keep(oid, lambda part: run('curl', '-fsSL', '--retry', '3', '--connect-timeout', '30', '-o', part, FILES + oid, ok=True).returncode == 0)
        with cf.ThreadPoolExecutor(4) as ex:
            list(ex.map(curl, {oid for oid, _ in far.values()}))
    if new := missing():                                         # not merged yet, or merged a minute ago
        print(f'{len(new)} of them are not in the release yet: getting them from Git LFS', flush=True)
        for f, (oid, _) in new.items():
            r = git('lfs', 'fetch', 'origin', commit, '-I', f, '-X', '', ok=True)
            if not os.path.exists(stored(oid)):
                stop(f'could not get {f}: {r.stdout[-300:]}')


def fill(top, files):
    """Puts the real files in place of the pointers."""
    need = {f: q for f in files if (q := pointer(f'{top}/{f}'))}
    if not need:
        return
    git('lfs', 'install', '--local', '--skip-smudge')            # without it git would take the real files for changes
    fetch(need, FILL_FROM[0])
    for f, (oid, _) in need.items():
        shutil.copyfile(stored(oid), f'{top}/{f}')
    if top == ROOT:
        git('add', '--', *need)                                  # the same content for git; this only refreshes its index


FILL_FROM = ['HEAD']


def models(paths):
    fill(ROOT, [f for f in git('ls-files', '-z', '--', *paths).split('\0') if f.endswith(LFS) and os.path.exists(f'{ROOT}/{f}')])


def release():
    """Adds each 3D file that was ever on main to the release. Runs in .github/workflows/3d-files.yml."""
    want = {}
    commit = None
    for l in git('log', '--first-parent', '-m', '--no-renames', '--raw', '--no-abbrev', '--format=%H', '--', *(f'*{x}' for x in LFS)).split('\n'):
        if not l.startswith(':'):
            commit = l or commit
        elif (blob := l.split()[3]).strip('0') and (q := read_pointer(subprocess.run(['git', 'cat-file', 'blob', blob], cwd=ROOT, stdout=subprocess.PIPE, check=True).stdout[:400])):
            want[q[0]] = (l.split('\t')[1], commit, q[1])
    if run('gh', 'release', 'view', RELEASE, '--repo', REPO, ok=True).returncode:
        run('gh', 'release', 'create', RELEASE, '--repo', REPO, '--latest=false', '--title', '3D files',
            '--notes', f'Every version of the 3D files, named by checksum. `./update.py models` downloads the ones you need: https://github.com/{REPO}/blob/main/docs/3d-files.md')
    there = released()
    new = {oid: x for oid, x in want.items() if there.get(oid) != f'sha256:{oid}'}
    if len(there) + len(new) > 1000:
        stop('a release takes 1,000 files. Start a second one')
    for oid, (f, at, size) in new.items():
        fetch({f: (oid, size)}, at)
        run('gh', 'release', 'upload', RELEASE, stored(oid), '--repo', REPO, '--clobber')      # replaces only what arrived damaged
    there = released()
    if wrong := [x[0] for oid, x in want.items() if there.get(oid) != f'sha256:{oid}']:
        stop(f'not in the release, or damaged there: {", ".join(wrong)}')
    print(f'{len(new)} new 3D files in the release, {len(want)} in all')


def notes():
    """Tags the version on the app page and writes its GitHub release. Runs in .github/workflows/release-notes.yml."""
    v = live()
    at = versions()[v]
    what, *news = re.search(rf'^\| {v} \| [^|]* \| (.*) \|$', open(f'{ROOT}/VERSIONS.md').read(), re.M)[1].split('<br>')
    text = '\n'.join(f'- {n}' for n in news or [what]) + f'\n\nOpen the app: {LINK}'
    if not git('ls-remote', 'origin', f'refs/tags/{v}').strip():                      # a tag can't be moved or deleted here
        git('push', '-q', 'origin', f'{at}:refs/tags/{v}')
    there = not run('gh', 'release', 'view', v, '--repo', REPO, ok=True).returncode
    run('gh', 'release', 'edit' if there else 'create', v, '--repo', REPO, '--verify-tag', '--latest', '--title', v, '--notes', text)
    print(f'{v} is tagged at {at[:7]} and has its release')


def released():
    """{name: checksum} of the files in the release."""
    number, out, page = github(f'releases/tags/{RELEASE}')['id'], {}, 1
    while more := github(f'releases/{number}/assets?per_page=100&page={page}'):
        out |= {a['name']: a['digest'] for a in more if a['state'] == 'uploaded'}
        page += 1
    return out


def busy():
    git('fetch', '-q', '--prune', 'origin')
    for b in git('for-each-ref', '--format=%(refname:short)', 'refs/remotes/origin/job').split():
        names = [f for f in git('diff', '--name-only', '--no-renames', f'origin/main...{b}').split('\n') if f.endswith(LFS)]
        print(f"{b[7:]}: {', '.join(names) or 'no model files'}")


# ---- build

def model_changed():
    git('add', '-A')
    return bool(git('diff', '--cached', '--name-only', last(), '--', SOURCES, ':!*.md').strip())


def build(model):
    if FIRST not in cars_to_check() and not model:
        return tools()                                       # only cars in cars/ have changed: nothing here is about them
    models([f'{CAR}/model'])
    for d in (SOURCES, 'scripts'):
        if not os.path.isdir(f'{ROOT}/{d}/node_modules'):
            run(NPM, 'install', '--no-audit', '--no-fund', '--no-package-lock', cwd=f'{ROOT}/{d}')
    ms = f'{ROOT}/{SOURCES}'
    os.makedirs(f'{ms}/work', exist_ok=True)
    os.makedirs(f'{ms}/out', exist_ok=True)
    result = None
    if model or model_changed():
        models([SOURCES])
        print('building the model sources and checking them, about 3 minutes', flush=True)
        result = run('./check_all.sh', ok=True, cwd=ms, env={**os.environ, 'APP': f'{ROOT}/{CAR}'}).stdout
        if 'BUILD FAILED' in result:
            stop(result[-1500:])
    if model:
        print('exporting the engine bay for the app', flush=True)
        run('./b.sh', 'model/export.py', '--', '16', cwd=ms)
        run('./pack.sh', '0.6', cwd=ms, env={**os.environ, 'PY': sys.executable})
        with open(f'{ms}/out/bay.glb', 'rb') as f, open(f'{ROOT}/{CAR}/model/bay.glb.txt', 'wb') as o:
            o.write(base64.b64encode(f.read()))
        shutil.copyfile(f'{ms}/out/paths.json', f'{ROOT}/{CAR}/model/paths.json')
    joins(ROOT)
    return result


def joins(top):
    """The first car's data/joins.js comes from the joints and the parts. Never edited or merged by hand."""
    os.makedirs(f'{top}/{SOURCES}/work', exist_ok=True)
    src = f'{top}/{SOURCES}'                                                         # as model/regen_joins.sh, but without a shell, for Windows
    run('node', 'model/dump.mjs', f'../../../{CAR}', 'work/app.json', cwd=src)       # from dump.mjs's own folder: Windows can't import a path with a drive
    run(sys.executable, '-X', 'utf8', 'model/joins_app.py', 'work/app.json', f'{top}/{CAR}/data', cwd=src)


# ---- checks: errors always stop, anything else is compared with checks/known.json

HOME = re.compile(rb'(?:/Users/|[A-Z]:[\\/]Users[\\/])(?!me\b|garage-owner\b)[A-Za-z][\w.-]+[\\/]')       # the folder of a Mac or Windows user


def names_someone(p):
    """Blender writes the full path of each texture and library into a .blend, and with it the name of whoever saved it."""
    d = open(p, 'rb').read()
    if d[:4] == b'\x28\xb5\x2f\xfd':
        try:
            import zstandard
        except ImportError:
            stop('a .blend file has changed. To look into it: pip install zstandard')
        d = zstandard.ZstdDecompressor().stream_reader(d, read_across_frames=True).read()
    return HOME.search(d)


def check_files():
    """What must not get into the repo."""
    base = last()
    blobs = lambda text: {l.split('\t')[1]: re.search(r'\b[0-9a-f]{40}\b', l)[0] for l in text.split('\0') if l}
    old, here = blobs(git('ls-tree', '-r', '-z', base)), blobs(git('ls-files', '-s', '-z'))
    had, have = set(old.values()), set(here.values())
    new = [f for f in git('diff', '--cached', base, '--name-only', '--no-renames', '--diff-filter=AM', '-z').split('\0') if f and here[f] not in had]   # not what only moved
    bad, ask = [], []
    for f in new:
        p = f'{ROOT}/{f}'
        if re.fullmatch(r'cars/[^/]+/model/\w+\.glb\.txt', f) and not f.startswith(f'{CAR}/'):                      # ordinary files, see .gitattributes. Their sizes: check_cars
            continue
        if f.endswith('.blend') and f.startswith('car-src/') and not f.startswith(f'{SOURCES}/'):
            ask.append(f'{f}: Blender files of a car stay out, GitHub takes none from forks. Commit the scripts that build the parts')
        if f.endswith(LFS):
            if not git('show', f':{f}', ok=True).stdout.startswith('version https://git-lfs') if os.path.getsize(p) > 400 else False:
                bad.append(f'{f}: not stored with Git LFS. Run "git lfs install --local" and add it again')
        elif os.path.getsize(p) > 5 * MB:
            bad.append(f'{f}: over 5 MB. 3D files belong in Git LFS (.gitattributes)')
        if re.search(r'\.(png|webp|gif|tiff?|glb|obj|ply|usdz|zip|tgz)$', f, re.I) and f not in old:
            ask.append(f'{f}: new picture, scan or archive. No photos, scans or manual pages in this repo')
        if (f.endswith('.blend') or not f.endswith(LFS) and os.path.getsize(p) < 2 * MB and f != 'update.py') and names_someone(p):
            bad.append(f'{f}: holds a folder path with the name of a computer user. In Blender: File > External Data > Make Paths Relative, then save')
        if os.path.getsize(p) < 2 * MB and not f.endswith(LFS) and f != 'update.py':
            t = open(p, errors='ignore').read()
            if re.search(r'ghp_\w{20}|github_pat_\w{20}|sk-ant-\w{8}|AKIA[0-9A-Z]{16}|BEGIN [A-Z ]*PRIVATE KEY|\bJM1[A-HJ-NPR-Z0-9]{14}\b', t):
                bad.append(f'{f}: a key or the VIN')
    for f in new:
        m = re.fullmatch(SOURCES + r'/(?:parts/\w+|jobs/[^/]+/x_(\w+))\.blend', f)
        app = m and f"{CAR}/model/{m[1] or 'bay'}.glb.txt"
        if app and app in old and app not in new:
            ask.append(f'{f} has changed, but {app} has not: export it too, or the app keeps showing the old shape')
    gone = [f for f in git('diff', '--cached', base, '--name-only', '--no-renames', '--diff-filter=D', '-z', '--', *APP).split('\0') if f and old[f] not in have]
    if len(gone) > 15:
        ask.append(f'{len(gone)} app files are gone, for example {gone[0]}')
    return bad, ask


def tools():
    if not os.path.isdir(f'{ROOT}/scripts/node_modules/eslint'):              # clones from before it was there get it too
        run(NPM, 'install', '--no-audit', '--no-fund', '--no-package-lock', cwd=f'{ROOT}/scripts')


def page_parts():
    return max(1, min(3, (os.cpu_count() or 2) // 2))         # each browser draws the car on the processor and needs about 2 cores. With 3 on GitHub's 4 cores the car didn't load in time


def ci():
    """On GitHub, for every push: files, and data and every page of the cars it can affect. The 3D sources are checked by "save" and "check", which have the .blend files."""
    bad, notes = check_files()
    joins(ROOT)
    b, s = check_app()
    bad += b
    notes += s
    known = read_known()
    for s in dict.fromkeys(notes):
        if s not in known:
            print(f'::warning::new: {s}')
    for b in bad:
        print(f'::error::{b}')
    if bad:
        stop(f'{len(bad)} errors')
    print('all right')


def read_known():
    """The known notes, one a line. Two branches may have added to them, so a missing comma doesn't matter."""
    return [json.loads(l.strip().rstrip(',')) for l in open(KNOWN) if l.strip().startswith('"')]


# ---- cars


def cars():
    """The keys of the cars in cars/, as cars/index.js lists them."""
    r = run('node', '--input-type=module', '-e', "import c from './cars/index.js'; console.log(JSON.stringify(c))", ok=True)
    if r.returncode:
        stop('cars/index.js cannot be read: ' + r.stdout[-300:])
    return json.loads(r.stdout)


NO_PAGE = re.compile(r'.*\.md$|(docs|checks|\.github/ISSUE_TEMPLATE)/|LICENSE|cars/cover\.png$|scripts/(?!every-page|in-page|serve|check-data|moves|joins|shapes|package)')      # no page of the app can look different after a change to these
FOR_SEARCH = re.compile(r'<title>[^<]*</title>|<meta name="(?:description|claude:search)" content="[^"]*">')


def borrowed(car):
    """The files of other cars that this one imports, and what those import."""
    todo = [f'{d}/{f}' for d, _, fs in os.walk(f'{ROOT}/cars/{car}/data') for f in fs if f.endswith('.js')]
    seen = set(todo)
    for p in todo:
        if os.path.exists(p):
            new = {os.path.normpath(f'{os.path.dirname(p)}/{m}') for m in re.findall(r"""(?:from|import)\s*\(?\s*['"](\.[^'"]+)['"]""", open(p).read())} - seen
            seen |= new
            todo += new
    return {f for p in seen if not (f := os.path.relpath(p, ROOT).replace(os.sep, '/')).startswith(f'cars/{car}/')}


def last_checked(start):
    """The newest commit on main, from `start` back, that GitHub's check has passed, itself or as the pull request it brought in."""
    for l in git('log', '--first-parent', '-20', '--format=%H %P', start).strip().split('\n'):
        sha, *parents = l.split()
        if checked(sha) == 'success' or any(content(p) == content(sha) and checked(p) == 'success' for p in parents[1:]):
            return sha


def only_adds(old, new):
    """The list of cars got new lines at its end, and is otherwise the same."""
    end = old.rindex('];')
    return new.startswith(old[:end]) and new.endswith(old[end:]) and len(new) >= len(old)


def cars_to_check():
    """The cars whose pages can look different after what has changed: often one, or none for a text. All of them for a change to the app itself, or if nothing has changed."""
    everyone, on_github = [c['id'] for c in cars()], 'GITHUB_ACTIONS' in os.environ
    fork = git('merge-base', 'origin/main', 'HEAD', ok=True)
    base = fork.returncode == 0 and fork.stdout.strip()
    if base and on_github:                                   # its result counts as proof for everything, so it covers all that hasn't passed yet, also what main got from others
        base = last_checked(base)
    if not base:
        return everyone
    git('add', '-A')
    changed = [f for f in git('diff', '--cached', '--name-only', '--no-renames', '-z', base).split('\0') if f]
    if not changed and not on_github:
        return everyone
    which, uses = set(), {k: borrowed(k) for k in everyone}
    for f in changed:
        if f == JOINS or NO_PAGE.match(f):                   # the joins follow from other files, which count themselves
            continue
        if f == 'index.html' and os.path.exists(f'{ROOT}/{f}') and FOR_SEARCH.sub('', git('show', f'{base}:{f}')) == FOR_SEARCH.sub('', open(f'{ROOT}/{f}').read()):
            continue
        own = re.match(r'(?:cars|car-src)/([^/]+)/', f)
        if own:
            which |= {own[1]} | {k for k in everyone if f in uses[k]}
        elif f != 'cars/index.js' or not only_adds(git('show', f'{base}:{f}'), open(f'{ROOT}/{f}').read()):
            return everyone
    return [k for k in everyone if k in which]


def check_cars():
    """The list of cars, and the size of their 3D files."""
    bad = []
    for c in cars():
        k, top = c['id'], f"{ROOT}/cars/{c['id']}"
        if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', k) or c['at'] != f'cars/{k}/' or not c.get('name'):
            bad.append(f"cars/index.js: {k} needs a key of small letters, digits and hyphens, a name, and at: 'cars/{k}/'")
        if not all(re.fullmatch(r'[A-Za-z0-9-]{1,39}', b) for b in c.get('by', [])):
            bad.append(f'cars/index.js: `by` of {k} takes GitHub names only, without the @')
        if not os.path.isdir(top):
            bad.append(f'cars/index.js names {k}, but there is no cars/{k}')
            continue
        if k == FIRST:                                       # in Git LFS, so its size doesn't matter
            continue
        size = {f: os.path.getsize(f'{top}/model/{f}') / MB for f in os.listdir(f'{top}/model')}
        bad += [f'cars/{k}/model/{f}: {s:.0f} MB, {CAR_FILE} is the most for one file' for f, s in size.items() if s > CAR_FILE]
        if sum(size.values()) > CAR_ALL:
            bad.append(f'cars/{k}/model: {sum(size.values()):.0f} MB, {CAR_ALL} is the most for one car')
    keys = [c['id'] for c in cars()]
    bad += [f'cars/index.js: {k} is there twice' for k in {k for k in keys if keys.count(k) > 1}]
    bad += [f'cars/{d} is not in cars/index.js' for d in os.listdir(f'{ROOT}/cars') if os.path.isdir(f'{ROOT}/cars/{d}') and d not in (*keys, 'shared')]
    return bad, []


def check_tidy():
    """Every file in its place, and no faults in the code. A few seconds."""
    bad = []
    for cmd in (['node', 'scripts/check-layout.mjs'], ['node', 'scripts/node_modules/eslint/bin/eslint.js', '-c', 'scripts/eslint.config.mjs', 'js', 'cars', 'scripts']):
        r = run(*cmd, ok=True)
        if r.returncode:
            wrong = [l for l in r.stdout.split('\n') if l.startswith('WRONG')]
            bad += wrong or [r.stdout.strip()[-1500:]]
    return bad


def check_app():
    """Tidiness, and the data and every page of the cars that need it. -> (errors, notes)"""
    tools()
    bad, notes = check_cars()
    bad += check_tidy() or check_pack()
    if bad:
        return bad, notes
    n, which = page_parts(), cars_to_check()
    print('cars checked:', ', '.join(which) or 'none, no page can look different', flush=True)
    with cf.ThreadPoolExecutor(n + 1) as ex:
        for j in [ex.submit(f, c) for c in which for f in (check_data, check_moves, check_joins)] + [ex.submit(check_pages, k, n, FIRST) for k in range(n) if FIRST in which] + [ex.submit(check_pages, 0, 1, c) for c in which if c != FIRST]:
            b, s = j.result()
            bad += b
            notes += s
    return bad, notes


def check_pack():
    """Each car's data fits into the one file that goes on the page, and the page can hold all files."""
    with tempfile.TemporaryDirectory() as top:
        for f in git('ls-files', '-co', '--exclude-standard', '-z', '--', *APP).split('\0'):
            if f and os.path.exists(f'{ROOT}/{f}'):
                os.makedirs(os.path.dirname(f'{top}/{f}'), exist_ok=True)
                if f.endswith(LFS):
                    open(f'{top}/{f}', 'w').close()          # only counted
                else:
                    shutil.copyfile(f'{ROOT}/{f}', f'{top}/{f}')
        r = run('node', 'scripts/pack.mjs', top, ok=True)
    return ['pack.mjs: ' + r.stdout.strip()[-400:].replace(top, '')] if r.returncode else []


def check_data(car):
    r = run('node', 'scripts/check-data.mjs', f'{ROOT}/cars/{car}', ok=True)
    wrong = [l + f' (cars/{car})' for l in r.stdout.split('\n') if l.startswith('WRONG')]
    return wrong or ([] if r.returncode == 0 else [f'check-data {car}: ' + r.stdout[-300:]]), []


def check_moves(car):
    """Parts that run into others as they come off their mount."""
    r = run('node', 'scripts/moves.mjs', f'cars/{car}', ok=True)
    found = [l.split(' | ') for l in r.stdout.split('\n') if l.startswith('MOVES INTO | ')]
    return [f'moves {car} did not finish: ' + r.stdout[-300:]] if r.returncode else [], [f"move: {car}: {step} into {', '.join(sorted(x.split()[0] for x in into.split(', ')))}" for _, step, into, _ in found]


def check_joins(car):
    """Parts that hang on nothing, or don't meet what they hang on. The first car has joints of its own, checked with its sources."""
    if car == FIRST:
        return [], []
    r = run('node', 'scripts/joins.mjs', f'cars/{car}', ok=True)
    found = [l.split(' | ') for l in r.stdout.split('\n') if re.match(r'(NO JOIN|APART|FLOATS) \| ', l)]
    return [f'joins {car} did not finish: ' + r.stdout[-300:]] if r.returncode else [], [f'join: {car}: {kind} {what}' for kind, what, *_ in found]


def check_pages(k, of, car):
    r = run('node', 'every-page.mjs', str(k), str(of), ok=True, cwd=f'{ROOT}/scripts', env={**os.environ, 'APP': ROOT, 'CAR': '' if car == FIRST else car})        # the first one as a visitor gets it, without a choice
    lines = r.stdout.strip().split('\n')
    n = next((i for i, l in enumerate(lines) if re.fullmatch(r'\d+ of \d+', l)), None)
    if r.returncode or n is None:
        why = next((l for l in lines if 'Error' in l), r.stdout[-300:])
        return [f'every-page {car} part {k + 1} did not finish: {why}'], []
    rest = lines[:n] + lines[n + 1:]
    bad = [l for l in rest if ': ERROR ' in l or l.startswith('ERR')]
    return bad, ['page: ' + (f'{car}: ' if car != FIRST else '') + re.sub(r'\s-?[\d.,-]+$', '', l) for l in rest if l not in bad]


def read_model(out):
    dead = [l for l in out.split('\n') if 'DID NOT FINISH' in l]
    return dead, ['model: ' + m[1] for m in re.finditer(r'^NEW .*\[(.+)\]$', out, re.M)]


def state():
    """Fingerprint of everything the checks look at."""
    return hashlib.sha256(git('ls-files', '-s', '--', *SYNCED, NOT_JOINS).encode()).hexdigest()


def earlier():
    """What the checks found, if nothing has changed since they last ran."""
    p = f'{ROOT}/.git/update-checked'
    r = json.load(open(p)) if os.path.exists(p) else {}
    return r if r.get('state') == state() else None


def check(accept, model, before):
    t = time.time()
    bad, found = check_files()
    ask = list(found)
    if before:
        print('nothing has changed since the last check, using its result')
        errors, seen, model = before['errors'], before['seen'], before['model'] or None
    else:
        errors, seen = check_app()
        if model is not None:
            b, s = read_model(model)
            errors += b
            seen += s
        json.dump({'state': state(), 'errors': errors, 'seen': seen, 'model': model is not None}, open(f'{ROOT}/.git/update-checked', 'w'))
    bad += errors
    known, which = read_known(), cars_to_check()
    keys = [c['id'] for c in cars()]
    def ran(note):                                           # whether this run would have found the note again
        if note.startswith('page: '):
            return next((k for k in keys if note.startswith(f'page: {k}: ')), FIRST) in which
        if note.startswith(('move: ', 'join: ')):
            return note.split(': ')[1] in which
        return model is not None and note.startswith('model: ')
    ask += [s for s in dict.fromkeys(seen) if s not in known]
    fixed = [k for k in known if ran(k) and k not in seen]
    print(f"checked in {time.time() - t:.0f} s: data, every page{'' if model is None else ', model'}. {len(seen)} known or new notes, {len(fixed)} fixed")
    if model is None:
        print(f'model checks skipped: {SOURCES} has not changed')
    if bad:
        stop(f'{len(bad)} errors\n' + '\n'.join(bad[:30]))
    if ask and not accept:
        stop(f'{len(ask)} new since the last version. Fix them, or add --accept\n' + '\n'.join(ask[:30]))
    json.dump(sorted({k for k in known if not ran(k)} | set(seen)), open(KNOWN, 'w'), indent=1)


# ---- pull requests: approving one merges it, once GitHub has checked it. All threads share one GitHub account, which can't approve on GitHub itself

NOT_JOINS = f':!{JOINS}'


def content(commit):
    """What GitHub's check depends on. The same content doesn't have to be checked twice."""
    lines = git('ls-tree', '-r', '--full-tree', commit).split('\n')
    return hashlib.sha256('\n'.join(l for l in lines if l and l.split('\t')[1] != JOINS and not l.endswith('.md')).encode()).hexdigest()


def proof(commit):
    """The line that "check" prints for the text of the pull request."""
    return f'Models checked: {content(commit)[:12]}'


def github(path):
    r = run('gh', 'api', f'repos/iprotsiuk/garage/{path}', ok=True)
    if r.returncode:
        stop(f'GitHub did not answer: {r.stdout[-300:]}')
    return json.loads(r.stdout)


def checked(sha, name='app'):
    """GitHub's check of a commit: 'success', 'failure', ..., 'running', or None if there was none."""
    runs = [c for c in github(f'commits/{sha}/check-runs')['check_runs'] if c['name'] == name]
    return runs and (max(runs, key=lambda c: c['id'])['conclusion'] or 'running') or None


def owner_approved(number, head):
    """The owner's last verdict on GitHub is an approval of exactly this commit."""
    own, page = [], 1
    while more := github(f'pulls/{number}/reviews?per_page=100&page={page}'):
        own += [r for r in more if (r['user'] or {}).get('login') == OWNER and r['state'] in ('APPROVED', 'CHANGES_REQUESTED', 'DISMISSED')]
        page += 1
    return bool(own) and own[-1]['state'] == 'APPROVED' and own[-1]['commit_id'] == head


def approve(number, read, reader):
    """Merges what was read, and nothing newer. Waits while GitHub is still checking."""
    end = time.time() + 540
    while True:
        pr = github(f'pulls/{number}')
        head, source = pr['head']['sha'], (pr['head']['repo'] or {}).get('full_name')
        if pr['state'] != 'open':
            stop(f'pull request {number} is not open')
        if not head.startswith(read):
            stop(f'the branch is at {head[:7]} now, you read {read[:7]}. Read what is new: git diff {read[:7]} {head[:7]}')
        outside = source != REPO or pr['user']['login'] == 'dependabot[bot]'
        if outside and not owner_approved(number, head):              # merging runs scripts of the branch, so this comes before all of that
            stop(f'pull request {number} comes from outside or from Dependabot. {OWNER} has to approve {head[:7]} on GitHub first')
        c, tidy = checked(head), checked(head, 'layout')             # `layout` runs for texts too
        if 'running' not in (c, tidy):
            break
        if time.time() > end:
            stop('GitHub is still checking. Run it again in a few minutes')
        print("waiting for GitHub's check", flush=True)
        time.sleep(20)
    if tidy != 'success':
        stop(f"GitHub's layout check of {head[:7]}: {tidy or 'there is none yet'}. It has to pass first")
    top = f'{ROOT}/.git/merging'
    for _ in range(3):
        git('fetch', '-q', 'origin', 'main', f'refs/pull/{number}/head')
        base = git('merge-base', 'origin/main', head).strip()
        changed = lambda to: set(git('diff', '--name-only', '--no-renames', base, to).split('\n')) - {''}
        ours, theirs = changed(head), changed('origin/main')
        if any(not f.endswith('.md') for f in ours) and c != 'success':
            stop(f"GitHub's check of {head[:7]}: {c or 'there is none yet'}. It has to pass first")
        if any(f.startswith(f'{SOURCES}/') and not f.endswith('.md') for f in ours) and proof(head) not in (pr['body'] or ''):
            stop(f'GitHub cannot check {SOURCES}/. Run "./update.py check" on {head[:7]} and put the line it prints into the text of the pull request')
        if all(any(f.startswith(f'{SOURCES}/') and not f.endswith('.md') for f in x) for x in (ours, theirs)):
            stop(f'main got other changes in {SOURCES}/ since. GitHub cannot check those: "git merge origin/main", "./update.py check", push, and try again')
        git('worktree', 'remove', '--force', top, ok=True)
        git('worktree', 'prune')
        git('worktree', 'add', '-q', '--detach', top, 'origin/main', env={**os.environ, 'GIT_LFS_SKIP_SMUDGE': '1'})
        here = lambda *a, **kw: git(*a, cwd=top, **{'env': {**os.environ, 'GIT_LFS_SKIP_SMUDGE': '1'}, **kw})
        try:
            here('merge', '--no-ff', '--no-commit', head, ok=True)
            clash = [f for f in here('diff', '--name-only', '--diff-filter=U').split('\n') if f and f != JOINS]
            if clash:
                stop(f'conflicts with main in {", ".join(clash)}. "git merge origin/main" in your branch, solve them, push, and try again')
            here('checkout', 'origin/main', '--', JOINS, ok=True)
            joins(top)
            here('add', '-A')
            same = content(here('write-tree').strip()) == content(head)
            lines = [f"Merge pull request #{number}: {pr['title']}", '', f'Read by: {reader}'] + (['', 'Already checked in the pull request. [skip ci]'] if same else [])
            here('commit', '-q', '--allow-empty', '-F', '-', input='\n'.join(lines + [''] * bool(TRAILERS) + TRAILERS))
            if here('push', '-q', 'origin', 'HEAD:main', ok=True).returncode == 0:
                return print(f'pull request {number} is in main' + ('' if same else '. If it touches the app, GitHub now checks it together with what else is new'))
        finally:
            git('worktree', 'remove', '--force', top, ok=True)
        print('someone else was faster, trying again')
    stop('main keeps changing. Try again in a minute')


def publish(what, page):
    """Makes main the next version. A check that GitHub has already passed on the same content counts."""
    up_to_date(pull=True)
    noted = page_id()
    if not page or noted and noted != page:
        stop(f'--page has to be the version id that the app page has now. VERSIONS.md says {noted} for {live()}. If they differ, someone published without noting it')
    if not git('diff', '--name-only', last(), 'HEAD', '--', *APP).strip():
        return print('nothing has changed in the app since the last version')
    now, passed = content('HEAD'), None
    for l in git('log', '--first-parent', '--format=%H %P', f'{last()}..HEAD').strip().split('\n'):
        for sha in [l.split()[0], *l.split()[2:]]:              # the commit on main, and the pull request it brought in
            if not passed and content(sha) == now:
                c = checked(sha)
                if c == 'failure':
                    stop(f"GitHub's check of {sha[:7]} failed. Fix main, or revert the merge that broke it")
                passed = c == 'success' and sha
    if passed:
        print(f'GitHub has checked this content ({passed[:7]})')
    else:
        print('GitHub has no finished check of this content, checking it here, about a minute', flush=True)
        models([f'{CAR}/model'])
        bad = check_files()[0] + check_app()[0]
        if bad:
            stop(f'{len(bad)} errors\n' + '\n'.join(bad[:30]))
    v = version(what)
    if git('push', '-q', 'origin', 'main', ok=True).returncode:
        git('reset', '-q', '--hard', 'HEAD~1')                 # only the line in VERSIONS.md
        stop('someone merged in the meantime. Run it again')
    print(f'saved as {v} on GitHub')
    publish_list(v)


def version(what):
    v = f'v{int(list(versions())[-1][1:]) + 1}'
    day = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M')
    edit_versions(lambda t: t.rstrip('\n') + f"\n| {v} | {day} | {what.replace('|', '/')} |\n")
    git('add', '-A')
    commit(f'{v}: {what}')
    return v


# ---- the app page: only Claude's artifact tools can do it, so print exactly what to send

def page_files(at, out):
    """Puts the app of a commit into a folder as the page gets it, 3D files as pointers, and gives {file: checksum}."""
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out)
    with tempfile.TemporaryFile() as tar:
        subprocess.run(['git', 'archive', at, *(p for p in APP + BEFORE if git('ls-tree', at, '--', p).strip())], cwd=ROOT, stdout=tar, check=True)
        tar.seek(0)
        subprocess.run(['tar', '-xf', '-', '-C', out], stdin=tar, check=True)
    if os.path.exists(f'{out}/js/data.js'):                  # up to v48 each data file went on the page by itself
        tools()
        if subprocess.run(['node', f'{ROOT}/scripts/pack.mjs', out]).returncode:
            stop('the data could not be packed for the page')
    names = [os.path.relpath(f'{d}/{x}', out).replace(os.sep, '/') for d, _, names in os.walk(out) for x in names]
    return {f: q[0] if (q := pointer(f'{out}/{f}')) else sha(f'{out}/{f}') for f in names}


def publish_list(v):
    all_ = versions()
    now, at = live(), all_[v]
    out = f'{ROOT}/dist/{v}'
    there, here = page_files(all_[now], f'{ROOT}/dist/live'), page_files(at, out)
    shutil.rmtree(f'{ROOT}/dist/live')
    FILL_FROM[0] = at
    fill(out, [f for f in here if f.endswith(LFS)])
    send = [f for f in here if here[f] != there.get(f)]
    gone = sorted(set(there) - set(here))
    if not send and not gone:
        return print(f'{v} is the same app as {now}, which is live. Nothing to publish')
    calls, size = [[]], 0
    for f in sorted(send, key=lambda f: (f == 'index.html', not f.endswith(LFS), f)):      # 3D files first, so that no list names one that is not there yet, and index.html last
        n = os.path.getsize(f'{out}/{f}')
        if calls[-1] and (size + n > 60 * MB or len(calls[-1]) == 250):
            calls.append([])
            size = 0
        calls[-1].append(f)
        size += n
    calls = [(c, []) for c in calls]
    while gone:                                                       # with the last files, and publish_files counts them too
        if len(calls[-1][0]) + len(calls[-1][1]) >= 250:
            calls.append(([], []))
        calls[-1][1].append(gone.pop(0))
    print(f'\nTO PUBLISH {v} (live now: {now}). ' + ('' if page_id() else 'Get base_version from list_files. ') + 'Call publish_files' + (f' {len(calls)} times, in this order' if len(calls) > 1 else '') + ':')
    for i, (c, less) in enumerate(calls):
        print(json.dumps({**PAGE, **({'base_version': page_id()} if page_id() and not i else {}), 'label': v, 'files': [{'as': f, 'path': f'{out}/{f}'} for f in c], **({'remove': less} if less else {})}))
    print(f'Then compare with list_files: {len(here)} files. Then: ./update.py live {v} --page NEW_VERSION_ID')


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('do', choices=['check', 'approve', 'publish', 'save', 'models', 'release', 'notes', 'busy', 'back', 'live', 'list', 'ci'])
    a.add_argument('what', nargs='*')
    a.add_argument('--read-by', dest='reader', default='')
    a.add_argument('--page', default='')
    a.add_argument('--news', action='append', default=[])
    a.add_argument('--commit', action='append', default=[])
    a.add_argument('--model', action='store_true')
    a.add_argument('--accept', action='store_true')
    a = a.parse_args()
    if a.do == 'models':
        return models(a.what or [f'{CAR}/model'])
    if a.do == 'release':
        return release()
    if a.do == 'notes':
        return notes()
    if a.do == 'busy':
        return busy()
    if a.do == 'ci':
        return ci()
    a.what = ' '.join(a.what)
    if a.do == 'approve':
        m = re.fullmatch(r'(\d+) ([0-9a-f]{7,40})', a.what)
        if not m or not a.reader:
            stop('approve needs the number, the commit you read, and who read it: ./update.py approve 7 1a2b3c4 --read-by "Thread title"')
        git('lfs', 'install', '--local', '--skip-smudge')
        return approve(int(m[1]), m[2], a.reader)
    if a.do == 'publish':
        if not a.what:
            stop('say what changed: ./update.py publish "What changed" --page ID')
        git('lfs', 'install', '--local', '--skip-smudge')
        return publish(a.what, a.page)
    if a.do == 'list':
        return print(open(f'{ROOT}/VERSIONS.md').read())
    parts = []
    for c in a.commit:
        message, _, paths = c.rpartition(': ')
        if not message or not paths.split():
            stop(f'write --commit "What changed: path path", not "{c}"')
        parts.append((message, paths.split()))
    if a.do in ('back', 'live') and a.what not in versions():
        stop(f'no version {a.what}. There are: ' + ', '.join(versions()))
    if a.do == 'back':
        return publish_list(a.what)
    if a.do == 'save' and not a.what:
        stop('say what changed: ./update.py save "What changed"')
    git('lfs', 'install', '--local')
    if a.do != 'check':
        up_to_date(pull=a.do == 'live')
    for message, paths in parts:
        for p in paths:
            if not os.path.exists(f'{ROOT}/{p}') and not git('ls-tree', 'HEAD', '--', p).strip():      # a deleted file is still in HEAD
                stop(f'--commit "{message}": there is no {p}')
    if a.do == 'live':
        edit_versions(lambda t: re.sub(r'^Live: .*', f'Live: {a.what}' + f', page {a.page}' * bool(a.page), t, flags=re.M))
        if a.news:
            news = ''.join('<br>' + n.replace('|', '/') for n in a.news)
            edit_versions(lambda t: re.sub(rf'^(\| {a.what} \| [^|]* \| )(.*?)(<br>.*)? \|$', lambda m: m[1] + m[2] + news + ' |', t, flags=re.M))
        if git('status', '--porcelain').strip():
            git('add', 'VERSIONS.md')
            commit(f'{a.what} is live')
            push(app=False)
        return print(f'{a.what} is noted as live')
    git('add', '-A')
    early = check_files()[0] + check_cars()[0]               # the quick ones first, before minutes of building
    if not early:
        which = cars_to_check()
        if FIRST in which:
            models([f'{CAR}/model'])
        early = [b for c in which for b in check_data(c)[0]]
    if early:
        stop(f'{len(early)} errors\n' + '\n'.join(early[:30]))
    before = None if a.model else earlier()
    model = None if before else build(a.model)
    git('add', '-A')
    if not git('diff', '--cached', '--name-only', last(), '--', '.', ':!VERSIONS.md').strip():
        return print('nothing has changed since the last version')
    check(a.accept, model, before)
    if a.do == 'check':
        tree = git('write-tree').strip()
        if git('branch', '--show-current').strip() != 'main':
            git('checkout', git('merge-base', 'HEAD', 'origin/main').strip(), '--', JOINS, ok=True)      # "approve" rebuilds it
        print('all right. Nothing was saved; the changes are in this clone')
        if model is not None or before and before['model']:
            print('For the text of the pull request: ' + proof(tree))
        return
    git('reset', '-q')
    for message, paths in parts:
        git('add', '-A', '--', *paths)
        commit(message)
    v = version(a.what)
    push()
    print(f'saved as {v} on GitHub')
    publish_list(v)


if __name__ == "__main__":
    main()
