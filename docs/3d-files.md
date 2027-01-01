# Where the 3D files are

How to get them, use them and send in a new or changed one. The other guides link here.

| 3D files | Where they are |
|---|---|
| The first car: `cars/mx5-mazdaspeed-2005/model/*.glb.txt` (what the app loads), `.blend` and `.xz` in `car-src/mx5-mazdaspeed-2005/` (their sources) | In the release [3d-files](https://github.com/iprotsiuk/garage/releases/tag/3d-files), one download per version of a file, named by its SHA-256 checksum |
| Every other car: `cars/KEY/model/` | In the repo itself, as ordinary files. A clone already has them |

At the place of a file from the release, a clone holds a pointer: a small text with the checksum. `./update.py models` reads the pointers, downloads the right versions and compares their checksums.

## Get and use them

You need Python 3.11 or newer, curl, and git with Git LFS, which keeps git from taking the real files for changes.

    ./update.py models                                            # what the app loads, about 90 MB
    ./update.py models car-src/mx5-mazdaspeed-2005/jobs/pedals    # the sources of one job
    ./update.py models car-src/mx5-mazdaspeed-2005                # all sources, about 280 MB

- Downloads from the release are free and have no monthly limit. Files you already have aren't downloaded again.
- After you switch branches or merge, changed files are pointers again. Run the command once more.
- The app shows no car, or a page check times out? Usually its files are still pointers.
- `.glb.txt` is a GLB file as base64 text: `base64 -d < cars/mx5-mazdaspeed-2005/model/door.glb.txt > /tmp/door.glb` (on a Mac `base64 -D`) opens in Blender.
- Don't use `git lfs pull`. It takes the files from Git LFS, where everyone together has 10 GB a month, and we need that to add new ones.

## Send in a new or changed one

**For your own car**, commit it like any other file: `car-src/README.md`. Nothing here applies to it.

**For the first car, without write access.** GitHub is reported to refuse Git LFS files from forks (not tested here), so the 3D file goes beside the pull request, not into it:

1. Open the pull request with everything else: the scripts that build the part, the data, the steps. Leave the 3D files out, and say which ones belong to it and that the checks fail without them, if they do.
2. Zip the `.glb` with only your parts, and the `.blend` if there is one, and drop the zip into a comment on the pull request. GitHub takes up to 25 MB. In Blender first choose File > External Data > Make Paths Relative, so that your computer's user name isn't in it. No scans.
3. Someone with write access looks at the file, adds it and checks the result.

**For the first car, with write access:**

1. Commit the file on your branch as usual. `.gitattributes` sends it to Git LFS, which is only the way in.
2. Bring the source and the exported file together, and check: `MAINTAINING.md`, parts 2 and 5.
3. After the merge, `.github/workflows/3d-files.yml` copies it to the release within a few minutes. Until then `./update.py models` takes that one file from Git LFS by itself.

Adding a file that someone sent in: open their `.blend` with scripts off (`blender --disable-autoexec`), and check it for names and paths. `./update.py check` does that too.

## What the closed car hides

`cars/KEY/model/inside.json` says for each mesh from which directions it can be seen while the car is whole, once closed and once with its body hidden, so that the app draws only those. A part that comes off uncovers what lies behind it. After you change a 3D file of a car that has one, run `APP=$PWD node scripts/inside.mjs cars/KEY` (about 8 minutes) and commit the file; the check says so if you forget. `scripts/test-inside.mjs` compares pictures with and without it. A car without the file draws everything, which is slower but never wrong. `states` in the file can hold more records, such as one with its hood off: a mesh stays out of the picture if any of them hides it.

## Rules for the release

- Never delete or replace a file in it, and leave "immutable releases" off in the repo's settings: older versions of the app need the old files, and new ones have to be added.
- Is a file missing? The workflow "3D files" also runs once a week, and by hand on GitHub. It adds what isn't there and compares all checksums.
- A release takes 1,000 files. `./update.py release` stops before that.
