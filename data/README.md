# Truck warning deadlines | Data dictionary

## Sample and units

The three UTF-8 CSV files contain comma-separated aggregate measurements.
The first row names the fields. A scenario name identifies each row in
`scenarios.csv`. Use the pair of setting and lead for `warnings.csv` and the
numeric budget for `gaps.csv`. Counts are integers. Rates use percent and
changes marked pp use percentage points. Times are anonymized study steps.

We selected 1,134 whole histories with recorded component repairs from the
assessment region of the source training data. Five counters had to be
finite at each retained reading before masking. A late target is at most
50 steps before repair. All other pre-repair targets are early. Each truck
has at least five retained readings in each class. There are 50,716 readings.

Each of 60 ridge classifiers trained with four pairs of suppressed counters
forming a path through the five channels. Each classifier saw six other
pairs at evaluation, with both channels suppressed for a whole history.
A cell combines a truck, a training path, and an evaluation pair. The same
readings enter 360 cells per truck, giving 408,240 cells and 18,257,760
scheduled decisions per setting. These observations overlap.

## Reading a comparison

Start with `hold4_6` versus `base`. A prediction earns a hit if it matches the
original target and arrives before repair. A release exactly at repair loses
credit. Balanced recall averages the fractions of early and late targets
with hits. Reported mean recall weights each cell equally within a truck,
then weights trucks equally. A zero-hit cell has no correct timely decision.
An affected truck has at least one such cell. A warning requires a positive
on a late target by the specified lead. An early hit alone can clear a
zero-hit cell without creating a warning.

For a depth of one or four, the oldest target receives the smallest pending
bit when the depth limit or timer is reached. A pending one may wait through
several releases. Timers run after the final reading. The adjacent rule
instead releases an unpaired zero immediately and holds a one for at most
one future reading or its expiry. An incoming zero can swap with that one.

## Files

- `scenarios.csv` has 51 rows. These include 21 strict and 21 reversible settings, three expiry-first checks, two input-delay checks, the immediate baseline at three access delays and a diagnostic that ignores repair expiry.
- `gaps.csv` counts vehicles where the gap between the last early target and first late target exceeds the budget. The forced columns restrict to failing baseline cells, counting the corresponding vehicles once. Each forced cell persists under all three strict rules at that budget.
- `warnings.csv` contains two lead requirements for each of the 21 strict, arrival-first settings. All times are anonymized steps. Each cell needs a late target at least the required lead before repair to be eligible. Base and timely count eligible cells with at least one positive released in time, before and after reordering. Gained and lost count the two directions separately. The percentage divides the timely count by eligible cells.

## Settings

`hold4` and `hold1` use four or one future reading as the depth cap. `paired` exchanges eligible adjacent one-zero inversions. A numeric suffix gives the budget. The default latency is zero and an arrival wins a tie with expiry. The `_expiry` and `_lag` settings keep the six-step budget and change event order or input lag. Compare a delayed policy to the corresponding `base_lag` row. All other references use `base`. In `_revision`, an immediate prediction stands when the revised bit would arrive too late. In `ignore_repair`, the primary buffer's actual assignments receive credit even if released at or after repair. In both of those scoring conventions the recorded overdue count for the scored decision is zero. Use the matching strict row for physical release accounting within the simulation.

## Scenario columns

| Fields | Meaning |
|---|---|
| mean, worst, below10 | Equal-vehicle and equal-cell mean balanced recall in percent, global minimum in percent and number of cells strictly below 10% including zeros. |
| zeros, new_zero, resolved_zero, retained_zero, neither_zero | Current zero-hit cells and the four paired transitions relative to that setting's immediate reference. |
| affected, rescued, new, retained, neither | Affected vehicles and the paired transitions. A retained vehicle can have a different failing cell. |
| worse, better, tied | Cell recall changes, compared before rounding. |
| mean_loss, worst_loss, worst_gain, worst_tie | Vehicles whose mean fell and counts by change in the vehicle minimum. |
| any_loss, loss_despite_gain | Vehicles with any cell decline, and the subset whose mean rose despite a decline. |
| veto, intact_losses | Union of affected vehicles and those losing mean, minimum or intact recall. The intact stream is shared and verified unchanged. |
| mean_change_pp, mean_sign, prevalence_change_pp, minimum_change_pp | Change in mean recall, its exact sign, change in affected prevalence and mean change in vehicle minimum. Changes are candidate minus immediate in percentage points. |
| material_up, material_down | Counts of vehicle minimum changes strictly above +2 points or below −2 points. The band is a study convention. |
| missed_early, missed_late | Wrong or overdue targets per class, summed across all cells. |
| overdue_early, overdue_late, overdue, overdue_pct | Outputs at or after repair by target class, their sum and percentage of all scheduled decisions. |
| timely_false_positive, timely_false_negative | Wrong predictions released in time, by early and late target respectively. |

## Source and transformations

Tony Lindgren, Olof Steinert, Oskar Andersson Reyna, Zahra Kharazian and Sindri Magnússon (2025). [SCANIA Component X Dataset](https://researchdata.se/en/catalogue/dataset/2024-34/3), version 3, Scania CV AB, DOI 10.5878/bnh5-ka77, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The study selected repaired histories, defined time-based labels, suppressed counters, fitted classifiers, replayed release rules and aggregated their scores. These files contain derived summaries only. Source providers have not endorsed the analysis.
