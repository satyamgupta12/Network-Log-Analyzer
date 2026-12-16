# Data ingestion and identifiers

Input format: ISO timestamp, hostname, `%FACILITY-SEVERITY-MNEMONIC: message`. Severity ranges from 0 (emergency) to 7 (debugging). The parser is scoped to this format, not arbitrary syslog. Ingestion skips blank lines and records invalid lines with line number, raw text and error.

`generate_point_id` serializes the normalized log as canonical JSON with sorted keys, compact separators and UTC timestamp, then generates UUID5 using a versioned namespace input. Timezone-naive timestamps are rejected. Qdrant upsert uses this ID, so repeated identical normalized logs update one point. Independent events with identical content may collapse; source sequence identifiers are a future enhancement. The returned store count is submitted points, not newly inserted records.

Legacy human-readable IDs can collide across dates/interfaces/facilities and are retained for inspection. The migration script maps v1.1 labels to UUID5, rejects ambiguous mappings and creates v2.0 without overwriting the original. Existing UUID4 points do not migrate automatically: stop writers, preserve original logs, back up local storage and rebuild a fresh collection. Do not delete backups until validated.
