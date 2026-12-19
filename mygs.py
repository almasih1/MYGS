"""Standalone experimental DAG validation and bounded mock execution.

This is a minimal reference implementation, not the extracted MYBC runtime.
"""
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED

def execute(tasks, dependencies, workers=1):
    """Run callable tasks after successful prerequisites; propagate failures."""
    if type(workers) is not int or not 1 <= workers <= 5:
        raise ValueError("workers must be between 1 and 5")
    deps = {k: set(dependencies.get(k, ())) for k in tasks}
    if set(dependencies) - set(tasks) or any(v - set(tasks) for v in deps.values()):
        raise ValueError("unknown task")
    remaining = set(tasks)
    ordered = set()
    while remaining:
        ready = {k for k in remaining if deps[k] <= ordered}
        if not ready:
            raise ValueError("dependency cycle")
        ordered.update(ready)
        remaining.difference_update(ready)
    pending = set(tasks)
    results, failed, blocked, running = {}, {}, set(), {}
    with ThreadPoolExecutor(max_workers=workers) as pool:
        while pending or running:
            for k in sorted(pending):
                if deps[k] & (set(failed) | blocked):
                    blocked.add(k)
                    pending.remove(k)
                elif deps[k] <= results.keys() and len(running) < workers:
                    running[pool.submit(tasks[k])] = k
                    pending.remove(k)
            if running:
                done, _ = wait(running, return_when=FIRST_COMPLETED)
                for f in done:
                    k = running.pop(f)
                    try:
                        results[k] = f.result()
                    except Exception as exc:
                        failed[k] = type(exc).__name__
    return {"results": results, "failed": failed, "blocked": sorted(blocked)}
