# Where the BayesX files and solves should live

December 2026 · Planning estimates in US dollars

**For this semester I would keep code, small data tables and figures on the Mac, keep the working data in one private DigitalOcean Spaces bucket, and rent a Linux machine only for a named job.** A student doing small experiments can work offline with a labeled extract. Andrew can rerun the full calculation beside the data without transferring it home. Start renting compute when there is an input, a solver and a result to check.

## What fits

The Mac reported 14 GiB free when inspected. The October archive holds 20,944 files totaling 21.23 GB uncompressed. Its 31 compressed parts total 16.47 GB. Keeping both at once needs at least 37.7 GB before temporary files or solver output. Over 10 GB of the original tree is in just two Git packfiles. A selective checkout and a compact student download save substantial space. The local record says the October backup passed file and part checksum checks that month. Current authenticated access to its release still needs a restore test. Verification record (source held in the project owner’s local records) · File manifest (source held in the project owner’s local records) · Restore instructions (source held in the project owner’s local records)

## Cost and choice

| Option | Published price or worked example | When it fits |
|---|---|---|
| One provider for active data and compute | Spaces Standard is $5/month for up to 250 GiB and 1,024 GiB/month of outbound transfer. A bundled memory-optimized Linux machine with 8 vCPUs, 64 GiB RAM and 200 GiB local SSD is $0.50/hour. Four months of storage plus 40 total VM hours would be **$40** before taxes or overages. | Recommended for shared work, fresh NASA downloads and occasional eigensolves. Select a region offering both services, e.g. NYC3 if capacity is available. [Storage pricing](https://docs.digitalocean.com/products/spaces/details/pricing/) · [VM pricing](https://www.digitalocean.com/pricing/droplets) |
| Archive-only cloud | Backblaze B2 lists $6.95 per decimal TB per 30 days. At 50 GB, the gross storage charge is about $0.35 per 30 days before allowances. Egress up to 3× average monthly storage is free, then $0.01/GB. | Lowest ongoing bill for occasional retrieval. Repeated remote solves add another provider and data transfer. [B2 pricing](https://www.backblaze.com/cloud-storage/pricing) |
| External USB SSD | Samsung’s published direct price for a 1 TB T7 is $274.99. This is one price reference, not a shopping minimum. A spare school drive with at least 60 GB free can accommodate the historical restore with room to inspect it. | Choose a drive if offline work or frequent full-size local reads matter. It adds disk capacity while solve memory still comes from the host. Keep a second copy of uniquely collected data. [Samsung US](https://www.samsung.com/us/memory-storage/portable-ssd/where-to-buy/portable-ssd-t7-usb-3-2-1tb-gray-sku-mu-pc1t0t-am/mu-pc1t0t/am/) |

Runtime and memory demand for a full eigensolve are unmeasured on this VM. At the quoted rate, a continuously allocated bundled machine can cost $336/month. A powered-off machine still accrues charges. Upload and verify results, then destroy the disposable machine to end its billing. [DigitalOcean billing](https://docs.digitalocean.com/products/droplets/details/pricing/)

## First cloud session

1. Under Andrew’s account, pick one private bucket and a VM in the same region. Set a spend alert. Store public NASA downloads under `raw/nasa/`, small reusable arrays under `derived/`, and results under `runs/<run-id>/`. Put the original URLs, acquisition dates, units, channel maps and SHA-256 digests in a versioned manifest. Give the student a small downloadable training subset. Restrict the frozen validation files to the evaluator.
2. On the VM, test retrieval of one known public file from the actual NASA host and verify its expected format. Separately, use read-only release access to check one numbered backup part against the local checksum list. These tests settle NASA reachability and private archive access independently. Retain the October release as a recovery copy. If access works, a full archive restore goes to the VM disk or an external drive.
3. Check out the selected Git commit using a shallow, blob-filtered sparse checkout for its solver and scripts. Acquire only the inputs named by the first experiment. For full-scale work, verify the required solver is available on Linux and licensed for that environment. Compare a small reference solve with a saved result before increasing problem size.
4. Run one representative case and record solver version, flags, peak resident memory, wall time, temporary disk use and input/output hashes. Budget the remaining experiment from that measurement. The first two-hour trial costs about $1 for compute. Keep the reduced prediction, configuration, code revision and run log together so another person can reproduce one figure.
5. Download a small result from the bucket to a fresh directory and reproduce the figure. For unique student measurements, verify an independent copy before clearing scratch space. Verify the VM was destroyed in the provider dashboard. Leave just the working bucket between sessions.

The workflow and estimates are a proposal. Account access, regional capacity, solver performance and today's private-release restore have yet to be tested. No paid service was provisioned.
