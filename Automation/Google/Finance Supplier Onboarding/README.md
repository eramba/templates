---
id: oa-finance-supplier-onboarding
name: Finance Supplier Onboarding
version: 0.1.1
status: tested
vendor: Google
technology:
  - Google Sheets
  - eramba API
eramba_module: Third Parties
summary: Keeps eramba's suppliers in sync with the supplier list Finance keeps in Google Sheets.
trigger: Recurrent (daily)
guide: Online Assessments - Advanced Configurations (automation 1 of 3)
secrets:
  - google_service_account
  - eramba_api_token
variables:
  - SPREADSHEET_ID
  - SHEET_RANGE
  - MAX_ROWS
  - COL_NAME
  - COL_TYPE
  - COL_CONTACT_NAME
  - COL_CONTACT_SURNAME
  - COL_CONTACT_EMAIL
  - COL_FINANCE_ID
  - COL_REQUIRES_OA
  - FINANCE_ID_FIELD
  - REQUIRES_OA_FIELD
  - SUPPLIER_GROUPS
  - GRC_GROUP
  - TYPE_MAP
  - DEFAULT_TYPE_ID
  - ERAMBA_API_URL
  - ERAMBA_API_VERIFY_TLS
  - DRY_RUN
dependencies: []
timeout_seconds: 60
eramba_version_tested: 3.31.1
last_tested: 2026-10-06
---

# Finance Supplier Onboarding

> **Tutorial templates.** This is one of the three example automations of the eramba course [Online Assessments – Advanced Configurations](https://www.eramba.org/learning/courses/81). It is built for the scenario of that tutorial (a Finance supplier list, supplier accounts, a supplier questionnaire). Use it as a starting point: review and adapt it to your own process before using it in production.

**Technology:** Google Sheets. **Status:** tested. Validated end to end on eramba 3.31.1 (version 0.1.0): a new sheet row created the supplier user and the Third Party (with *Requires Online Assessment*), and a second run created nothing.

Keeps eramba's supplier list in sync with the list Finance maintains in Google Sheets. Each new supplier gets a supplier user account and a Third Party whose Third Party Contact is that account.

## At a glance

| | |
|---|---|
| **Runs** | Recurrent, daily (section *Third Parties*). |
| **Reads** | The Finance supplier sheet in Google Sheets (read-only), and existing users and Third Parties in eramba. |
| **Creates** | For each new supplier: a supplier user (Online Assessment portal only, magic-link access) and a Third Party with that user as *Third Party Contact* and the GRC group as *GRC Contact*. It also sets *Requires Online Assessment* from the sheet's *Requies OA* (Yes/No). Creating it fires the *New Item* notification, which runs [Missing Online Assessment Launch](../../eramba/Missing%20Online%20Assessment%20Launch/). |
| **Updates** | Only the *Finance Supplier ID* of an existing Third Party with the same name and no ID yet. |
| **Never does** | Delete or disable anything, change existing contacts, or send Online Assessments itself. |

## 1. Guide and scope

This is automation 1 of 3 in [Online Assessments – Advanced Configurations](https://www.eramba.org/learning/courses/81). It replaces the manual step of creating the supplier test account and the Third Party. It does not create Online Assessments; [Missing Online Assessment Launch](../../eramba/Missing%20Online%20Assessment%20Launch/) does.

## 2. What it does

| Case | Action |
|---|---|
| A Third Party already has the row's Finance Supplier ID | Nothing. |
| A Third Party has the same name but no Finance Supplier ID | Stores the ID on it (`LINKED`). Suppliers created before the ID existed are not duplicated. The log flags it as matched by name only, so you can check it is the same supplier. |
| New supplier with contact email | Reuses the user with that email if it is a supplier account (no access to the main eramba app), or creates one. If the email belongs to an internal user, the row fails (`ERROR`) and nothing is created: a sheet row must not make an internal user the recipient of supplier assessments. Then it creates the Third Party with that user as Third Party Contact, the GRC group as GRC Contact, the Finance Supplier ID and *Requires Online Assessment* (`CREATED`). |
| New supplier without contact email | Creates the Third Party without contact. The Dynamic Status *Missing Supplier Contact* flags it until the details exist. |

*Requies OA* (spelled as in the tutorial sheet) counts as Yes for `yes`, `y`, `si`, `sí`, `true`, `1` or `x`; anything else, including empty, is No. It is only set when the supplier is created.

New supplier accounts are active, use magic-link access (no local password) and only have the Online Assessment portal. Their groups are `SUPPLIER_GROUPS`.

## 3. Coverage

Only rows with a supplier name are read. Rows removed from the sheet are not deleted or disabled in eramba. If a contact email changes in the sheet, the existing Third Party is not updated, because the script never edits existing records except to store a missing Finance Supplier ID.

## 4. What you will need

Collect these before you install the automation. Most items come from whoever manages **Google**, the rest from whoever manages **eramba**. If someone else installs it for you, this is the list they will ask you for.

### From whoever manages the Finance supplier sheet

| # | What you need | Example | Why |
|---|---|---|---|
| 1 | **The address of the Finance supplier sheet** in Google Sheets, and the name of the tab that holds the list. | `https://docs.google.com/spreadsheets/d/…/edit`, tab `Sheet1` | The automation reads the suppliers from it. |
| 2 | **Confirmation of the column names** of the sheet: Supplier Name, Type, Supplier Contact Name, Supplier Contact Surname, Supplier Contact Email, Supplier ID and Requies OA. |  | The columns are found by name. Different names must be set in the variables (§7). |
| 3 | **The sheet shared as *Viewer*** with the email address of the Google service account (next table). | `eramba@yourproject.iam.gserviceaccount.com` | The automation can then read it, and nothing else. |

### From your Google Cloud administrator

| # | What you need | Example | Why |
|---|---|---|---|
| 4 | **A Google Cloud service account** in a project with the Google Sheets API enabled, and a **JSON key** for it. | A `.json` file | Needed to sign in to Google. The key works like a password. |

### From your eramba administrator

| # | What you need | Why |
|---|---|---|
| 5 | **eramba Enterprise**, with the configuration of the guide's *Implementation* chapter. |  |
| 6 | **The address you use to open eramba** in the browser. It must start with `https://`. | The automation calls the eramba API at this address. |
| 7 | **An eramba user for the integration** with *Allow APIs* turned on and permission to create users and edit Third Parties, plus an **API token** for that user. | The automation reads and saves eramba data through the eramba API as this user. |
| 8 | **An eramba administrator** to install it: store the keys (Secrets) and add the automation. |  |

The installation also needs the Third Party custom fields *Finance Supplier ID* (text) and *Requires Online Assessment* (dropdown: Undefined, Yes, No), and the groups *No Allowed Permissions*, *Suppliers* and *GRC*, as the guide describes.

**Only if eramba is installed on your own servers** (not eramba Cloud): your network team must allow the eramba server to connect over HTTPS to `oauth2.googleapis.com` and `sheets.googleapis.com`.

### Keys and passwords

Items 4 and 7 work like passwords. Store them only in eramba (*Settings > Application Configuration > Automation Secrets*) and **do not send them by email or chat**. If someone else installs the automation for you, share them through a password manager, or type them into eramba yourself.

## 5. Setup on Google

1. In a Google Cloud project, enable the Google Sheets API. Create a dedicated service account and a JSON key for it.
2. Share the Finance sheet with the service account's `client_email` as **Viewer**. The script only requests `spreadsheets.readonly`.
3. Paste the whole JSON key, as downloaded, into Secret `google_service_account`. The script reads it inside a nowdoc, so its quotes and line breaks need no escaping.

## 6. Setup in eramba

1. Create Secrets `google_service_account` and `eramba_api_token` in Settings / Application Configuration / Automation Secrets.
2. In **Third Parties**, create an automation: PHP 8.4, no Composer packages, timeout 60 s. Paste [run.php](run.php).
3. Set `SPREADSHEET_ID` and `ERAMBA_API_URL` (the HTTPS address of your eramba; required on eramba Cloud), and review the column names and IDs in §7.
4. Run with `DRY_RUN=true`, check the log, then run live. Run it again to confirm that nothing is duplicated.
5. Enable *Recurrent Automation* (daily).

## 7. Variables

| Variable | Default | Meaning |
|---|---|---|
| `SPREADSHEET_ID` | Empty | Required. The ID from the sheet URL. |
| `SHEET_RANGE` | `Sheet1!A:Z` | Tab and columns to read. The first row is the header. |
| `MAX_ROWS` | `500` | The run aborts above this, with no partial sync. |
| `COL_*` | Guide column names | Header names, case-insensitive. The name, email and Supplier ID columns are mandatory. `COL_REQUIRES_OA` is `Requies OA`, as spelled in the tutorial sheet. |
| `FINANCE_ID_FIELD` / `REQUIRES_OA_FIELD` | `Finance Supplier ID` / `Requires Online Assessment` | Names of the Third Party custom fields. The script finds their IDs by name, because custom field IDs differ between installations. |
| `SUPPLIER_GROUPS` | `No Allowed Permissions`, `Suppliers` | Groups of new supplier accounts. |
| `GRC_GROUP` | `GRC` | Group set as GRC Contact. |
| `TYPE_MAP` / `DEFAULT_TYPE_ID` | Customer 1, Supplier 2, Regulator 3 / `2` | Maps the sheet *Type* column to Third Party type IDs. |
| `ERAMBA_API_URL` | Empty | HTTPS address of your eramba, e.g. `https://yourcompany.cloud.eramba.org`. Empty uses the runner's `ERAMBA_BASE_URL`, which must then also be `https://`; on eramba Cloud it is an internal `http://` address, so set this variable. |
| `ERAMBA_API_VERIFY_TLS` | `true` | See §9. |
| `DRY_RUN` | `false` | `true` reads everything and logs the planned actions without writing. |

## 8. Results

The log lists every created and linked supplier, plus a summary line. Row errors are logged and the run continues; at the end the run exits with an error so that eramba marks it as failed. Writes are not transactional. If the account was created but the Third Party failed, the next run reuses the account.

## 9. Troubleshooting

| Problem | Action |
|---|---|
| `Secret '…' is missing` | Create the Secret with exactly that name. |
| `Custom field '…' not found` | Create the field, or fix its name in `$config`. |
| `… is an internal eramba user … not a supplier account` | The sheet's contact email belongs to an internal eramba user. Put the supplier's own contact email in the sheet. |
| `HTTP 403 GET sheets.googleapis.com/…` | Share the sheet with the service account email (`client_email`). |
| `Column '…' not found` | Fix the `COL_*` names or the sheet header. |
| eramba `401` | Enable *Allow APIs* on the token's user, or regenerate the token. |
| eramba `422` | A required field is missing or has the wrong type. Check custom fields marked as required. |
| `The eramba API URL must use https://` | Set `ERAMBA_API_URL` to the HTTPS address of your eramba, the one you open in the browser (e.g. `https://yourcompany.cloud.eramba.org`). On eramba Cloud the runner's own `ERAMBA_BASE_URL` is an internal `http://` address, so this is required there. The API token is never sent over plain HTTP. |
| TLS error to the eramba API | The runner reaches eramba through an internal URL with a self-signed certificate. Prefer a trusted certificate or a URL with one in `ERAMBA_API_URL`. Set `ERAMBA_API_VERIFY_TLS=false` only for that internal URL, never for an Internet host. |

## 10. Customising

Add fixed values to `$data` in `syncRow()` for custom fields your Third Parties require. To map other sheet columns, add a `COL_*` variable and read it with `cell()`.

## 11. Removing

Disable or delete the automation, delete the two Secrets, revoke the API token, and stop sharing the sheet with the service account. Users and Third Parties already created remain.

## 12. Changelog

| Version | Change |
|---|---|
| 0.1.1 | The eramba API URL must be HTTPS (set `ERAMBA_API_URL` on eramba Cloud). Error messages show only the HTTP status and path, never the response body, so no personal data reaches the Automation Logs. An existing internal user is never used as supplier contact; name-only matches are flagged in the log. |
| 0.1.0 | Validated end to end on eramba 3.31.1: new row → supplier user + Third Party with *Requires Online Assessment* = Yes; existing supplier skipped; re-run without duplicates. |
