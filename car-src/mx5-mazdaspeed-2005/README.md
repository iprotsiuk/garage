# 3D model of the garage app
One set of parts, one coordinate system (cm: x driver's side, y rearward, z up). Needs Blender's Python: `pip install bpy manifold3d scipy scikit-image pillow`, and `npm install` for packing.

| Where | What |
|---|---|
| `spec/anchors.json` | Every joint between two parts. The only place with their positions. Fields: `model/anchors.py` |
| `spec/lines.json` | Hoses, pipes, cables and wires: size, material and the way between their ends |
| `parts/*.blend` | Finished parts: engine block, head, belt drives (`engine_set`), timing drive, water pump, transmission, oil pan (`group5c` to `8c`). Loaded and fitted by `model/drive.py` |
| `model/solids.py` | Everything else that is not a line. Turbo side, exhaust and intake: `turbo_side.py`, `exhaust_side.py`, `intake_side.py` |
| `model/sys_*.py` | The lines, by system. Brief: `model/WORKER.md` |
| `jobs/<key>/` | One model file outside the engine bay: its script, its .blend and its own `anchors.json` |

- Build and check everything: `./check_all.sh`. Without the build (`--no-build`) 40 seconds, 25 when run again, because only changed parts are worked out. It must end without NEW lines. Known ones with the largest value allowed and the reason: `spec/known_failures.json`.
- A new job: `./check_all.sh --no-build --add FOLDER`. A remodeled part: `./check_all.sh --no-build --with FILE.blend` (10 seconds). Both check only what is new and what it touches.
- One part and all its joints: `python3 model/graph.py port PART`. What comes off with it: `python3 model/graph.py off PART`. Rules: `../../docs/joints.md`.
- After a change to a check: `python3 model/selftest.py` breaks good parts on purpose and must find each one.
- Model for the app: `./b.sh model/export.py -- 16`, then `PY=python3 ./pack.sh 0.6`, then `base64 -w0 out/bay.glb > CAR/model/bay.glb.txt`, with `CAR=../../cars/mx5-mazdaspeed-2005`.
- Model of one job: copy `jobs/<key>/x_<key>.blend` to `work/`, then `./b.sh model/export_area.py -- KEY`.
- Connected parts of the app: `sh model/regen_joins.sh ../../cars/mx5-mazdaspeed-2005`.
- Change a finished mesh: `model/part.py`.
- `built/` holds the result of the last build. Copy its files to `work/` and you can check or add parts without building first.
- Some older scripts in `body/` and `jobs/` read from `/mnt/project-files/`, a private folder. They show how a part was made but don't run for others. The finished `.blend` beside them is the source; don't copy this into new scripts.
- READMEs in `jobs/` were written when a part was built. Their merge steps are done, and folders they name, such as `incoming/` and `next-tools/`, are gone.
- Hidden sets in check.py need the app: run in this folder, or set `APP=` to the car's folder.
