
from log_analyzer.parser import parse_log
from log_analyzer.vector_store import LogVectorStore


def test_search_with_metadata_filters(tmp_path):
    logs = [
        parse_log(
            "2026-11-27T09:15:22Z R1 "
            "%LINK-3-UPDOWN: Interface GigabitEthernet0/1 down"
        ),
        parse_log(
            "2026-11-27T09:16:22Z R1 "
            "%LINK-2-UPDOWN: Interface GigabitEthernet0/2 down"
        ),
        parse_log(
            "2026-11-27T09:17:22Z SW1 "
            "%LINK-1-UPDOWN: Interface FastEthernet0/1 down"
        ),
    ]

    # Fixed-size test vectors; this test focuses on filtering,
    # not embedding quality.
    vectors = [
        [1.0] + [0.0] * 383,
        [1.0] + [0.0] * 383,
        [1.0] + [0.0] * 383,
    ]

    store = LogVectorStore(
        storage_path=str(tmp_path / "qdrant"),
    )

    try:
        store.store_logs(logs, vectors)

        results = store.search(
            query_vector=vectors[0],
            limit=5,
            hostname="R1",
            max_severity=2,
        )

        assert len(results) == 1
        assert results[0].payload["hostname"] == "R1"
        assert results[0].payload["severity"] == 2

    finally:
        store.close()


def test_duplicate_log_ingestion(tmp_path):
    log = parse_log(
        "2026-11-27T09:15:22Z R1 "
        "%LINK-3-UPDOWN: Interface GigabitEthernet0/1 down"
    )

    vector = [1.0] + [0.0] * 383

    store = LogVectorStore(
        storage_path=str(tmp_path / "qdrant"),
    )

    try:
        # First ingestion
        store.store_logs([log], [vector])

        # Second ingestion of the same log
        store.store_logs([log], [vector])

        results = store.search(
            query_vector=vector,
            limit=10,
        )

        assert len(results) == 1

    finally:
        store.close()

def test_event_state_metadata(tmp_path):

    log = parse_log(
        "2026-11-27T09:15:22Z R1 %LINK-3-UPDOWN: "
        "Interface GigabitEthernet0/1, changed state to down"
    )

    vector = [1.0] + [0.0] * 383

    store = LogVectorStore(
        storage_path=str(tmp_path / "qdrant")
    )

    try:
        store.store_logs([log], [vector])

        results = store.search(
            query_vector=vector,
            limit=1,
        )

        assert len(results) == 1

        assert results[0].payload["event_state"] == "DOWN"

        assert results[0].payload["hostname"] == "R1"

    finally:
        store.close()

def test_search_with_event_state_filter(tmp_path):

    logs = [
        parse_log(
            "2026-11-27T09:15:22Z R1 %LINK-3-UPDOWN: "
            "Interface GigabitEthernet0/1, changed state to down"
        ),
        parse_log(
            "2026-11-27T09:16:22Z R1 %LINK-3-UPDOWN: "
            "Interface GigabitEthernet0/1, changed state to up"
        ),
    ]

    vector = [1.0] + [0.0] * 383
    vectors = [vector, vector]

    store = LogVectorStore(
        storage_path=str(tmp_path / "qdrant")
    )

    try:
        store.store_logs(logs, vectors)

        results = store.search(
            query_vector=vector,
            event_state="DOWN",
        )

        assert len(results) == 1
        assert results[0].payload["event_state"] == "DOWN"

    finally:
        store.close()
