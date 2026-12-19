# Reproducible benchmarks

Run `python -m unittest -v` then `python benchmark.py` from a clean checkout. Record commit SHA, Python version, OS, CPU, worker count, elapsed time and tasks/s. Repeat at least three times. Report failures as well as successes. The benchmark simulates I/O waits, not AI inference. No verified measurements are published yet.

Future acceptance: dependency chains, independent tasks, cycle rejection, failed prerequisites, cancellation, restart, duplicate claims, scope conflicts and unknown costs. Distinguish mock results from real provider execution.
