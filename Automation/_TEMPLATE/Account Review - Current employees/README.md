---
id: <source>-current-employees
name: <Provider> – Current employees
version: 0.1.0
status: draft
vendor: <Vendor>
technology:
  - <Product>
eramba_module: Account Reviews
summary: The people who work for you today, from <Product>, for exit reviews against any application.
secrets:
  - <secret_name>
variables:
  - USER_KEY
  - MAX_USERS
dependencies:
  - guzzlehttp/guzzle:^7.9
timeout_seconds: 240
eramba_version_tested: null
last_tested: null
---

# <Provider> – Current employees

**Technology:** <Source>.

Send the people who should have access today to an eramba feed of type **List of current employees** (or **List of former employees**).

## 1. At a glance

| | |
|---|---|
| **Family** | Employee list (for Exit reviews) |
| **Each row is** | <One current (or former) employee, and what identifies them> |
| **Connects to** | <Source> <API or service>, read-only |
| **Permission needed** | <Exact read-only permission>. Approved by <who grants it in Source>. |
| **Included** | <Who counts as an employee> |
| **Not included** | <Who is left out, for example contractors or people on leave> |
| **Size limit** | Up to 10000 people by default (`MAX_USERS`, maximum 50000). A larger list stops the run instead of being cut short. |
| **Roles listed** | None: employee lists carry no roles |

How the review families, review types and results work is explained once in the [Account Reviews overview](../../docs/account-reviews.md).

## 2. What one row looks like

| Kind | What it means for the person | How reviewers see it |
|---|---|---|
| None | Employee lists carry no roles; the list only says who is an employee. | Only the person's name and identifier are shown. |

```
Account:     person@example.com
Description: <Name>; <what else identifies the person, for example the employee ID>
```

The description gives <what the description shows>.

## 3. Looking to review something else?

| I want to... | Use |
|---|---|
| <Review the accounts of an application against this list> | [<Provider> – Accounts](../../<Provider>/<Accounts automation>/README.md) |
| <Use another source of employees> | [<Other provider> – Current employees](../../<Provider>/<Employees automation>/README.md) |

## 4. What you will need

One table per team, so a reader can forward it to that team. Write for a non-technical reader: plain words, an example and the reason for each item. Number items continuously across tables, and point to §5 for technical details such as permission policies.

Collect these before you install the automation. Most items come from whoever manages **<Product>**, the rest from whoever manages **eramba**. If someone else installs it for you, this is the list they will ask you for.

### From your <Product> administrator

| # | What you need | Example | Why |
|---|---|---|---|
| 1 | **A dedicated account for eramba** with the read-only permissions listed in §5. | `eramba@yourcompany.com` | eramba reads <Product> as this account. |
| 2 | **An API key** for that account. | A long random text | Needed to sign in. |
| 3 | **Which identifier the application's accounts use** (work email, employee ID…). | Work email | Employees and accounts are matched by this value. |

### From your eramba administrator

| # | What you need | Why |
|---|---|---|
| 4 | **eramba Enterprise**, on a version where Account Reviews can take their accounts from an automation (Account Review Feeds). | The automation sends its list to an Account Review feed. |
| 5 | **The Account Review feed of the application** compared with this list, in an Account Review of type *Exits*. | Leavers are found by matching both lists. |
| 6 | **An eramba administrator** to install it: store the keys (Secrets), add the automation and create the Account Review feed. | |

**Only if eramba is installed on your own servers** (not eramba Cloud): your network team must allow the eramba server to connect over HTTPS to `<api host>`.

### Keys and passwords

Item 2 works like a password. Store it only in eramba (*Settings > Application Configuration > Automation Secrets*) and **do not send it by email or chat**. If someone else installs the automation for you, share it through a password manager, or type it into eramba yourself.

## 5. Setup on <Source>

Numbered steps to create the identity and the exact read-only permissions, with why each is needed.

## 6. Setup in eramba

1. Create the secrets in **Settings → Application Configuration → Automation Secrets**: `<secret_name>`.
2. **Security Operations → Account Reviews → Feeds → Add Item**: Source **Automation**, Type **List of current employees**, then **Add** an automation:

| Setting | Value |
|---|---|
| Language | PHP 8.4 |
| Composer packages | `guzzlehttp/guzzle:^7.9` |
| Timeout | 240 seconds |
| Code | [run.php](run.php) |

3. Run **Test** in the automation editor: exit code `0`, stdout only shows the `account-review` artifact declaration, step logs appear on stderr.
4. Use it as the **Exit Feed** of an Account Review of type **Exits**.

## 7. Variables

| Variable | Default | Meaning |
|---|---|---|
| `USER_KEY` | `email` | Identifier compared with the application accounts. |
| `MAX_USERS` | `10000` | 1–50000 people; exceeding it aborts instead of truncating. |

## 8. Results

How results and failures are shown is explained in the [Account Reviews overview](../../docs/account-reviews.md). Specific to this list: an empty list is never published.

## 9. Troubleshooting

| Problem | Action |
|---|---|

## 10. Customising

Which variables can change and what needs new collection code.

## 11. Removing

Stop the dependent Account Reviews, then remove the feed, the identity and the secrets.

## 12. Changelog

| Version | Change |
|---|---|
| 0.1.0 | Initial draft; functional and installation validation pending |
