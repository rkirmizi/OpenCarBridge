# Vehicle compatibility knowledge base

[Project home](../README.md) | [Türkçe ana sayfa](../README.tr.md)

PostgreSQL persistence uses SQLAlchemy 2 and Alembic. Reference variants are
separate from pseudonymous vehicle instances. A variant may have multiple
immutable profile revisions containing JSONB technical attributes and
provenance, plus the required capability set for that reference. Per-capability
evidence records validation status, evidence details, unit and freshness
interval. Profile/evidence rows reject updates and deletes;
new knowledge is represented by a new revision.

The authenticated user API exposes a read-only capability catalog and accepts
observed attributes for comparison. Results are exact, partial or unknown and
include missing, differing and extra fields, profile provenance and capabilities
without validation evidence. Exact matches do not establish compatibility,
safety or actuation authorization.

Apply the schema with `alembic upgrade head` after configuring
`OCB_DATABASE_URL`. Administrative profile ingestion and approval, authenticated
vehicle-instance provisioning, device bindings and production profile review
remain follow-up work. Unknown or incomplete profiles remain discovery-only.
No live control is supported.
