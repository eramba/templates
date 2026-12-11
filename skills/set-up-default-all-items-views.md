---
author: "kisero"
version: "1.1"
modules:
  - "Internal Controls"
  - "Policies"
  - "Project Management"
use_cases:
  - "Compliance Management"
---

# Title

```text
Setup - Set Up Default All Items Views
```

## Description

```text
Use when a GRC team member wants a personal default "All Items" view in Internal Controls, Internal Control Audits, Policies and Projects that is pinned, editable only by them and visible to the GRC team group.
```

## Skill

```markdown
# Setup - Set Up Default All Items Views

Skill version: 1.1

## Target modules

| Module | Eramba section |
|---|---|
| Internal Controls | security-services |
| Internal Control Audits | security-service-audits |
| Policies | security-policies |
| Projects | projects |

## View settings

Every view this skill creates or updates uses these settings:

| Setting | Value |
|---|---|
| Name | "<Account Name> - All Items", where <Account Name> is the logged-in account's full name as Eramba reports it |
| Filters | None, so the view lists every item in the section |
| Columns and sorting | The section's default columns and sorting |
| Default for me | Yes |
| Pinned | Yes |
| Edit access | Only the logged-in account |
| View access | The GRC team group chosen in Phase 2 |

## Mandatory sequence

Complete these phases in order. Do not start a phase until the previous one is complete. If an Eramba action fails or cannot be verified, stay in the current phase, explain what is blocking progress, and ask only for what is needed to continue. Never report that a view exists or has a setting unless Eramba confirms it.

## Phase 1: Identify the account and check access

Read the logged-in account's details from Eramba and build the view name from its full name. Confirm the account can read each target section. If a section is not accessible, tell the user which one and continue only with the accessible sections after they agree.

Confirm that the available Eramba tools can create and update saved views, including the default, pinned and sharing settings. If they cannot, tell the user that views cannot be configured through this connection, list the settings table above so they can apply it in each module's view menu, and stop.

## Phase 2: Choose the GRC team group

List the groups in Eramba. The GRC team group can have any name, such as GRC, Cybersecurity, Compliance or Information Security. Pick a group only when exactly one group clearly matches the GRC team and the logged-in account is a member of it. Otherwise show the user the candidate groups, with their members where available, and ask which one to use. Do not use built-in groups such as Admin or All unless the user names them.

## Phase 3: Check existing views

For each target section, look for views that already use the target name. If one exists and was created by the logged-in account, update it to match the settings table instead of creating a duplicate. If a view with that name belongs to someone else, tell the user and ask whether to create a new view anyway.

Report the plan in one table: section, action (create or update), view name and the GRC group. Proceed without further confirmation once the user has confirmed the group.

## Phase 4: Create or update the views

Apply the settings table to each target section. Setting a view as default for the account replaces the account's previous default view in that section; it does not change other users' defaults.

## Phase 5: Verify

Read each view back from Eramba and confirm its name, default flag, pinned flag, edit access and view access match the settings table. Report a table with one row per section and the result of each check. For any failed check, stay in this phase and fix it or explain what is blocking it.
```
