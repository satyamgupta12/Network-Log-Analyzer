
from log_analyzer.ingestion import ingest_log_file


def test_ingest_log_file(tmp_path):
    log_file = tmp_path / "sample.log"

    log_file.write_text(
        "2026-11-27T09:15:22Z R1 "
        "%LINK-3-UPDOWN: Interface GigabitEthernet0/1 down\n"
        "This is an invalid log\n"
        "2026-11-27T09:18:30Z SW1 "
        "%LINK-3-UPDOWN: Interface FastEthernet0/2 up\n",
        encoding="utf-8",
    )

    result = ingest_log_file(log_file)

    assert result.total_lines == 3
    assert len(result.logs) == 2
    assert len(result.errors) == 1
    assert result.errors[0].line_number == 2
    assert result.logs[0].hostname == "R1"
