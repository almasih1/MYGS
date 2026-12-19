# MYGS — Multi-Agent Task Execution

A small Python reference implementation for dependency-aware task execution, bounded concurrency and failure propagation. Designed for developers building AI agent workflows, local automation and task graphs without introducing a heavy orchestration service.

## Quick start

Python 3.10+; the reference implementation uses only the standard library.

```bash
git clone https://github.com/almasih1/MYGS.git
cd MYGS
python -m unittest -v
python benchmark.py
```

## Example

```python
from mygs import execute

result = execute(
    tasks={
        "research": lambda: "source notes",
        "draft": lambda: "draft",
        "review": lambda: "review",
    },
    dependencies={"draft": ["research"], "review": ["draft"]},
    workers=3,
)
print(result)
```

Tasks are ordinary zero-argument Python callables. Dependencies control ordering, not automatic data passing. Independent tasks may run concurrently. Failed prerequisites block downstream tasks. Cycles and unknown dependencies are rejected before execution. Worker count is bounded to 1–5.

## Architecture

```text
Task graph -> validation -> bounded executor -> results
                                  |
                                  +-> failed / blocked tasks
```

## Benchmark

Run `python benchmark.py` to compare 1, 2, 3 and 5 workers on 20 synthetic I/O-wait tasks. This measures thread scheduling and simulated waiting, not LLM inference or production throughput. No measured results are claimed until reproduced.

## Roadmap

- Durable SQLite-backed scheduling and restart recovery.
- Provider-neutral execution adapters.
- Exact decimal cost reconciliation.
- Independent acceptance and patch integration.
- Scope isolation and auditable execution.
- Reproducible failure and concurrency benchmarks.

These are planned capabilities, not implemented features of the current public reference.

## Limitations and security

Experimental, in-process execution only. No persistent queue, process sandbox, timeouts, automatic retries, external AI calls or production guarantees. Run trusted callables only. Do not pass secrets or private data into public issues. The private application runtime is not included. Licensing review is pending; public visibility alone does not grant an open-source license.

See [CONTRIBUTING.md](CONTRIBUTING.md) for contribution guidance.
