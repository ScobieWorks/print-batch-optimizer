# print-batch-optimizer

## Overview

`print-batch-optimizer` is a small command‑line tool that helps 3‑D‑printer owners decide which parts to print together in a single run.  Given a list of parts with their material volume (in cubic centimetres) and an estimated print time (in minutes), together with the printer’s cartridge capacity (in cubic centimetres) and a maximum run time per session (in minutes), the tool finds the largest subset of parts that can be printed together without exceeding either limit.  If several subsets achieve the same maximum number of parts, the tool chooses the one with the smallest total material usage.

The input is a CSV file with columns `part_id`, `name`, `volume_cm3`, `time_min` and a JSON file with the limits `max_material_cm3` and `max_time_min`.  The output is a table of the selected parts and a summary line.  Optionally a machine‑readable JSON report can be written.

The program is deterministic, bounded (up to 15 parts), and uses only the Python standard library.

## Usage

```bash
$ python -m print_batch_optimizer --parts parts.csv --limits limits.json
```

Example output:

```
part_id | name   | volume_cm3 | time_min
--------+--------+------------+----------
1       | PartA  | 10.0       | 30.0
3       | PartC  | 5.0        | 20.0

Total parts: 2, Total material: 15.0 cm3, Total time: 50.0 min
```

If no part fits the limits the program prints `Infeasible` and exits with status code 1.

Optional JSON report:

```bash
$ python -m print_batch_optimizer --parts parts.csv --limits limits.json --json-output report.json
```

The JSON file contains the selected parts and a summary:

```json
{
  "selected_parts": [
    {"part_id": "1", "name": "PartA", "volume_cm3": 10.0, "time_min": 30.0},
    {"part_id": "3", "name": "PartC", "volume_cm3": 5.0, "time_min": 20.0}
  ],
  "summary": {
    "total_parts": 2,
    "total_material_cm3": 15.0,
    "total_time_min": 50.0
  }
}
```

## Algorithm

The tool performs a depth‑first search over all subsets of the input parts (up to 2^15 ≈ 32 k subsets).  During the search it keeps track of the current cumulative volume and time.  If either cumulative value exceeds the corresponding limit, the branch is pruned.  The best subset is stored as a tuple `(size, -volume, subset)` so that the search naturally prefers larger subsets and, for equal sizes, smaller material usage.

Because the search space is bounded the algorithm runs in a fraction of a second for typical inputs.

## Input validation

* Rows with missing or non‑numeric `volume_cm3` or `time_min` are silently skipped.
* Parts with non‑positive volume or time are ignored.
* If no valid parts remain, the program reports `No valid parts found.` and exits with status 1.

## Exit codes

* `0` – successful selection and output.
* `1` – no feasible subset (or no valid parts).

## Dependencies

Only the Python standard library is required (Python 3.11+).

## Testing

The test suite uses `unittest` and temporary directories to create isolated input files.  It verifies:

* Correct selection of parts for a simple feasible case.
* Proper handling of infeasible inputs.
* Correct JSON report generation.

Run the tests with:

```bash
$ python -m unittest discover -s tests -v
```

## License

This project is released under the MIT License.


## Installation

```bash
pip install git+https://github.com/ScobieWorks/print-batch-optimizer.git
```


## Command-line usage

```bash
print-batch-optimizer --help
```

## Limitations
<!-- generated-limitations:84a42f8c893bca867273c9e3643f515ac0928dd941279485cca960a3cda807b6 -->
- The CLI parser in `print_batch_optimizer.py` requires an explicit `--parts` argument.
- The CLI parser in `print_batch_optimizer.py` requires an explicit `--limits` argument.
<!-- /generated-limitations -->
