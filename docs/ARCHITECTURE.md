# Architecture

Current implementation validates the complete dependency graph before executing any callable. A bounded thread pool executes ready tasks. Results, failures and blocked tasks are returned separately. Dependency ordering is not data transport. Callables must be trusted and thread-safe.

Future durable runtime: task specification -> validated DAG -> transactional admission -> leased worker -> independent acceptance -> durable outcome. A single authoritative queue must own transitions. Provider adapters must report actual usage or unknown, never invent zero cost. Restart recovery must avoid duplicate execution; external side effects require idempotency keys. These are design requirements, not implemented guarantees.
