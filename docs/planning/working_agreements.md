# Working Agreements

Rules agreed at kickoff, kept short.

## 1. Repository rules

- Each member works only on the files they own. Shared changes are coordinated.
- No passwords, API keys, connection strings or SAS tokens in the repository. The CI workflow scans for secret patterns on every push (ADR 0007).
- No large datasets in the repository. Only a small sample is kept in `data/sample/`.
- Every notebook states its inputs, outputs and how to run it.
- Work is integrated on `main`. The CI checks run on every push and pull request.

## 2. Consistency rules

1. Nobody starts a part that depends on a schema that has not been agreed.
2. Any change to a column name or data type is announced to the whole team and recorded in `docs/data/data_contract.md`.
3. Each member tests their own part before handing it over.
4. Each member documents the files they create and how to run them.
5. A task is not Done until it is reviewed and tested.
6. Processing must be re-runnable without duplicating data.
7. Paid resources (Spark pool, SQL pool) are not left running without need.
8. Problems and conflicts are raised early, not at the end of the project.

## 3. Definition of done by area

| Area | Done when |
|---|---|
| Dataset | The source is known and the data fits the model |
| Azure | The services connect to each other and read and write successfully |
| Ingestion | Files arrive without loss or unintended duplication |
| Processing | Cleaning and validation run, and every rejected record has a reason |
| Modeling | Relationships, keys and totals are correct |
| SQL | All tables and views run |
| BI | Dashboard numbers match the SQL results |
| Pipeline | The system runs from start to finish |
| Documentation | Someone new can understand the project and re-run it |

Screenshots are supporting evidence only. A real execution with verifiable results is required.

## 4. Follow-up

- A short daily follow-up (15 to 20 minutes): what I finished, what I do next, and whether anything blocks me.
- Tasks are tracked on GitHub Projects with the columns Backlog, Ready, In Progress, Code Review, Testing and Done.