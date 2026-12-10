# Next session

## In hand

- Pinned Relativity slides and summer/November project records reviewed. The field review compares the campaign with conventional ShockSat analysis, AIRMOD, the NASA uncertainty challenge, and current FEA agents.
- The November registered Tier 4 study ran. All 262 previously unseen transfer curves passed its quality screens. NASA FEM median magnitude error is 10.01 dB. Registered project-FEM score is unavailable.
- Development-site and two-driving-point transfer tests ran. Sources, scripts and scores are retained. The Test07 short cache misses the strike in NASA's hit 001 response plot; exclude it from physical inference.
- Student guide, first-meeting activity and costed storage/compute alternatives are ready.
- The [December experiments](../experiments/README.md) now include the ShockSat flange, Delft glider drive and response holdouts, Orion rebuild variation, and a published rivet configuration pair. Scores and limitations are linked in that review.

## Next work and its decision

1. Verify a Test03 force pulse against response onset in each original record. Check per-file sample spacing and signed orientation, then establish hit-to-hit repeatability. Rebuild one force-calibrated development case and compare its spatial baseline with the archived result.
2. Fit a measurement-only modal reference on development data. Mask reciprocal pairs together. Compare a missing drive–receiver pair, an entire site, and the far side of a joint on identical targets. Quantify what another sensor buys for the chosen load or response.
3. The retrospective NASA flange test is complete. Address the absolute-unit check prospectively on fresh data. The separate burst file decoder, block-mass model, coherence check and foundation gates F1–F5 remain open.
4. Meet the student with the hidden-dot activity. Ask what he would choose to build, measure or code and how much time he has each week. Confirm local fair deadlines and forms. His choices determine the final project.
5. Choose an available two-piece fixture and a load/response reference that can be independently calibrated. Record a conventional analyst's baseline, margin and labor budget before measuring a held-out reassembly. Use the same rig for an agent-diagnosis trial only after repeatability is known.
6. Provision a bucket and short-lived CPU VM only when Andrew picks a provider/budget and an experiment needs it. Verify private backup access and benchmark a representative solve before scheduling larger runs.

## Independent validation data

The glider inner-wing, mid-wing, calibrated elevator and aft-fuselage experiments have been scored. All three prespecified symmetry cases exceeded the predicted upper response at the fresh aft-fuselage target. Use repeat hits and independent checks of hammer and sensor axes to distinguish real structural coupling, installation effects and observation error. Establish the physical dynamic strain/force scale before the next absolute load test. On Orion, only the published paired retightening/rebuild condition could be used for the direct protocol comparison. On the rivet assembly, retrieve and checksum the original HDF5 arrays before running deterministic and Bayesian frequency-based substructuring at the three installation forces. [Experiment records](../experiments/README.md) · [Dataset provenance](../public-datasets.md)
