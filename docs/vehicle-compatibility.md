# Vehicle compatibility knowledge base

[Project home](../README.md) | [Türkçe ana sayfa](../README.tr.md)

Proposed PostgreSQL persistence with SQLAlchemy 2 and Alembic. Separate reference variants, immutable profile revisions, vehicle instances, device bindings, observations and capability validation evidence. Use relational identifiers and JSONB for extensible technical attributes. Record provenance, observation timestamps, adapter versions and test conditions. Do not collect full VIN by default.

The initial pure comparison function reports exact, partial or unknown and lists missing, differing and extra fields. It compares supplied evidence only; exact does not imply verified or safe. Reference selection, required evidence policy and validation status are separate. No comparison result authorizes actuation.

Next: database migrations, authenticated device/vehicle registration, profile ingestion, reference approval and per-capability evidence. Unknown or incomplete profiles remain discovery-only. No live control in this increment.
