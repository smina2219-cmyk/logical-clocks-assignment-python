from src.versioned_kv import VersionedKV


def test_versioned_store_replaces_causally_newer_value():
    store = VersionedKV(3)
    store.seed("x", 0)
    store.put("x", 1, [1, 0, 0], physical_time_ns=10)
    result = store.put("x", 2, [2, 0, 0], physical_time_ns=20)
    assert result.value == 2
    assert not store.conflicts


def test_versioned_store_detects_concurrent_versions_and_merges():
    store = VersionedKV(3, merge_strategy="merge")
    store.seed("x", 0)
    store.put("x", 1, [1, 0, 0], physical_time_ns=10)
    result = store.put("x", 0, [0, 1, 0], physical_time_ns=20)
    assert result.value == 1
    assert list(result.vector_clock) == [1, 1, 0]
    assert len(store.conflicts) == 1
