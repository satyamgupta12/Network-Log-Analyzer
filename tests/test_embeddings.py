
from log_analyzer.embeddings import LogEmbedder
from log_analyzer.parser import parse_log


raw_logs = [
    (
        "2026-11-27T09:15:22Z R1 "
        "%LINK-3-UPDOWN: Interface GigabitEthernet0/1, "
        "changed state to down"
    ),
    (
        "2026-11-27T09:18:30Z SW1 "
        "%LINK-3-UPDOWN: Interface FastEthernet0/2, "
        "changed state to up"
    ),
]

# Convert raw messages into structured NetworkLog objects.
logs = [parse_log(line) for line in raw_logs]

# Initialize the embedding model.
embedder = LogEmbedder()

# Generate log embeddings.
vectors = embedder.embed_logs(logs)

# Generate a query embedding.
query_vector = embedder.embed_query(
    "Find network interface failures"
)

print("Number of log embeddings:", len(vectors))
print("Log vector dimensions:", len(vectors[0]))
print("Query vector dimensions:", len(query_vector))
print("First 5 vector values:", vectors[0][:5])
