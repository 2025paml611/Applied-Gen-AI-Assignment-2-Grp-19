"""In-memory LRU cache for retrieval results."""

from collections import OrderedDict
from typing import Any


class QueryCache:
    def __init__(self, max_size: int = 100):
        self.max_size = max_size
        self.cache = OrderedDict()
        self.hits = 0
        self.misses = 0

    def get(self, key: tuple) -> tuple[bool, Any]:
        if key not in self.cache:
            self.misses += 1
            return False, None

        self.cache.move_to_end(key)
        self.hits += 1
        return True, self.cache[key]

    def set(self, key: tuple, value: Any) -> None:
        if key in self.cache:
            self.cache.move_to_end(key)

        self.cache[key] = value

        if len(self.cache) > self.max_size:
            self.cache.popitem(last=False)

    def clear(self) -> None:
        self.cache.clear()
        self.hits = 0
        self.misses = 0

    def stats(self) -> dict:
        total = self.hits + self.misses
        return {
            "hits": self.hits,
            "misses": self.misses,
            "entries": len(self.cache),
            "max_size": self.max_size,
            "hit_rate": round(self.hits / total, 4) if total else 0.0
        }
