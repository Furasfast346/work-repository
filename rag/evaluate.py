"""Retrieval regression evaluation on a fixed synthetic corpus."""
import json
import tempfile
from pathlib import Path
from .index import Index

CORPUS = {
    "auth": "Rotate access tokens in account settings. Revoke the old token.",
    "billing": "Refund policy: contact billing support within seven days.",
    "storage": "Restore backups using the storage administrator console.",
    "network": "Network timeouts can be investigated with the status dashboard.",
    "export": "Export reports in CSV format from the reports screen.",
    "roles": "Managers can edit products; regular users can read products.",
}
CASES = [
    ("How do I rotate tokens?", "auth"),
    ("Where is the refund policy?", "billing"),
    ("How do I restore backups?", "storage"),
    ("Network timeouts", "network"),
    ("CSV export", "export"),
    ("Who can edit products?", "roles"),
]


def main():
    with tempfile.TemporaryDirectory() as directory:
        index = Index(Path(directory) / "eval.sqlite3")
        for source, content in CORPUS.items():
            index.ingest(source, content)
        ranks = [next((i for i, hit in enumerate(index.search(query, 3), 1)
                       if hit.source == source), 0) for query, source in CASES]
        recall = sum(rank > 0 for rank in ranks) / len(ranks)
        mrr = sum(1 / rank for rank in ranks if rank) / len(ranks)
        print(json.dumps({"cases": len(ranks), "recall_at_3": recall, "mrr_at_3": mrr}))
        return 0 if recall == 1 else 1


if __name__ == "__main__":
    raise SystemExit(main())
