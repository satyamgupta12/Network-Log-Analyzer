import pytest
from log_analyzer.parser import parse_log
from log_analyzer.retrieval import LogRetriever
from log_analyzer.vector_store import LogVectorStore


class FakeEmbedder:
    def embed_query(self, query: str) -> list[float]:
        return [1.0] + [0.0] * 383


def test_retrieve_logs_with_metadata_filter(tmp_path):
    logs = [
        parse_log(
            "2026-11-27T09:15:22Z R1 "
            "%LINK-3-UPDOWN: Interface GigabitEthernet0/1, changed state to down"
        ),
        parse_log(
            "2026-11-27T09:16:22Z R1 "
            "%LINK-2-UPDOWN: Interface GigabitEthernet0/2, changed state to down"
        ),
        parse_log(
            "2026-11-27T09:17:22Z SW1 "
            "%LINK-1-UPDOWN: Interface FastEthernet0/1, changed state to down"
        ),
    ]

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

        retriever = LogRetriever(
            embedder=FakeEmbedder(),
            vector_store=store,
        )

        results = retriever.retrieve(
            query="Why did the network interface go down?",
            limit=5,
            hostname="R1",
            max_severity=2,
        )

        assert len(results) == 1
        assert results[0].log.hostname == "R1"
        assert results[0].log.severity == 2
        assert isinstance(results[0].score, float)

    finally:
        store.close()

def test_automatic_metadata_filtering(tmp_path):
    logs = [
        parse_log(
            "2026-11-27T09:15:22Z R1 "
            "%LINK-3-UPDOWN: Interface GigabitEthernet0/1, changed state to down"
        ),
        parse_log(
            "2026-11-27T09:16:22Z R2 "
            "%BGP-5-ADJCHANGE: Neighbor 192.168.1.1 Down"
        ),
        parse_log(
            "2026-11-27T09:17:22Z R2 "
            "%OSPF-5-ADJCHG: Neighbor 10.0.0.2 changed state to DOWN"
        ),
    ]

    vectors = [[1.0] + [0.0] * 383 for _ in logs]

    store = LogVectorStore(
        storage_path=str(tmp_path / "qdrant")
    )

    try:
        store.store_logs(logs, vectors)

        retriever = LogRetriever(
            embedder=FakeEmbedder(),
            vector_store=store,
            auto_filter=True,
        )

        results = retriever.retrieve(
            "Which BGP neighbor went down on R2?"
        )

        assert len(results) == 1
        assert results[0].log.hostname == "R2"
        assert results[0].log.facility == "BGP"

    finally:
        store.close()

def test_disabled_automatic_filtering(tmp_path):
    logs = [
        parse_log(
            "2026-11-27T09:15:22Z R1 "
            "%LINK-3-UPDOWN: Interface GigabitEthernet0/1, changed state to down"
        ),
        parse_log(
            "2026-11-27T09:16:22Z R2 "
            "%LINK-3-UPDOWN: Interface GigabitEthernet0/1, changed state to down"
        ),
    ]
    vectors = [[1.0] + [0.0] * 383 for _ in logs]

    store = LogVectorStore(
        storage_path=str(tmp_path / "qdrant")
    )

    try:
        store.store_logs(logs, vectors)

        retriever = LogRetriever(
            embedder=FakeEmbedder(),
            vector_store=store,
            auto_filter=False,
        )

        results = retriever.retrieve(
            "What happened on R1?"
        )

        assert len(results) == 2

    finally:
        store.close()

def test_explicit_filter_precedence(tmp_path):
    logs = [
        parse_log(
            "2026-11-27T09:15:22Z R1 "
            "%LINK-3-UPDOWN: Interface GigabitEthernet0/1, changed state to down"
        ),
        parse_log(
            "2026-11-27T09:16:22Z R2 "
            "%LINK-3-UPDOWN: Interface GigabitEthernet0/1, changed state to down"
        ),
    ]

    vectors = [[1.0] + [0.0] * 383 for _ in logs]

    store = LogVectorStore(
        storage_path=str(tmp_path / "qdrant")
    )

    try:
        store.store_logs(logs, vectors)

        retriever = LogRetriever(
            embedder=FakeEmbedder(),
            vector_store=store,
            auto_filter=True,
        )

        results = retriever.retrieve(
            query="What happened on R1?",
            hostname="R2",
        )

        assert len(results) == 1
        assert results[0].log.hostname == "R2"

    finally:
        store.close()


@pytest.mark.parametrize(
    "query, auto_filter, event_state, expected_states",
    [
        ("Which BGP neighbor went down?", True, None, {"Down"}),
        ("Which BGP neighbor recovered?", True, None, {"Up"}),
        ("Show BGP failures", True, None, {"Down"}),
        ("Show BGP up and down events", True, None, {"Up", "Down"}),
        ("Which BGP neighbor went down?", False, None, {"Up", "Down"}),
        ("Which BGP neighbor went down?", True, "UP", {"Up"}),
    ],
)
def test_event_aware_retrieval(
    tmp_path, query, auto_filter, event_state, expected_states
):
    logs = [
        parse_log(
            "2026-11-27T09:15:22Z R2 "
            "%BGP-5-ADJCHANGE: Neighbor 192.168.1.1 Down"
        ),
        parse_log(
            "2026-11-27T09:16:22Z R2 "
            "%BGP-5-ADJCHANGE: Neighbor 192.168.1.1 Up"
        ),
    ]

    vectors = [[1.0] + [0.0] * 383 for _ in logs]

    store = LogVectorStore(
        storage_path=str(tmp_path / "qdrant")
    )

    try:
        store.store_logs(logs, vectors)

        retriever = LogRetriever(
            embedder=FakeEmbedder(),
            vector_store=store,
            auto_filter=auto_filter,
        )

        results = retriever.retrieve(
            query=query,
            event_state=event_state,
        )

        actual_states = {
            result.log.message.split()[-1]
            for result in results
        }

        assert actual_states == expected_states
        assert len(results) == len(expected_states)

    finally:
        store.close()