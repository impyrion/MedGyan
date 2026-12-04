from services import cache


def test_cache_does_not_reuse_another_question(monkeypatch):
    monkeypatch.setattr(cache, "_exact_cache_get", lambda query, version: None)

    def unexpected_semantic_lookup(*args):
        raise AssertionError("semantic answer reuse must stay disabled")

    monkeypatch.setattr(cache, "_semantic_cache_get", unexpected_semantic_lookup)
    assert cache.check_cache("What are the lumbar plexus branches?", lambda _: [], None, "v3") is None
    assert cache._query_key("same question", "v2") != cache._query_key("same question", "v3")


def test_refusals_are_not_cached(monkeypatch):
    writes = []
    monkeypatch.setattr(cache, "_exact_cache_set", lambda *args: writes.append(args))
    monkeypatch.setattr(
        cache,
        "_exact_cache_get",
        lambda query, version: cache.CacheResult("Not found in provided sources.", "", version, "exact"),
    )
    assert cache.check_cache("question", lambda _: [], None, "v3") is None

    def unexpected_semantic_write(*args):
        raise AssertionError("semantic answer cache writes must stay disabled")

    monkeypatch.setattr(cache, "_semantic_cache_set", unexpected_semantic_write)
    cache.store_in_cache("question", "Not found in provided sources.", "", "v3", lambda _: [], None)
    assert writes == []
    cache.store_in_cache("question", "An answer with citations.", "source", "v3", lambda _: [], None)
    assert len(writes) == 1
