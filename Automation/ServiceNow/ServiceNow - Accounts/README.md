---
id: servicenow-account-review
name: ServiceNow – Accounts
version: 0.1.1
status: draft
vendor: ServiceNow
technology:
  - ServiceNow
eramba_module: Account Reviews
summary: Every ServiceNow user, with direct and inherited roles and groups.
secrets:
  - servicenow_instance
  - servicenow_client_id
  - servicenow_client_secret_b64
  - servicenow_username
  - servicenow_password_b64
variables:
  - AUTH
  - USER_KEY
  - ROLES
  - ALLOW_EMPTY_FEED
  - MAX_USERS
  - MAX_ASSIGNMENTS
dependencies:
  - guzzlehttp/guzzle:^7.9
timeout_seconds: 240
eramba_version_tested: null
last_tested: null
---

# ServiceNow – Accounts

**Technology:** ServiceNow AI Platform (Now Platform) instance.

Sends eramba every user of your ServiceNow instance and the access each one has: its roles, direct and inherited, and its groups. Reviewers then mark in eramba which users and accesses should stay and which should be removed; nothing is changed in ServiceNow.

## 1. At a glance

| | |
|---|---|
| **Family** | Account review |
| **Each row is** | One ServiceNow user of one instance, identified by its email, for example `ana.garcia@example.com` (or its user name or `sys_id` with `USER_KEY`) |
| **Connects to** | Your ServiceNow instance, through ServiceNow's official Table API. Read-only |
| **Permission needed** | A dedicated integration user (web service access only) with read access to `sys_user`, `sys_user_has_role` and `sys_user_grmember` and to the role and group names, reached with OAuth client credentials (preferred) or basic authentication. A ServiceNow administrator creates it (§5) |
| **Included** | Every user of the instance, inactive and locked out included |
| **Not included** | Delegated roles with a validity window; group roles that no member holds; domain separation scoping; contextual (application) roles managed outside `sys_user_has_role`; group active state; role elevation; other instances (one per automation). Rows hidden from the integration user by access rules stop the run instead of being left out |
| **Size limit** | Up to 2000 accounts by default (`MAX_USERS`, maximum 5000). A larger population stops the run instead of being cut short. This version has no filter to split a larger population |
| **Roles listed** | Roles granted directly, roles inherited, and groups |

How the review families, review types and results work is explained once in the [Account Reviews overview](../../docs/account-reviews.md).

## 2. What one row looks like

One row is one person's ServiceNow user. Its roles are every access that user holds. This automation lists three kinds:

| Kind | What it means for the person | How reviewers see it |
|---|---|---|
| **Role** | A role granted to the user directly | `Role: itil [<sys_id>]` |
| **Role (inherited)** | A role the user holds through a group or a role that contains it. A role both granted directly and inherited appears once for each | `Role (inherited): approver_user [<sys_id>]` |
| **Group** | The user is a member of this group | `Group: Service Desk [<sys_id>]` |

```
Account:     ana.garcia@example.com
Description: Ana García; active; sys_id=6816f79c…
Roles:       Group: Service Desk [d625dc…]
             Role (inherited): approver_user [282bf1…]
             Role: itil [282bf1…]
```

The text in square brackets is ServiceNow's `sys_id`. It keeps two items with the same name apart; reviewers can ignore it. The description gives the name, whether the user is `active` or `inactive`, `locked out` when it is, and the `sys_id`.

You choose which kinds are listed with `ROLES` (§7): `roles` (both role kinds) and `groups`. With none, only the users are listed.

A row shows *that* Ana holds *itil*, not what that role allows.

## 3. Looking to review something else?

| I want to... | Use |
|---|---|
| See what each role grants | *ServiceNow – Role permissions* (planned) |
| Find people who left | Pair this feed with an employee list in an Exit review, for example [Entra ID – Current employees](../../Microsoft/Entra%20ID%20-%20Current%20employees/) or [Workday – Current employees](../../Workday/Workday%20-%20Current%20employees/). Inactive users of leavers stay listed until deleted |

## 4. What you will need

Collect these before you install the automation. Most items come from whoever manages **ServiceNow**, the rest from whoever manages **eramba**. If someone else installs it for you, this is the list they will ask you for.

### From your ServiceNow administrator

| # | What you need | Example | Why |
|---|---|---|---|
| 1 | **Your instance address.** | `yourcompany.service-now.com` | The automation reads users there. Custom instance addresses need a change in the script. |
| 2 | **A dedicated integration user** with *Web service access only* and read-only access to users, roles and groups (for example the roles `user_admin` and `snc_read_only`, see §5). | `integration.eramba` | eramba reads as this user and can change nothing. |
| 3 | **An OAuth client ID and client secret** (client credentials) linked to that user. | Two long random texts | Needed to sign in to ServiceNow. The secret works like a password. |

If OAuth is not allowed in your instance, the integration user's user name and password can be used instead of item 3. That password must be handled like item 3.

### From your eramba administrator

| # | What you need | Why |
|---|---|---|
| 4 | **eramba Enterprise**, on a version where Account Reviews can take their accounts from an automation (Account Review Feeds). | The automation sends its list to an Account Review feed. |
| 5 | **An eramba administrator** to install it: store the keys (Secrets), add the automation and create the Account Review feed. |  |

**Only if eramba is installed on your own servers** (not eramba Cloud): your network team must allow the eramba server to connect over HTTPS to your instance address.

### Keys and passwords

Item 3 works like a password. Store it only in eramba (*Settings > Application Configuration > Automation Secrets*) and **do not send it by email or chat**. If someone else installs the automation for you, share it through a password manager, or type it into eramba yourself.

## 5. Setup on ServiceNow

ServiceNow's REST APIs accept OAuth 2.0 bearer tokens and basic authentication. **OAuth with the client credentials grant is preferred** (no password stored in eramba; tokens expire). Use basic authentication only if your release or policy does not allow client credentials.

1. **Integration user** (`sys_user`): a dedicated user, e.g. `integration.eramba`, with **Web service access only** selected. Give it read access only:

| Access | Why |
|---|---|
| Read on `sys_user` (`sys_id`, `user_name`, `email`, `name`, `active`, `locked_out`) | Users |
| Read on `sys_user_has_role` and `sys_user_role.name` | Roles of each user, direct and inherited |
| Read on `sys_user_grmember` and `sys_user_group.name` | Group memberships (only if `ROLES` contains `groups`) |

   The simplest out-of-the-box combination is the `user_admin` role together with `snc_read_only`, which blocks every write for that user. A custom role with read ACLs on the tables above is narrower; check that it sees every row (see §9).
2. **OAuth (preferred).** In **System Properties** (global scope) create `glide.oauth.inbound.client.credential.grant_type.enabled` = `true`. Then **System OAuth → Application Registry → New → Create an OAuth API endpoint for external clients**, set the grant type to **Client Credentials** and the **OAuth Application User** to the integration user. Copy the client ID and client secret; base64-encode the secret on one line. On releases that manage inbound integrations in the **Machine Identity Console**, create the client credentials integration there instead.
3. **Basic authentication (alternative).** Set a strong password on the integration user; base64-encode it on one line.

## 6. Setup in eramba

1. Create the secrets in **Settings → Application Configuration → Automation Secrets**: `servicenow_instance` (host only), then for `AUTH` = `oauth` `servicenow_client_id` and `servicenow_client_secret_b64`, or for `AUTH` = `basic` `servicenow_username` and `servicenow_password_b64`. Secrets of the other method are not needed.
2. **Security Operations → Account Reviews → Feeds → Add Item**: Source **Automation**, Type **List of accounts to be reviewed**, then **Add** an automation:

| Setting | Value |
|---|---|
| Language | PHP 8.4 |
| Composer packages | `guzzlehttp/guzzle:^7.9` |
| Timeout | 240 seconds |
| Code | [run.php](run.php) |

3. Run **Test** in the automation editor: exit code `0`, stdout only shows the `account-review` artifact declaration, step logs appear on stderr.
4. Save, test the feed and compare the users, roles and groups with ServiceNow.
5. Attach the feed to an Account Review.

## 7. Variables

| Variable | Default | Meaning |
|---|---|---|
| `AUTH` | `oauth` | `oauth` (client credentials grant) or `basic`. |
| `USER_KEY` | `email` | Account identifier: `email`, `user_name` or `sys_id`. Users without email (often system or integration users) abort the run; use `user_name` then. |
| `ROLES` | `['roles', 'groups']` | Access listed as roles. `[]` lists users only; tables for kinds not listed are not read. |
| `ALLOW_EMPTY_FEED` | `false` | True only if zero accounts is a legitimate result. |
| `MAX_USERS` | `2000` | 1–5000 users; exceeding it aborts instead of truncating. This version has no scope filter to split a larger population. |
| `MAX_ASSIGNMENTS` | `300000` | 1–1000000 records per list (role assignments, group memberships); exceeding it aborts. |

Fixed limits: 5000 records per page, 200 seconds of collection, 4 MB per response, 8 MiB of feed, 48 MiB of memory. Rate limits (HTTP 429) are respected when the wait fits the budget. Only `POST https://<instance>/oauth_token.do` (OAuth only) and `GET https://<instance>/api/now/table/sys_user`, `sys_user_has_role` and `sys_user_grmember` are allowed.

## 8. Results

How results and failures are shown is explained in the [Account Reviews overview](../../docs/account-reviews.md). Specific to this feed: an empty feed is only accepted when `ALLOW_EMPTY_FEED` is on, which is right only if zero accounts is a legitimate result.

## 9. Troubleshooting

| Problem | Action |
|---|---|
| `Secret '…' is missing` / invalid base64 | Check the secret names for the chosen `AUTH` and that values are base64 on one line |
| `HTTP 401` on `oauth_token.do` | Client credentials property not `true`, wrong client ID or secret, or no OAuth Application User |
| `HTTP 401` on a table | Wrong user or password, the user is locked out or inactive, or a REST API access policy blocks the token |
| `HTTP 403` | The integration user cannot read one of the tables in §5 |
| `list is incomplete (N of M)` | ACLs hide rows from the integration user; grant read on every row, or records changed during the pull (retry) |
| Account key is missing | Some users have no email; set `USER_KEY` to `user_name` |
| Time budget exceeded | Too many role records for one run; set `ROLES` to `['roles']` or `['groups']`, or contact eramba about larger instances |
| Access outside the collected users | Users changed during the pull; retry later |

## 10. Customising

Adjust the documented variables. Filtering users (for example only users with roles) or adding other access tables needs new collection code. Section 4 is a copy of the [shared code blocks](../../_shared/): do not edit it here.

## 11. Removing

Stop the Account Reviews that use the feed, then remove the feed, delete the OAuth application, deactivate the integration user and delete the secrets.

## 12. Changelog

| Version | Change |
|---|---|
| 0.1.0 | Initial draft; functional and installation validation pending |
| 0.1.1 | The log ends with a SUMMARY block: `RESULT: OK` (list published, with counts), `RESULT: NOT PUBLISHED` (empty list refused) or `RESULT: FAILED` (error, nothing published); `MAX_USERS` defaults to 2000 and is limited to 5000 |

References: [Table API](https://www.servicenow.com/docs/csh?topicname=c_TableAPI.html&version=latest), [REST API authentication](https://www.servicenow.com/docs/csh?topicname=c_RESTAPI.html&version=latest), [OAuth client credentials grant](https://www.servicenow.com/docs/csh?topicname=client-credentials.html&version=latest), [read-only role `snc_read_only`](https://www.servicenow.com/docs/csh?topicname=r_ReadOnlyRole.html&version=latest), [web service access only users](https://www.servicenow.com/docs/csh?topicname=t_CreateAUser.html&version=latest).
