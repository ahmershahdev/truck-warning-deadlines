<p align="center">
  <img src="assets/mark.svg" width="112" height="112" alt="A truck with a telemetry trace and two missing channels">
</p>

<h1 align="center">Truck warning deadlines</h1>

<p align="center">
  Can a system fail completely on fewer trucks and still miss more warnings?
</p>

<p align="center">
  <a href="https://doi.org/10.5281/zenodo.25869933"><img alt="Zenodo dataset DOI 10.5281/zenodo.25869933" src="https://zenodo.org/badge/DOI/10.5281/zenodo.25869933.svg"></a>
  <a href="https://github.com/ahmershahdev/truck-warning-deadlines/actions/workflows/reproduce.yml"><img alt="Reproduction checks" src="https://github.com/ahmershahdev/truck-warning-deadlines/actions/workflows/reproduce.yml/badge.svg"></a>
  <a href="LICENSE.md"><img alt="Data and documentation under CC BY 4.0" src="https://img.shields.io/badge/data-CC%20BY%204.0-145d79"></a>
  <a href="LICENSE.md#code"><img alt="Code under MIT" src="https://img.shields.io/badge/code-MIT-284052"></a>
</p>

<p align="center">
  <a href="https://ahmershah.dev/researches/truck-warning-deadlines">Interactive study</a> ·
  <a href="https://github.com/ahmershahdev/truck-warning-deadlines/releases/tag/v1.0.0">Download v1.0.0</a> ·
  <a href="#reproduce-the-comparisons">Reproduce</a> ·
  <a href="data/README.md">Data dictionary</a> ·
  <a href="https://github.com/ahmershahdev/truck-warning-deadlines/wiki">Research wiki</a> ·
  <a href="#citation-and-reuse">Cite the dataset</a>
</p>

**Yes, in this benchmark.** Waiting for more telemetry reduced the number of
trucks with at least one complete classification failure from **311 to 182**.
Yet the same policy left **9,050 fewer test conditions** with a warning at
least six study steps before repair.

![With a six-step waiting budget, the buffer gained 1,014 warnings and lost 10,064 at six steps of lead. At twelve steps of lead it gained 927 and lost 10,256. Counts refer to test conditions.](assets/warning-changes.svg)

This repository contains the **aggregate data and verification scripts** for
*Truck warning deadlines under paired telemetry outages*. The study uses
recorded truck histories and simulates the loss of two telemetry channels at
a time. The comparisons hold model outputs fixed and change when and how a
system assigns those outputs to readings.

## What counts as a failure?

A **cell** is one truck under one fitted classifier and one pair of missing
channels. A complete failure means **none of the readings in that cell
receives a correct classification in time**. A truck counts as affected if
this happens in any of its 360 cells. The failures here are classification
errors or missed deadlines. They do not count mechanical breakdowns.

A single correct early classification can clear a complete failure. An
advance warning needs a positive prediction for a late reading, delivered
with enough time left before repair. One outcome can improve while the other
gets worse.

## The six-step comparison

Immediate classification issues each prediction as it arrives. The primary
buffer waits for the fourth later reading or a six-step timeout, whichever
comes first. It gives the smallest pending prediction to the oldest waiting
reading. A zero means early and a one means late.

| Outcome | Immediate | Buffer | Change |
| --- | ---: | ---: | ---: |
| Trucks with any complete failure | 311 | 182 | −129 |
| Cells with no timely correct classification | 625 | 407 | −218 |
| Mean timely balanced recall | 65.78% | 61.76% | −4.02 points |
| Decisions issued at or after repair | 0 | 700,200 | +700,200 |
| Cells with a warning at least 6 steps ahead | 227,698 | 218,648 | −9,050 |
| Cells with a warning at least 12 steps ahead | 217,630 | 208,301 | −9,329 |

Of the 311 affected trucks, **144 cleared every complete failure** and 167
remained affected. Another 15 trucks acquired a complete failure. The average
recall fell on 1,048 trucks. The buffer failed the study's requirement to
prevent complete failures without losing accuracy.

[Trace the paired counts](https://github.com/ahmershahdev/truck-warning-deadlines/wiki/Reading-the-results)
or [compare the three waiting rules](https://github.com/ahmershahdev/truck-warning-deadlines/wiki/Decision-rules).

## How the benchmark works

1. **Select histories.** The assessment covers 1,134 trucks with a recorded
   repair and at least five readings in each class. Of the 50,716 readings,
   those within 50 steps before repair count as late. Earlier ones count as
   early.
2. **Simulate outages.** The study trained 60 ridge classifiers, each with
   a different set of four missing pairs among five counters. Each classifier faces the
   six pairs it did not see in training. Two counters stay hidden throughout
   each test history.
3. **Score decisions.** A correct label must arrive within the waiting budget
   and strictly before repair. A late release stays in the denominator. Each
   cell gives equal weight to early and late recall. The study averages over
   cells within each truck, then over trucks.
4. **Check warning lead.** A separate test counts each eligible cell once if
   any qualifying warning arrives by the required lead time. The six-step
   and twelve-step counts overlap.

The resulting **408,240 cells** reuse the same 1,134 truck histories. The
18,257,760 scheduled decisions per setting are repeated measurements.
Study steps have no verified conversion to hours. These results cannot
estimate the frequency of outages in a fleet or the number of repairs a
warning would prevent.

## Reproduce the comparisons

Download [the v1.0.0 ZIP and its SHA-256 file](https://github.com/ahmershahdev/truck-warning-deadlines/releases/tag/v1.0.0).
[Verify the download](https://github.com/ahmershahdev/truck-warning-deadlines/wiki/Reproduction), extract it, and open the
folder containing `data.sha256`. Use Python 3.10 or later. Both commands
work offline with the standard library.

```sh
python -B scripts/reproduce.py
python -B -m unittest discover -s tests -v
```

The first command checks all 100 aggregate rows and prints three Markdown
tables. The second runs eight tests, including tests on deliberately altered
inputs. The [workflow](.github/workflows/reproduce.yml) also checks the CSV
digests and confirms that running the scripts leaves the data unchanged.

| File | Rows | Row key | What you can check |
| --- | ---: | --- | --- |
| [Scenarios](data/scenarios.csv) | 51 | `setting` | Recall, paired failures, and late decisions |
| [Warnings](data/warnings.csv) | 42 | `setting`, `lead` | Warning gains and losses at two lead times |
| [Gaps](data/gaps.csv) | 7 | `budget` | Baseline failures the tested rules cannot clear |

Try the [worked example](https://github.com/ahmershahdev/truck-warning-deadlines/wiki/Data-guide) to join all three tables.
These checks start at the aggregate rows. The release excludes individual
histories, fitted models, and event logs, so it cannot refit the classifiers
or reconstruct each decision.

## Citation and reuse

**Syed Ahmer Shah (2027).** *Truck warning deadlines under paired telemetry
outages* (Version 1.0.0) [Data set]. Zenodo.
[10.5281/zenodo.25869933](https://doi.org/10.5281/zenodo.25869933)

[Release](https://github.com/ahmershahdev/truck-warning-deadlines/releases/tag/v1.0.0) ·
[Tagged files](https://github.com/ahmershahdev/truck-warning-deadlines/tree/v1.0.0) ·
[Citation metadata](CITATION.cff)

The [Scania Component X Dataset, version 3](https://doi.org/10.5878/bnh5-ka77)
provides the underlying readings and repair records. See the
[source attribution](data/README.md#source-and-transformations) and
[citation guide](https://github.com/ahmershahdev/truck-warning-deadlines/wiki/Citation-and-reuse) for the distinction between
the source histories and the derived measurements.

The [license](LICENSE.md) covers data and documentation under CC BY 4.0 and
code under MIT. [Report a discrepancy](CONTRIBUTING.md) with the setting
and field name. Use [private reporting](SECURITY.md) for sensitive issues.

## Related research

- [PDF page labels and citation navigation](https://github.com/ahmershahdev/pdf-page-labels) measures how label preservation and navigation can disagree.
- [Holiday library audit](https://github.com/ahmershahdev/holiday-library-audit-pakistan) compares software outputs with official holiday notices.

[Syed Ahmer Shah](https://orcid.org/0009-0003-8008-8400) ·
[Research index](https://ahmershah.dev/researches)
