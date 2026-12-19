"""Synthetic I/O-wait benchmark; not a live AI provider benchmark."""
import time
from mygs import execute

if __name__ == "__main__":
    for workers in (1, 2, 3, 5):
        start = time.perf_counter()
        result = execute({str(i): lambda: time.sleep(0.05) for i in range(20)}, {}, workers)
        elapsed = time.perf_counter() - start
        assert len(result["results"]) == 20
        print(f"workers={workers} elapsed={elapsed:.3f}s tasks/s={20/elapsed:.2f}")
