# Source index

Store only text-based indexes (Markdown, YAML, JSON, or CSV) here. Each source record should include a stable key, document type, author/title when verified, controlled storage location, cryptographic hash, version, access date, and copyright or sharing status. Do not copy the original binary document into this repository.

Machine-specific absolute paths belong in `.local/source-paths.yaml`, which is
ignored by Git. Public records live in `source-index/records/` and must contain
only the original filename, cryptographic identity, size/page metadata, a
recommended source-directory identifier, and a path-independent logical
location.

