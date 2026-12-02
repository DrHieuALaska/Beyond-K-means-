# First milestone results

The four configs produced **5,816 fits**. Every fit has a row in the corresponding `runs.csv`. The saved configs, dataset hashes, and source hashes allow the fits to be replayed.

| Experiment | Fits | Raw runs | Comparison |
| --- | ---: | --- | --- |
| Cloud | 120 | [runs.csv](cloud/runs.csv) | [Paper comparison](cloud/paper_comparison.csv) |
| Norm25 | 120 | [runs.csv](norm25/runs.csv) | [Paper comparison](norm25/paper_comparison.csv) |
| Remote outliers | 3,608 | [runs.csv](remote_outliers/runs.csv) | [Paired results](remote_outliers/paired_deltas.csv) |
| Rare clusters | 1,968 | [runs.csv](rare_clusters/runs.csv) | [Paired results](rare_clusters/paired_deltas.csv) |

## Paper reproduction

The percent reduction is computed from the mean final SSE per point over 20 trials for each method. Positive values favor original k-means++ over uniform seeding.

| Dataset | `k` | Uniform SSE / point | k-means++ SSE / point | Observed reduction | Paper reduction |
| --- | ---: | ---: | ---: | ---: | ---: |
| Cloud | 10 | 7,351.95 | 6,065.44 | 17.50% | 22.33% |
| Cloud | 25 | 3,647.78 | 2,083.66 | 42.88% | 42.76% |
| Cloud | 50 | 2,028.94 | 1,151.55 | 43.24% | 39.01% |
| Norm25 | 10 | 136,423.93 | 124,261.49 | 8.92% | 8.47% |
| Norm25 | 25 | 45,525.86 | 293.78 | 99.35% | 99.96% |
| Norm25 | 50 | 4,604.63 | 14.74 | 99.68% | 99.81% |

At `k = 25` on Norm25, k-means++ recovered the generating partition in **19 of 20** runs. The remaining run ended at an SSE per point of **5,580.60**, which drove the mean above the archived value of 15.525. Two Norm25 fits converged with fewer occupied clusters than requested. The modern run uses paired NumPy starts and retains empty centers in its Lloyd routine. Historical timing values are included as context for the paper comparison. [Paper, Tables 1–2](https://theory.stanford.edu/~sergei/papers/kMeansPP-soda.pdf) · [Archived trial logs](https://web.archive.org/web/20120403105204id_/http://www.stanford.edu/~darthur/kMeansppTest.zip)

## Remote outliers

With **5% diffuse contamination at 10 RMS radii in 2D**, capping reduced the share of selected seeds that were outliers from **32.50% to 11.75%**. Inlier ARI rose from **0.6245 to 0.8132**, a paired difference of **+0.1887** with a 95% dataset-bootstrap interval of **[+0.1622, +0.2181]**. At the same contamination fraction and a distance of 3 RMS radii, the ARI difference was **−0.0163 [−0.0323, +0.0069]**. The largest gain occurred with distant contamination in this grid.

In the 15D compact-contamination case at 1% and 10 RMS radii, capping reduced outlier seeds from **7.25% to 2.50%** and reduced inlier SSE per point from **26.78 to 24.36**. Full-data SSE per point increased from **33.85 to 35.29**, illustrating how the two objectives can favor different fits. The outlier seed rate was zero for both vanilla and capped k-means++ in the tested single-outlier cases. [Scenario summaries](remote_outliers/summary.csv)

## Genuine rare clusters

In the matched **0.5%** case, capped seeding reduced rare-cluster F1 from **0.0398 to 0.0321**. Both methods had inlier ARI near **0.897**, so the aggregate score obscured the failure to recover the rare group. Starting Lloyd at the true means yielded rare-cluster F1 of **0.0995** even in the clean 0.5% case, showing that the Lloyd updates contributed to the loss. In the matched **5%** case, base and capped k-means++ had F1 of **0.5815** and **0.5697**, while starting Lloyd at the true means reached **0.9709**. At that size, good initialization can make a substantial difference. [Scenario summaries](rare_clusters/summary.csv)

These results use one fixed cap and eight generated datasets per scenario. The paired intervals describe variation across those dataset seeds.
