# Checks and tools

Run them from the top of the repo. `./update.py check` runs what has to pass, and installs what they need the first time (`npm install --prefix scripts` does it by hand). Those that open the app take `APP=$PWD` in front, and Chrome.

| Script | What it does |
|---|---|
| `check-data.mjs cars/KEY` | Finds wrong ids, tools, torque units, missing parts and dead ends in a car's data. In every check |
| `check-layout.mjs` | Everything in its place: folders, copies, imports, links in the guides. In every check |
| `eslint.config.mjs` | Finds unused and undefined names. In every check |
| `every-page.mjs` | Opens every page, check and step: errors, cut-off text, parts out of the picture or flying through the camera. In every check |
| `see.mjs --job JOB` | Lists steps whose part is hidden, too small or flies through the camera |
| `sheets.mjs FOLDER [JOB]` | Pictures of the steps that look different from main, or of every step of a job, 12 on a sheet. For the reviewer |
| `look.mjs FOLDER [KEY]` | A whole car from set angles, 12 pictures on a sheet, to compare with the real one: `docs/car-models.md` |
| `in-page.js` | What these do inside the page: the steps, what can be seen, what flies through the camera |
| `pic.mjs OUT.png 'code'` | A picture of the app after running some code in the page |
| `moves.mjs cars/KEY` | Finds parts that run into others as they come off their mount. In every check. `--test` tries the check itself |
| `joins.mjs cars/KEY` | Finds parts that hang on nothing or don't meet what they hang on, for every car but the first, which has `model/attach.py`. In every check. `--test` tries the check itself |
| `shapes.mjs` | Reads the shapes of a car's parts out of its 3D files, for these two |
| `follow.mjs cars/KEY` | Ties views and labels to their part, after adding or changing a step |
| `inside.mjs cars/KEY` | Finds what the car hides, closed and with its body hidden, so that the app draws less: `docs/3d-files.md`. `models-of.mjs` tells the check when it has to run again |
| `new-car.mjs`, `put-model.mjs` | Start a car and give it its 3D files, see `car-src/README.md` |
| `replace_in_blend.py` | Puts finished objects into a big `.blend` |
| `test-*.mjs FOLDER` | One part of the app each: several cars (also on GitHub), the car without what its body hides, what is on the car, saving, mouse and keys, a phone, the tool list. Pictures go to the folder |
| `pack.mjs FOLDER` | In the copy for the page, puts each car's data into one file, because a page holds at most 512 files. `./update.py publish` runs it, and every check tries it |
| `serve.mjs` | Opens the app in Chrome for the others |

Add one only if it will be used again, with a line here. Scripts for a single use stay on your computer.
