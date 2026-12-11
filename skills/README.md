# Eramba AI Assistant Skills

Store each completed skill in this directory as one Markdown file. Name the skill as described in **Skill titles** below, and the file after the skill name without its prefix, for example `analyse-requirements.md` for `Compliance - Analyse Requirements`.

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
Compliance - Skill name
```

## Description

```text
Brief description of when the skill is used and its purpose.
```

## Skill

```markdown
# Compliance - Skill name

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

The first lines of the `## Skill` block must be the skill's `# Title` heading (exactly the Title value, prefix included), a blank line, and `Skill version: X.Y`, matching `version` in the metadata. Eramba stores only the Instructions, so this line is the only way to see which version an instance has loaded. Update it whenever you bump `version`.

Keep each skill self-contained in a single file. Do not add a separate instructions file for the same skill. The README is directory guidance, not a skill.

## Skill titles

Every Title has the form `Prefix - Name`: a prefix, a space, a hyphen, a space, then the skill name.

- **Use-case prefix.** When the skill serves a use case, the prefix is that use case from **Allowed title prefixes** below. A skill that serves several use cases joins them with a hyphen and no spaces: `Compliance-Awareness - Name`.
- **Module prefix.** When the skill works on one module on its own, without depending on a use-case workflow (for example, on the output of another skill), the prefix is the module name from **Allowed modules** without spaces, singular or plural, followed by `Module`: `InternalControlModule - Name` for module `Internal Controls`. A module is never a use-case prefix: `Audit`, `Policies` or `Internal Controls` alone are not valid prefixes.
- **Setup** is for skills that configure eramba before any use-case work (groups, accounts, views).
- **No repeated words.** The name must not repeat the prefix: `Compliance - Assess Coverage`, not `Compliance - Assess Compliance Coverage`; `OnlineAssessments - Create Questionnaires`, not `OnlineAssessments - Create Online Assessment Questionnaires`.
- **Matching metadata.** A use-case prefix needs its use case in `use_cases` (shown in brackets below). A module prefix needs its module in `modules`.
- **References.** When one skill names another (for example, `skill "Compliance - Design Internal Control Tests"`), use the full Title, prefix included, and update those references when a Title changes.

## Allowed title prefixes

To add a prefix, add it to this list in the same pull request.

- `Setup` (any use case)
- `Compliance` (`Compliance Management`)
- `Risk` (`Risk Management`)
- `Awareness` (`Awareness Management`)
- `Incident` (`Incident Management`)
- `OnlineAssessments` (`Online Assessments`)
- `AccountReviews` (`Account Reviews`)
- `DataPrivacy` (`Data Privacy`)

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

- The filename must be the Title's name part (after `Prefix - `), lowercased, with every run of non-alphanumeric characters replaced by a single hyphen, plus `.md`. Example: `Setup - Set Up Basic Groups and Accounts` → `set-up-basic-groups-and-accounts.md`. The prefix is left out so that changing a prefix does not rename the file.
- `version` uses the `MAJOR.MINOR` format, for example `1.0`.

## No real organisations

Skills ship to every Eramba instance by default. Do not name real companies, organisations, or people as the subject of an example, sample input, sample output, or worked case, and do not use their domains or their real incident, breach, or leak data. Use clearly fictional names (for example, `Example Corp`) and reserved domains (`example.com`, `example.org`, `example.net`, or names ending in `.example`). Naming a tool, data source, vendor product, or standard that the skill itself uses is allowed.

## Validation

A GitHub Actions check (`.github/workflows/validate-skills.yml`) runs `.github/scripts/validate_skills.py` on every pull request and push. It rejects a change when metadata is missing, a changed skill's `author` does not include the pull request author's GitHub login, `use_cases` or `modules` contain a value not listed above, `version` is malformed, `status` is not `draft` or `production`, a `production` skill has no `tests` entry, a `tests` entry is incomplete, malformed, or out of date order, a required section or fence is missing, the `Skill version:` line is missing or does not match `version`, the Title does not follow **Skill titles** (format, allowed prefix, matching `use_cases` or `modules`, repeated prefix word), the `## Skill` heading differs from the Title, or the filename does not match the Title's name part. The no-real-organisations rule is checked in review. Run it locally with `python3 .github/scripts/validate_skills.py`.
