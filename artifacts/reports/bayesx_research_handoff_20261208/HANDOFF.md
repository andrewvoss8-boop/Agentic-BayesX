# BayesX research handoff

**Research question.** Can Bayesian model updating improve prediction of a load at an interface after a sparse modal test and a configuration change, while producing a defensible risk estimate? The comparison must give the conventional analyst the same test data, CMS/FBS backbone, compute budget, and deadline.

## Current state

The work has made progress on finding failure mechanisms. It has not shown that Bayesian FEM updating reduces a vehicle load margin. The glider symmetric FEM predicts nearly zero vertical acceleration for a sideways centreline blow. The real aircraft responds. A five-degree sensor and hammer tilt envelope remains too small to explain the measured peak. Reweighting those three near-zero fitting observations improves other predictions but leaves all three held-out cross-axis responses far outside the upper interval. The structural, suspension, and measurement causes remain unresolved.

The ShockSat spatial study finds that sparse sensors estimate a broad response correction better than detailed spectral features. Orion rebuild results show that repeat measurements from one assembly do not capture all installation variation. The riveted-sheet forward comparison at three installation forces still awaits access to its 4.1 GB HDF5 arrays. The glider internal strain scale remains unsuitable for a physical load claim until its dynamic input and response units are reconciled.

## Read in this order

1. [December decision review](experiments/README.md) for results and interpretation.
2. [Evidence map](notes/evidence-map.md) for prior work, reviewed literature, executed studies, and open gates.
3. [Reproduction guide](notes/reproduction.md) for data locations, hashes, commands, and independent checks.
4. [Method lineage](experiments/method-lineage.md) for the distinction between Beck–Katafygiotis model updating and Girolami statFEM.
5. [Glider orientation result](experiments/glider-orientation/README.md) and its [frozen protocol](experiments/glider-orientation/protocol.md).
6. [Research briefing video](research-video/bayesx-research-briefing.mp4) with [captions](research-video/briefing.srt) and editable [script/build code](research-video/README.md).
7. [Next experiments and decisions](notes/todo.md).

The student project is a deliberately smaller experiment about where to put one extra measurement on a vibrating beam so it improves a prediction at a hidden point. See [student guide](student-project.md) and the original [beam video](student-video/where-would-you-put-the-sensor.mp4).

## The next engineering experiment

Use a removable joint and a direct, independently calibrated interface-force or reaction measurement. Survey accelerometer axes and hammer direction, measure repeated-hit noise, test one assembled configuration, then dismantle and reinstall. Freeze nominal FEM and analyst predictions before scoring the new installation. Give conventional and Bayesian workflows equal data, solver access, time, and target definition. Report the worst underprediction, upper-bound width, empirical coverage across independent builds, computational cost, and analyst hours. The 10 Hz glider clue makes a phase-consistent mode-shape check across centreline, wing, and tail sensors a useful inexpensive follow-up.

## Repository and publication status

The working research folder is not itself a Git checkout. It contains a portable Git patch and a SHA-256 manifest under `repository-handoff/`. The patch targets the confirmed upstream branch `claude/ecstatic-carson-c3e4f9` at base commit `3cf9db18b9abf7bdd2ba78095afb6585a84b7289`. The generated patch was cleanly applicable and independently checked before checkout. It must still be committed and pushed from a worktree based on that exact commit. Do not claim the handoff is on GitHub until the push and remote commit are verified.

Original research branch and papers are linked in the individual reports. Large raw NASA and glider sources live in temporary storage and must be re-fetched for full reruns. The HDF5 rivet measurements, Orion raw sweeps, and verified glider dynamic strain-force scale remain outstanding. No cloud bucket or VM has been provisioned.
