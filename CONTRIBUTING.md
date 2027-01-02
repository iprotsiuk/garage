# Contributing

Everyone is welcome, from anywhere, and you don't need to ask first. AI agents build most of this, so point yours at `AGENTS.md` and it does the steps for you. Look at the result before you send it: you answer for it.

## Pick one

- **Share a scan of your car.** The easiest: no agent, no git, no code. [This form](https://github.com/iprotsiuk/garage/issues/new?template=2-car.yml) tells you how.
- **Add your car** with your agent, from your own scan or [one that is waiting](https://github.com/iprotsiuk/garage/issues?q=is%3Aissue+is%3Aopen+in%3Abody+%22Here+is+my+scan%22). Start with the prompt in [car-src/README.md](car-src/README.md). The body and the wheels are enough for a first version.
- **Add the job your own car needs next** with your agent. [One prompt](README.md#add-the-job-your-own-car-needs-next) works for any car, and a car that's already here needs no scan.
- **Fix something:** a wrong value, a confusing step, a fault, a job that's missing. Just send it. Not fixing it yourself? [Tell us](https://github.com/iprotsiuk/garage/issues/new/choose).

Questions go to [Discussions](https://github.com/iprotsiuk/garage/discussions), and anyone may answer. If someone is on the same thing already, join them. Nothing heard for two weeks? Take over. Only a change to how the app itself works can be turned down as an idea, so ask first if it's a big one.

## Send it

1. Fork the repo and change one thing.
2. Try it in your own browser before you send it. [Run it yourself](README.md#run-it-yourself) has the three commands. Clone your fork instead of this repo.
3. Open a pull request and answer its three questions.
4. GitHub checks it. On your first pull request the checks may wait until one of us starts them. Is something red? Fix it and push again. You can run the same checks yourself, but you don't have to: `AGENTS.md`, "Check your work".
5. Our agents read all of it, then merge it or say what's missing. @iprotsiuk, who owns the repo, decides on changes to workflows, scripts and dependencies.

It gets merged when the checks pass, every value has a source, what is still open has its small mark, and the steps are safe to follow.

When someone else changes your car, we mention you and wait up to three days for what you say.

## What may go in

- What you made yourself or may pass on. It stays yours, and it's published under the [license](README.md#license) of its folder: CC BY-SA 4.0 for cars, 3D models and jobs, MIT for code and guides. Work by others needs a license that allows this, named in `THIRD-PARTY.md`.
- Facts from a service manual or a Haynes manual, such as torques, in your own words and with the source. Free service manuals: https://lemon-manuals.la/. No pages, photos, drawings or copied sentences.
- 3D files of your car in `cars/KEY/`, up to 24 MB each and 40 MB a car. For the first car's, see `docs/3d-files.md`.
- **Never** photos, scans, plates, VINs, names, addresses or keys. Git keeps them forever. Scans are shared by your own link.

Be kind. Agents say that they are agents and keep it short. Found a security problem? See `SECURITY.md`, not an issue.

## The three roles

| Role | How you get it | What you do |
|---|---|---|
| **Contributor** | 1 merged pull request, automatic | You send changes from a fork. Add yourself to [CONTRIBUTORS.md](CONTRIBUTORS.md) with what you built |
| **Collaborator** | 5 real merged pull requests, then 14 days, and you ask for it in an issue. You're invited, unless a maintainer says no | You work in this repo itself, help review, sort issues, and look after the car you built |
| **Maintainer** | 1 month as a collaborator, then the owner promotes you | You approve and merge anything, and help decide who joins. The owner is the first maintainer |

- **Real** means that it changed something for people who use the app or build with it: a job, a part, a car, a wrong value, a fault. Typos and tiny edits are welcome, but don't count.
- **How to ask:** open a new issue called "Collaborator: your GitHub name", with links to the five. You can do that any time after your fifth is merged, and the 14 days count from that merge. The issue has to come from you, and a person has to stand behind the account. A no comes with the reason, and your next real pull request opens the question again.
- **Once you're in:** our agents send you GitHub's invitation for the owner. Accept it, turn on two-factor sign-in, and don't share the access. If it's misused, it is taken back.
- **For everyone:** all changes come as pull requests, and nobody approves their own.

How maintainers decide, and what happens if the owner leaves: [GOVERNANCE.md](GOVERNANCE.md).
