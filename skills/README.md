# Eramba AI Assistant Skills

Store each completed skill in this directory as one Markdown file. Use a lowercase, hyphen-separated filename based on the skill title, for example `analyse-compliance-requirements.md`.

Each skill file must begin with YAML metadata, followed by separate copyable Title, Description, and Instructions values:

~~~markdown
---
author: "github-login"
version: "1.0"
status: "draft"
modules:
  - "Policies"
use_cases:
  - "Compliance Management"
tests:
  - date: "2026-11-29"
    version: "1.0"
    model: "model-name"
    tokens: 794952
---

# Title

```text
Skill title
```

## Description

```text
Brief description of when the skill is used and its purpose.
```

## Skill

```markdown
# Skill title

Skill version: 1.0

Complete skill instructions in Markdown.
```
~~~

## Metadata rules

- `author`: Required. The GitHub login of the account that opens the pull request adding or changing the skill. For several authors, separate logins with commas. On every pull request, the check requires the pull request author's login in `author` for each skill it adds or changes.
- `version`: Required. Start a new skill at `1.0`. Increase the version when revising that skill, keeping its existing filename.
- `modules`: Optional. Include one or more values from **Allowed modules** below, spelled exactly as listed. Omit this field when no module applies.
- `use_cases`: Required. Include one or more values from **Allowed use cases** below, spelled exactly as listed.
- `status`: Optional. `draft` or `production`. Use `production` only for a skill that has passed at least one test (see `tests`) and is ready for customers. Omit it, or use `draft`, while the skill is still being developed.
- `tests`: Optional. A history of successful tests, oldest first. Add a new entry at the end each time you test; never edit or remove earlier entries. Each entry needs all four keys: `date` (`YYYY-MM-DD`, not in the future), `version` (the skill version tested, not higher than the current `version`), `model` (the model used), and `tokens` (total tokens the test consumed, a whole number without separators). Adding a test entry does not require a version bump.

The `## Skill` section contains the full instructions. Write those instructions in Markdown syntax, which Eramba displays as plain text because its Instructions field does not support rich-text formatting. Wrap the Title and Description values in fenced `text` code blocks and the full Instructions value in a fenced `markdown` code block. GitHub displays a copy button for each field; copying a block copies only its contents, without the fence. Do not include the YAML metadata in the Eramba Instructions field.

The first lines of the `## Skill` block must be the skill's `# Title` heading, a blank line, and `Skill version: X.Y`, matching `version` in the metadata. Eramba stores only the Instructions, so this line is the only way to see which version an instance has loaded. Update it whenever you bump `version`.

Keep each skill self-contained in a single file. Do not add a separate instructions file for the same skill. The README is directory guidance, not a skill.

## Allowed use cases

Each skill has one or more of these.

- `Compliance Management`
- `Risk Management`
- `Awareness Management`
- `Incident Management`
- `Online Assessments`
- `Account Reviews`
- `Data Privacy`

## Allowed modules

Each skill can optionally have one or more of these. To add a module, add it to this list in the same pull request.

- `Policies`
- `Internal Controls`
- `Incident Management`
- `Asset Management`
- `Project Management`
- `System Settings`
- `Risk Exceptions`
- `Compliance Exceptions`
- `Policy Exceptions`
- `Liabilities`
- `Third Parties`
- `Business Units`
- `Scope`
- `Goals`
- `Team Roles`
- `Program Issues`

## Naming and file rules

- The filename must be the Title, lowercased, with every run of non-alphanumeric characters replaced by a single hyphen, plus `.md`. Example: `Set Up Basic Groups and Accounts` → `set-up-basic-groups-and-accounts.md`.
- `version` uses the `MAJOR.MINOR` format, for example `1.0`.

## No real organisations

Skills ship to every Eramba instance by default. Do not name real companies, organisations, or people as the subject of an example, sample input, sample output, or worked case, and do not use their domains or their real incident, breach, or leak data. Use clearly fictional names (for example, `Example Corp`) and reserved domains (`example.com`, `example.org`, `example.net`, or names ending in `.example`). Naming a tool, data source, vendor product, or standard that the skill itself uses is allowed.

## Validation

A GitHub Actions check (`.github/workflows/validate-skills.yml`) runs `.github/scripts/validate_skills.py` on every pull request and push. It rejects a change when metadata is missing, a changed skill's `author` does not include the pull request author's GitHub login, `use_cases` or `modules` contain a value not listed above, `version` is malformed, `status` is not `draft` or `production`, a `production` skill has no `tests` entry, a `tests` entry is incomplete, malformed, or out of date order, a required section or fence is missing, the `Skill version:` line is missing or does not match `version`, or the filename does not match the Title. The no-real-organisations rule is checked in review. Run it locally with `python3 .github/scripts/validate_skills.py`.
