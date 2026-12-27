# Garage: 3D car repair guides, starting with the Mazdaspeed Miata

A free, interactive 3D repair guide for the 2005 Mazdaspeed MX-5 Miata (NB). Pick a job, and it walks you through every step on a 3D model of the car: which bolt, which tool, how tight.

**[Open the app](https://claude.ai/artifact/7RxhpNPdJeXdHXUJUYG62h)**. Use a computer, it isn't made for phones.

![The car with its hood open in the app](docs/images/hood-open.webp)

It started with a used Miata that needed work and an owner who didn't know how to do it. The first car is that one, a 2005 Mazdaspeed MX-5. If you have a 2004 Mazdaspeed or another NB Miata (1999 to 2005), some of it will look familiar, but parts and torque specs can differ. The plan is a garage full of cars, each built by someone who owns one. [Yours could be next.](#add-your-car)

## What it does

**Walks you through a job.** 24 so far, from an oil change to a timing belt. The part you work on lights up, and parts leave the 3D view as you take them off the car. Steps name the tools, and the torque when something gets tightened.

![A step of the timing belt job, with tools, torque and the order of the bolts](docs/images/step.webp)

**Finds the cause first.** Slow window, dead central locking, jerky mirror: answer a few questions, do a few checks, and it takes you to the repair that fits.

![First check for a slow power window, with three answers to choose from](docs/images/check.webp)

**Shows what everything is.** Hide the body and click any of about 1,200 parts to see its name, what it does and what it connects to. Many also have specs or a part number.

| Without the body | A part up close |
|---|---|
| ![The car without its body panels](docs/images/body-hidden.webp) | ![The turbocharger with its part number and connected parts](docs/images/part.webp) |

**Shows the wiring.** 29 circuits, drawn where they run in the car.

![The wiring in color inside a see-through car](docs/images/wiring.webp)

### Jobs so far

| Where | Jobs |
|---|---|
| Belts and cooling | Timing belt, water pump, alternator belt, power steering belt, coolant bypass hose |
| Fluids | Engine oil and filter, transmission fluid, brake fluid |
| Doors and mirrors | Slow or jerky power window, central locking that doesn't lock or unlock, jerky power mirror |
| Interior | Sagging air vent, console lid that doesn't lock, silent Bose windbreaker speakers, clutch pedal adjustment, gauge cluster swap, center panel and airbag switch |
| Soft top | Latch caps, latch adjustment |
| Wheels, electrical, underside | Flat tire, battery replacement, jack points and stands, undertray |
| Mods | Roll bar |

You can also try on a few parts, such as a roll bar or a different gauge cluster. The jobs change to match.

## Before you trust it with your car

The model was built with AI (Claude, and Codex for the engine and gearbox) from the service manual and photos, then corrected with LiDAR scans of the real car. Some shapes and positions are still estimates, and the jobs haven't been tried on a real car with this guide yet. Anything we know is unconfirmed says "Check on car".

Compare torques and safety steps with the service manual for your car. If you find a mistake, [open an issue](https://github.com/iprotsiuk/garage/issues/new/choose). That alone is a real help.

## Run it yourself

You need git with Git LFS, Python 3.11 or newer, curl and a browser.

    git clone --filter=blob:none https://github.com/iprotsiuk/garage && cd garage
    ./update.py models
    python3 -m http.server 8000

Then open http://localhost:8000. There is nothing to build.

The second command downloads about 90 MB of 3D files from this repo's [release](https://github.com/iprotsiuk/garage/releases/tag/3d-files). How they are stored, and how to send in a new or changed one: [docs/3d-files.md](docs/3d-files.md).

## Help out

You don't have to be a programmer or a mechanic. Useful things to send:

- A wrong value or a confusing step
- Something you checked on a real car that the app marks "Check on car"
- A job that's missing
- An idea for the app

How it goes:

1. [Open an issue](https://github.com/iprotsiuk/garage/issues/new/choose). For a new job, feature, 3D model or car, wait until it is labeled `accepted` before you build. Small fixes can skip this step.
2. Fork the repo and make one change.
3. Run `./update.py check` until it says `all right`.
4. Open a pull request.

Coding agents are welcome, and most of this was written by them. Point yours at [AGENTS.md](AGENTS.md). The full rules are in [CONTRIBUTING.md](CONTRIBUTING.md).

## Add your car

The garage has room for many cars, each with its own parts, torque specs and jobs. So far only the Miata is in it.

1. Open an issue with the ["Add a car" form](https://github.com/iprotsiuk/garage/issues/new/choose) and wait for the `accepted` label, so that two people don't build the same car.
2. Scan your car with a phone. An iPhone or iPad with LiDAR and the Scaniverse app work well. The published sizes of your car set the scale.
3. Make a starting folder for your car. It already runs in the app, as a gray box in your car's size:

       node scripts/new-car.mjs honda-s2000-2006 "2006 Honda S2000" --length L --width W --height H --wheelbase B

4. Model the parts to the scan, and write the steps from the manual for your car, in your own words. The outer body, the wheels and one job are enough for a first version. You can look up many cars at [lemon-manuals.la](https://lemon-manuals.la/).

**Keep the scan and your photos on your computer.** They can show your plate, your street or the VIN. Only the model you build goes in.

The whole way from a scan to a finished car is in [car-src/README.md](car-src/README.md), written so that you can hand it to a coding agent. Right-hand-drive cars don't work yet.

## How it's made

Plain JavaScript and [three.js](https://threejs.org), with no framework. Jobs, parts and wiring are data files, so a new job is mostly text.

| Folder | What |
|---|---|
| `index.html`, `app.css`, `js/`, `lib/` | The app |
| `cars/` | The list of cars, and a folder for each added car with its jobs, parts and 3D files |
| `car-src/` | Guide and tools for adding a car, and the scripts that build each car's 3D files |
| `data/`, `model/`, `model-src/` | The same for the Miata, which was here first: jobs and parts, 3D files, Blender sources |
| `scripts/`, `update.py`, `checks/` | Tests and tools |
| `docs/` | Rules for jobs, checks and 3D parts |

What changed in each version: [VERSIONS.md](VERSIONS.md).

## License

[MIT](LICENSE). Libraries and fonts by others keep their own licenses, listed in [THIRD-PARTY.md](THIRD-PARTY.md). Not connected with Mazda.
