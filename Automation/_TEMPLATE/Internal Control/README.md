# Automation template

Copy this folder to `Automation/<Vendor>/<Exact Control Title>/` and replace this outline with your integration's details. Follow [Writing automations](../../docs/writing-automations.md), or give that guide and the [public skill](../../skills/eramba-control-automation/SKILL.md) to your agent.

The accompanying [run.php](run.php) is an authoring scaffold, not an executable audit. It refuses to write until its guards are deliberately removed after implementation. Supply configuration/context validation, complete evidence collection and the evaluation required by your control. Do not publish unfinished placeholders as a working integration.

**Security:** use only official Composer packages from the provider or the library’s own project. No unofficial provider wrappers or forks. Verify provenance and resolved dependencies; use read-only credentials, eramba Secrets, verified HTTPS, bounded collection and redacted diagnostics. See the [security guidance](../../docs/writing-automations.md#dependencies-and-security).

Use this metadata at the top of the completed README:

```yaml
---
id: provider-control-test
name: Exact Control Title
version: 0.1.0
status: draft
vendor: Vendor
technology:
  - Specific service
eramba_module: Internal Controls
summary: One sentence on what it checks, at most 140 characters.
trigger: Audit planned date
controls:
  - Exact Control Title
audit_frequency: quarterly   # weekly | twice-monthly | monthly | quarterly | annually
secrets: []
variables: []
dependencies: []
timeout_seconds: 240
eramba_version_tested: null
last_tested: null
---
```

Set the timeout to your implementation's requirement within the destination runner's limit. Populate secrets, variables and dependencies to match the code. Add policy mappings only if supplied. Use the exact control title as the document heading and identify technology separately. Fill `vendor`, `technology` and `audit_frequency` with values from the [metadata vocabulary](../../metadata-vocabulary.yml). Do not add `frameworks`: the catalogue takes them from the control mapping through `controls`. Rebuild the catalogue as described in [Automation metadata](../../METADATA.md).

## 1. Controls and policies

Identify the source control, methodology and any success criteria. Record provenance without private data. State the audit schedule and evidence window, explaining provider retention constraints. Keep policy mappings separate from acceptance criteria.

## 2. What it checks

List each check and its passing/failing conditions. Distinguish a completed failed audit from technical errors. Do not imply partial checks complete the whole methodology.

## 3. Coverage

Map every methodology requirement to implementation or an explicit gap. Define population, sampling, exceptions and unsupported cases. Describe how mandatory manual work remains pending.

## 4. What you will need

One table per team, so a reader can forward it to that team. Write for a non-technical reader: plain words, an example and the reason for each item. Number items continuously across tables, and point to §5 for technical details such as permission policies.

Collect these before you install the automation. Most items come from whoever manages **<Product>**, the rest from whoever manages **eramba**. If someone else installs it for you, this is the list they will ask you for.

### From your <Product> administrator

| # | What you need | Example | Why |
|---|---|---|---|
| 1 | **A dedicated account for eramba** with the read-only permissions listed in §5. | `eramba@yourcompany.com` | eramba reads <Product> as this account. |
| 2 | **An API key** for that account. | A long random text | Needed to sign in. |

### From your eramba administrator

| # | What you need | Why |
|---|---|---|
| 3 | **eramba Enterprise.** Automations are not available in other editions. | |
| 4 | **The internal control** this automation tests, with its audit dates, and the IDs of the *Passed* and *Failed* audit results (usually 2 and 1). | The automation records the result on the control's audits. |
| 5 | **A test audit** on that control, used once to check the installation. | The first runs write a result; a test audit keeps real audits clean. |
| 6 | **An eramba administrator** to install it: store the keys (Secrets) and add the automation to the control. | |

**Only if eramba is installed on your own servers** (not eramba Cloud): your network team must allow the eramba server to connect over HTTPS to `<api host>`.

### Keys and passwords

Item 2 works like a password. Store it only in eramba (*Settings > Application Configuration > Automation Secrets*) and **do not send it by email or chat**. If someone else installs the automation for you, share it through a password manager, or type it into eramba yourself.

## 5. Setup on the target system

### 5.1 Identity

Explain how to create the dedicated read-only identity and store credentials in eramba Secrets.

### 5.2 Permissions

List the precise permissions and where to apply them.

## 6. Setup in eramba

Link to the installation guide using the path appropriate to the destination folder. List Secret names, Composer packages, timeout, code and audit dates. Explain the first dry-run and disposable-audit validation.

## 7. Variables

Document every configuration key, shipped default, meaning and valid range. Identify reference defaults not prescribed by the methodology. Keep mandatory checks unconditional.

## 8. Results

Describe conclusion, evidence and comments, including partial-write behavior. Implement and document pending/manual review when required: evidence and comment only, without final result or completion dates. Do not present invented output as a real execution.

## 9. Troubleshooting

Cover configuration, permissions, incomplete/unsupported evidence, limits and persistence failures with practical actions.

## 10. Customising

Describe supported scope and objective changes without weakening required coverage.

## 11. Removing

Describe unlinking the automation and removing unused credentials/permissions while retaining historical evidence.

## 12. Changelog

Record actual changes by version and distinguish local verification from real installation validation.
