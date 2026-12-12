import time
import json
import threading
from collections import defaultdict


class Profiler:

    def __init__(self, enabled=True):
        self.enabled = enabled
        self.records = defaultdict(list)
        self.lock = threading.Lock()

    def start(self):
        if not self.enabled:
            return None
        return time.perf_counter()

    def stop(self, name, start):
        if not self.enabled or start is None:
            return 0.0

        elapsed = (time.perf_counter_ns() - start) / 1e6

        with self.lock:
            self.records[name].append(elapsed)

        return elapsed

    def add_record(self, name, value):
        if self.enabled:
            with self.lock:
                self.records[name].append(value)

    def get_stats(self):
        if not self.enabled:
            return {}

        result = {}

        for name, values in self.records.items():
            ordered = sorted(values)
            n = len(ordered)

            result[name] = {
                "count": n,
                "total_ms": sum(values),
                "avg_ms": sum(values) / n if n else 0,
                "min_ms": ordered[0] if n else 0,
                "max_ms": ordered[-1] if n else 0,
                "p50_ms": ordered[int((n - 1) * 0.50)],
                "p95_ms": ordered[int((n - 1) * 0.95)],
            }

        return result

    def export(self, path):
        with open(path, "w") as f:
            json.dump(
                self.get_stats(),
                f,
                indent=2
            )