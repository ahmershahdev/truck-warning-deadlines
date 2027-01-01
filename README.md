<p align="center">
  <img src="assets/mark.svg" width="112" height="112" alt="Truck warning deadlines">
</p>

<h1 align="center">Truck warning deadlines</h1>

<p align="center">How often does a better classification arrive too late to help?</p>

<p align="center">
  <a href="https://doi.org/10.5281/zenodo.25869933"><img alt="Dataset DOI" src="https://zenodo.org/badge/DOI/10.5281/zenodo.25869933.svg"></a>
  <a href="https://github.com/ahmershahdev/truck-warning-deadlines/actions/workflows/reproduce.yml"><img alt="Reproduce" src="https://github.com/ahmershahdev/truck-warning-deadlines/actions/workflows/reproduce.yml/badge.svg"></a>
</p>

<p align="center">
  <a href="data/README.md">Data dictionary</a> ·
  <a href="https://github.com/ahmershahdev/truck-warning-deadlines/wiki">Research wiki</a> ·
  <a href="https://github.com/ahmershahdev/truck-warning-deadlines/releases/tag/v1.0.0">Release</a> ·
  <a href="CITATION.cff">Cite</a>
</p>

This dataset follows **1,134 trucks with recorded repairs** through simulated
outages of two telemetry channels. Each truck contributes the same 360
combinations of training design and missing pair. The tables let you compare
immediate decisions with three rules for reassigning predictions under a
deadline.

## What changes when decisions wait?

The four-reading buffer waits for the fourth later reading or a six-step
timeout, whichever comes first. It assigns the smallest pending binary
prediction to the oldest target. A correct decision must arrive before repair
to earn credit. A missed deadline leaves the target in the denominator.

| Measure | Immediate | Four-reading buffer |
| --- | ---: | ---: |
| Trucks with at least one complete failure | 311 | 182 |
| Conditions with no timely correct label | 625 | 407 |
| Mean timely balanced recall | 65.78% | 61.76% |
| Conditions with a warning at least six steps ahead | 227,698 | 218,648 |

A single timely correct early classification can clear a zero-hit cell
without giving advance warning. At the six-step lead, 1,014 conditions gained a warning
and 10,064 lost one. The [paired warning counts](data/warnings.csv) preserve
both directions.

## Reproduce the comparisons

Use Python 3.10 or later. Run these commands from the extracted archive or
repository root. They use the standard library and need no network access.

```sh
python -B scripts/reproduce.py
python -B -m unittest discover -s tests -v
```

The [script](scripts/reproduce.py) checks the 100 aggregate rows and prints
Markdown tables. The [tests](tests/test_reproduce.py) check its behavior on
valid and altered inputs. See the [data dictionary](data/README.md) for the
eligibility rules, policy names, and denominators.

| File | Rows | What you can examine |
| --- | ---: | --- |
| [Scenarios](data/scenarios.csv) | 51 | Recall, failures, paired changes, and delays |
| [Warnings](data/warnings.csv) | 42 | Warning gains and losses at two lead times |
| [Gaps](data/gaps.csv) | 7 | Failures that the tested buffers cannot bridge |

## Scope and reuse

The [Scania Component X Dataset, version 3](https://doi.org/10.5878/bnh5-ka77)
provides the original readings and repair records. The tables here describe a
fixed set of eligible histories. The outages and waiting rules are simulated.
A step has no verified conversion to hours. Repeated conditions share the same
vehicle histories. These results cannot estimate a fleet failure rate.

The public checks start with the aggregate tables. They cannot refit models,
recover individual histories, or replay per-reading decisions.

Cite **Syed Ahmer Shah (2027). Truck warning deadlines under paired telemetry
outages (version 1.0.0). Zenodo.** [Dataset DOI](https://doi.org/10.5281/zenodo.25869933).
The [license](LICENSE.md) covers data and documentation under CC BY 4.0 and
code under MIT. See [contributing](CONTRIBUTING.md) and
[private reporting](SECURITY.md).

## Related research

- [PDF page labels and citation navigation](https://github.com/ahmershahdev/pdf-page-labels)
- [Holiday library audit](https://github.com/ahmershahdev/holiday-library-audit-pakistan)
