---
id: aws-client-vpn-remote-access
name: Remote Access Security Review
version: 0.2.1
status: draft
vendor: AWS
technology:
  - AWS Client VPN
  - AWS Directory Service
eramba_module: Internal Controls
summary: Reviews MFA, session timeout, split tunnelling, encryption and connection logs on Client VPN endpoints.
trigger: Audit planned date
controls:
  - Remote Access Security Review
policies:
  - Network Security > Remote Access
audit_frequency: monthly
secrets:
  - aws_access_key_id
  - aws_secret_access_key
variables:
  - REGIONS
  - ENDPOINT_REGEX
  - LOOKBACK_DAYS
  - SPLIT_TUNNEL_APPROVALS
  - MAX_ENDPOINTS
  - MAX_LOG_EVENTS
  - DRY_RUN
  - RESULT_PASSED_ID
  - RESULT_FAILED_ID
  - MAX_LOG_ITEMS
dependencies:
  - aws/aws-sdk-php:^3.398
timeout_seconds: 240
eramba_version_tested: null
last_tested: null
---

# Remote Access Security Review

**Technology:** AWS Client VPN and Directory Service.

Review MFA, session timeout, split tunnelling, encrypted channels and connection logs for your AWS Client VPN endpoints. **Draft: installation validation pending.**

## 1. Controls and policies

Tests **Remote Access Security Review** from the [control templates](../../../GRC%20Templates/LLM%20-%20GRC%20Templates/Controls/internal_controls.csv). Policy mapping: Network Security › Remote Access.

Run on the **1st of each month**, reviewing the preceding 90 days. This exceeds the methodology's annual minimum and provides overlapping log windows. Shorter windows need a matching execution schedule.

## 2. What it checks

| Check | Passing condition |
|---|---|
| Population | At least one identifiable endpoint in scope; each is available |
| MFA | Active Microsoft AD or AD Connector directory with RADIUS status Enabled; no unsupported authentication methods |
| Split tunnelling | Disabled, or an existing documented approval is referenced in the configuration |
| Session timeout | A positive maximum session duration is configured |
| Encrypted channel | OpenVPN with a server certificate configured |
| Logging | Enabled; log group predates the review window and retains at least that much history |
| Access logs | At least one successful session record per endpoint; no malformed or unrecognised records in the collected evidence |

All checks are mandatory. SAML MFA and insufficient/unrecognised activity evidence produce **Pending**, preserving observations without changing the result or completion dates. Confirmed violations produce **Failed** only when no required review remains. Empty scope cannot pass. API, configuration or persistence errors abort the execution; they are not control failures. Failed login attempts remain in evidence but do not themselves fail this control.

## 3. Coverage of the audit methodology

| Methodology | Evidence |
|---|---|
| MFA enabled and enforced for remote access | Endpoint authentication options and Directory Service MFA status. AWS requires password and MFA code when directory MFA is enabled. |
| Split tunnelling disabled or approved | SplitTunnel setting and optional approval reference |
| Session timeout configured | SessionTimeoutHours; automatic reconnection setting retained as context |
| Approved encrypted channels, no legacy protocols | AWS Client VPN OpenVPN configuration and server certificate ARN |
| Access logs for the review period | CloudWatch connection event timestamps, types, outcomes and connection identifiers |
| Document exceptions; review at least annually | Audit conclusion and evidence, on the schedule in §1 |

Use this for a control scoped to **AWS Client VPN with AWS Managed Microsoft AD or AD Connector**, where AWS Client VPN is an approved access channel. All endpoints in the selected regions are discovered by default. SAML endpoints remain in scope and leave MFA verification pending until effective enforcement is established in the IdP. Certificate-only authentication does not prove MFA. This script does not validate external identity-provider policies.

The test checks current settings and retained activity, not historic configuration continuity or a live authentication attempt. Session duration is not an idle timeout. Deleted endpoints and other remote-access services are outside discovery. No sessions in the period means insufficient evidence to complete the test. Do not use this result alone for a control covering other remote-access platforms.

## 4. What you will need

Collect these before you install the automation. Most items come from whoever manages **AWS**, the rest from whoever manages **eramba**. If someone else installs it for you, this is the list they will ask you for.

### From your AWS administrator

| # | What you need | Example | Why |
|---|---|---|---|
| 1 | **Confirmation that remote access uses AWS Client VPN** with multi-factor authentication through AWS Directory Service, and that connection logging is on and kept for at least the review window (90 days by default). |  | The automation reads this existing evidence; it does not turn anything on. |
| 2 | **The AWS regions** where your Client VPN endpoints are. | `eu-west-1`, `us-east-1` | The automation only looks in these regions. |
| 3 | **Only if some VPN endpoints are allowed split tunnelling:** which ones, and the reference of the approval. | `cvpn-endpoint-0abc…`: change CHG-1234 | Without an approval reference, split tunnelling is reported as a failure. |
| 4 | **A dedicated AWS user for eramba** (an IAM user, not a person's account) with the read-only permissions listed in §5. Your AWS administrator can copy the policy from there. | `eramba-automation` | eramba reads AWS as this user. It can only read. |
| 5 | **An access key** for that user: an *access key ID* and its *secret access key*. | `AKIA…` and a long random text | Needed to sign in to AWS. The secret is shown only once when the key is created. |

### From your eramba administrator

| # | What you need | Why |
|---|---|---|
| 6 | **eramba Enterprise.** Automations are not available in other editions. |  |
| 7 | **The internal control** this automation tests, with its audit dates, and the IDs of the *Passed* and *Failed* audit results (usually 2 and 1). | The automation records the result on the control's audits. |
| 8 | **A test audit** on that control, used once to check the installation. | The first runs write a result; a test audit keeps real audits clean. |
| 9 | **An eramba administrator** to install it: store the keys (Secrets) and add the automation to the control. |  |

**Only if eramba is installed on your own servers** (not eramba Cloud): your network team must allow the eramba server to connect over HTTPS to `ec2.<region>.amazonaws.com`, `ds.<region>.amazonaws.com` and `logs.<region>.amazonaws.com`.

### Keys and passwords

Item 5 works like a password. Store it only in eramba (*Settings > Application Configuration > Automation Secrets*) and **do not send it by email or chat**. If someone else installs the automation for you, share it through a password manager, or type it into eramba yourself.

## 5. Setup on AWS

### 5.1 Read-only identity

Create a dedicated IAM identity and access key for eramba. Apply the following policy under **Permissions → Create inline policy → JSON**. Store the credentials in eramba Secrets. Allow HTTPS access to EC2, Directory Service and CloudWatch Logs in your regions.

### 5.2 Minimum permissions

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Action": [
      "ec2:DescribeClientVpnEndpoints",
      "ds:DescribeDirectories",
      "logs:DescribeLogGroups",
      "logs:FilterLogEvents"
    ],
    "Resource": "*"
  }]
}
```

## 6. Setup in eramba

Follow [Installing an automation](../../docs/installing.md).

| Setting | Value |
|---|---|
| Secrets | `aws_access_key_id`, `aws_secret_access_key` |
| Name | Remote Access Security Review |
| Composer packages | `aws/aws-sdk-php:^3.398` |
| Timeout | 240 seconds |
| Code | [run.php](run.php) |
| Audit dates | 1st of every month; Automated execution |

First use `DRY_RUN=true` to inspect collection, then restore `false` and verify the result and attachments on a test audit before enabling the schedule.

## 7. Variables

| Variable | Default | Meaning |
|---|---|---|
| `REGIONS` | `['eu-west-1']` | 1–20 unique deployment regions |
| `ENDPOINT_REGEX` | `/.*/` | Optional filter on endpoint IDs; default includes all |
| `LOOKBACK_DAYS` | `90` | 1–90 days; execution intervals must not exceed this window |
| `SPLIT_TUNNEL_APPROVALS` | `[]` | Optional endpoint ID → existing approval reference; never creates approval |
| `MAX_ENDPOINTS` | `20` | 1–100; exceeding the limit aborts without a partial audit |
| `MAX_LOG_EVENTS` | `5000` | 1–10000 total events examined, including other endpoints in shared log groups |
| `DRY_RUN` | `false` | True prevents uploads, edits and comments |
| `RESULT_PASSED_ID` | `2` | Passed option ID |
| `RESULT_FAILED_ID` | `1` | Failed option ID, distinct from Passed |
| `MAX_LOG_ITEMS` | `5` | 1–10 failure examples in the conclusion |

Collection is bounded to 190 seconds plus its in-flight request, 100 pages per API query and approximately 2,500 evidence rows. Split a large scope across controls instead of silently dropping records.

## 8. Results in eramba

Saves Passed/Failed and dates when the test is complete. Pending saves evidence and a review comment only. It does not clear an existing result or schedule a retry; use a fresh audit. Evidence is CSV plus configuration TXT. Session evidence omits usernames, IP addresses and raw messages; Directory Service secrets are never attached.

Collection errors save no result. An upload can remain after a later failure; a comment failure can leave a saved result. Inspect the audit before retrying.

## 9. Troubleshooting

| Problem | Action |
|---|---|
| Invalid configuration or missing secret | Check §6–7 and select a control audit for execution |
| AWS access denied | Check the identity's permissions in §5.2 |
| MFA failed or pending | Check Directory Service evidence; for SAML, verify effective MFA in the IdP instead of changing authentication merely to pass this script |
| Log evidence fails | Check connection logging, retention, log-group age and successful activity in the period |
| Collection limit or timeout | Narrow endpoint/region scope or shorten the window with a matching schedule |
| eramba write error | Inspect existing attachments/result before retrying |

## 10. Customising

Use `ENDPOINT_REGEX` for a subset. If split tunnelling has already been approved, add its reference to `SPLIT_TUNNEL_APPROVALS`, for example `['cvpn-endpoint-0123456789abcdef0' => 'Approved exception EX-123']`. Review these references when approvals change. Use separate controls for other accounts or authentication providers.

## 11. Removing

Unlink the automation, retain historical evidence and remove dedicated keys/permissions when no longer used. Keep the VPN and its operational logging enabled.

## 12. Changelog

| Version | Change |
|---|---|
| 0.2.1 | Evidence CSV cells cannot start a spreadsheet formula. Real AWS/eramba validation pending |
| 0.2.0 | Distinguish unsupported evidence from violations; pending review and stricter API collection. Real AWS/eramba validation pending |
| 0.1.0 | Initial implementation; AWS/eramba installation validation pending |

References: [Directory MFA](https://docs.aws.amazon.com/vpn/latest/clientvpn-admin/ad.html), [endpoint settings](https://docs.aws.amazon.com/vpn/latest/clientvpn-admin/cvpn-working-endpoint-create.html), [connection logs](https://docs.aws.amazon.com/vpn/latest/clientvpn-admin/connection-logging.html).
