from phase2.cache import QueryCache


def test_cache_miss_for_new_query():
    cache = QueryCache(max_size=3)

    found, result = cache.get(("query1",))

    assert found is False
    assert result is None
    assert cache.stats()["misses"] == 1


def test_cache_hit_returns_stored_result():
    cache = QueryCache(max_size=3)
    expected = ["result1", "result2"]

    cache.set(("query1",), expected)
    found, result = cache.get(("query1",))

    assert found is True
    assert result == expected
    assert cache.stats()["hits"] == 1


def test_cache_evicts_least_recently_used_entry():
    cache = QueryCache(max_size=2)

    cache.set(("query1",), ["result1"])
    cache.set(("query2",), ["result2"])

    # Access query1 so query2 becomes least recently used
    cache.get(("query1",))

    cache.set(("query3",), ["result3"])

    assert cache.get(("query1",))[0] is True
    assert cache.get(("query2",))[0] is False
    assert cache.get(("query3",))[0] is True


def test_cache_clear_resets_entries_and_statistics():
    cache = QueryCache(max_size=3)

    cache.set(("query1",), ["result1"])
    cache.get(("query1",))
    cache.get(("query2",))

    cache.clear()

    stats = cache.stats()

    assert stats["entries"] == 0
    assert stats["hits"] == 0
    assert stats["misses"] == 0
    assert stats["hit_rate"] == 0.0


def test_cache_hit_rate():
    cache = QueryCache(max_size=3)

    cache.set(("query1",), ["result1"])
    cache.get(("query1",))
    cache.get(("query2",))

    assert cache.stats()["hit_rate"] == 0.5
