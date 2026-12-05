# Permissions Matrix

Who can do what on the project's Azure resources. Scope: resource group
`rg-retail-data-platform` (Poland Central). Roles were verified in the Azure
portal on 2026-11-29, as recorded in `docs/security.md`. The counts are people,
not accounts.

This file is the single copy of the matrix. `docs/security.md` and
`infrastructure/README.md` point here instead of repeating it.

## 1. Management plane: who can change resources

| Role | Assigned to | Scope | What it allows |
| --- | --- | --- | --- |
| Owner | 1 user, the project owner | Subscription | Full control of the subscription |
| Contributor | 5 team members | Resource group, inherited | Manage the resources in the group |
| User Access Administrator | 1 university administrator | Root, inherited | Managed by the institution |

## 2. Data plane: who can read and write the data

| Role | Assigned to | Scope | What it allows |
| --- | --- | --- | --- |
| Storage Blob Data Contributor | 6 team members | Resource group, inherited, or the storage account | Read and write data in the lake |
| Storage Blob Data Contributor | Managed identity of `synapse-retail-mwd` | Storage account `stretaildatalake01` | Lets Spark read and write ADLS Gen2 without credentials |

## 3. How the notebooks reach the data

Notebooks read and write over ABFSS with the workspace managed identity. No
account keys, connection strings or SAS tokens are stored in this repository
(ADR 0002).

## 4. What is deliberately not recorded here

No subscription ID, no tenant ID, no object IDs, no email addresses, no keys and
no tokens. Role names and counts describe the access without exposing an
identity.

## 5. How to keep it current

When a role assignment changes, verify it in the portal, update the table above,
and add a dated line to `docs/security.md` if the change affects access or
security. The two documents must not drift: this file holds the detail, the
security write-up holds the reasoning.
