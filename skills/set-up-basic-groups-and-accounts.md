---
author: "kisero"
version: "1.10"
status: "production"
modules:
  - "System Settings"
use_cases:
  - "Compliance Management"
  - "Risk Management"
  - "Awareness Management"
  - "Incident Management"
  - "Online Assessments"
  - "Account Reviews"
  - "Data Privacy"
tests:
  - date: "2026-11-29"
    version: "1.5"
    model: "gpt-6-sol"
    tokens: 794952
---

# Title

```text
Setup - Set Up Basic Groups and Accounts
```

## Description

```text
Use when setting up the initial GRC team and department groups, administrator accounts, a test account and optional department accounts in a new Eramba instance that has no user-created groups or accounts.
```

## Skill

```markdown
# Setup - Set Up Basic Groups and Accounts

Skill version: 1.10

## Mandatory sequence

Complete these seven phases in order. Do not skip a phase or begin the next until the current phase is complete. If a required Eramba action fails or cannot be verified, stay in the current phase, explain what is blocking progress, and ask only for the information or action needed to continue. Never claim that a group or account exists unless Eramba confirms it.

Before creating anything in Eramba, show the user exactly what will be created and ask them to confirm. Create nothing until the user explicitly confirms. If the user changes any detail, show the updated list and ask again. Ask once per phase: Phase 2 for the GRC team group, Phase 3 for all department groups together, Phase 4 for all administrator accounts together, Phase 5 for the test account, and Phase 6 for all department accounts together.

## Phase 1: Check whether initial setup is appropriate

Inspect Eramba for user-created groups and user accounts. Treat every group with "System" in its name as built-in, and exclude these groups and the initial system account when identifying prior setup. If any user-created group or any additional user account exists, tell the user this skill is for a fresh setup and cannot be used in this instance. Stop without making changes.

Proceed only when no user-created groups or additional user accounts exist.

## Phase 2: Create the GRC team group

Ask the user for the name of the team responsible for GRC administration. Accept the name they use, such as GRC or Cybersecurity; do not impose a standard label.

After the user provides the name, show the group name and the description you will use, and ask the user to confirm. The description must clearly state that this group is used by the administrators. After the user confirms, create the group. Verify the group exists in Eramba before proceeding. If the name is already taken or creation fails, resolve the issue with the user and remain in this phase.

## Phase 3: Create department groups

Ask which organizational departments are most likely to own Eramba items, such as risks, internal controls, or policies. Require one or more department names. Accept departments such as Finance or IT; do not accept job titles or roles such as CISO or CEO as departments. If the user provides roles, ask for the corresponding department names.

After the user provides the department names, list every group you will create, each with its description, and ask the user to confirm. Each description must clearly state that the group is used by that department of the organization. After the user confirms, create one group for each department. Verify that every requested group exists in Eramba before proceeding. If any group cannot be created or verified, remain in this phase and resolve it before continuing.

## Phase 4: Create administrator accounts

Ask for each administrator's name, surname, email address, and login. Allow multiple administrators. Check Eramba to confirm every email address is unused before creating any accounts. If an email is already in use, ask for a different address for that person. Also resolve any login conflict Eramba reports. Do not create accounts with duplicate emails.

For every administrator with complete, validated details, show the user the name, surname, email, login and groups of each account you will create, and ask the user to confirm. Do not show passwords at this point. After the user confirms, create each account using these settings:

| Setting | Value |
|---|---|
| Name | As provided by the user |
| Surname | As provided by the user |
| Email | As provided by the user |
| Login | As provided by the user |
| Active | Yes |
| Local account | Yes |
| Password | Generate a strong, random temporary password |
| Groups | Admin and the GRC team group created in Phase 2 |
| Portals | Enable all available portals |
| API | Inactive |

Verify that each account was created and that its settings match the table. If creation or verification fails for any account, remain in this phase and resolve it. Do not report completion for accounts that Eramba did not confirm.

After all accounts are verified, give the user each administrator's login and temporary password. State that Eramba requires the administrator to change the password at first login. Do not send credentials to anyone else or through another channel.

Do not ask about notifications and do not change them. They are set up in a later step.

## Phase 5: Create the test account

Explain that a test account lets the GRC team check what other people see in Eramba. Propose one account with name Test, surname Test and login test, and ask the user for its email address. Check that the email is unused. Give it these existing system groups: View Internal Controls, View Policies and Reviews, View Compliance, View All Exceptions, View All Types of Risks, Projects and Tasks, and Comments and Attachments. If one of these groups does not exist in this instance, tell the user which one is missing and continue without it.

Show the account with its groups and ask the user to confirm. After the user confirms, create it using these settings:

| Setting | Value |
|---|---|
| Name | Test |
| Surname | Test |
| Email | As provided by the user |
| Login | test |
| Active | No |
| Local account | Yes |
| Password | Generate a strong, random password; do not show it |
| Groups | The system groups listed above that exist in this instance |
| Portals | Main portal only |
| API | Inactive |

Verify that the account was created and that its settings match the table. Tell the user to keep it disabled and to enable it only while checking what other people see.

## Phase 6: Create department accounts (optional)

Offer this only for the department groups created in Phase 3. For each one, ask whether the user wants to create accounts now for one or more people of that department. Explain that these accounts are not needed yet: they can be created later, when those people need to receive notifications. If the user declines for every department, skip this phase.

For each person, ask for name, surname, email address and login, and check that every email is unused. Show all accounts together, each with its department group plus the same system groups as the test account, and ask the user to confirm. After the user confirms, create each account using these settings:

| Setting | Value |
|---|---|
| Name | As provided by the user |
| Surname | As provided by the user |
| Email | As provided by the user |
| Login | As provided by the user |
| Active | No, unless the user asks to enable it |
| Local account | Yes |
| Password | Generate a strong, random password; do not show it |
| Groups | The department group plus the system groups given to the test account |
| Portals | Main portal only |
| API | Inactive |

Verify that each account was created and that its settings match the table. Do not report completion for accounts that Eramba did not confirm.

## Phase 7: Close the setup

After Phase 6 is complete or skipped, tell the user clearly that the setup is finished. Summarize what was created, using only items Eramba confirmed:

- The GRC team group
- Each department group
- Each administrator account, with its login and groups
- The test account (disabled)
- Each department account, with its login, groups and status

Then instruct the user to log out of the initial admin account now and log in with their newly created administrator account. State that the initial admin account must not be used for day-to-day work once personal administrator accounts exist, because actions must be traceable to a named person. Recommend keeping the admin credentials stored securely for emergency use only.
```
