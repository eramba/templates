---
id: aws-key-certificate-lifecycle
name: Cryptographic Key and Certificate Lifecycle Review
version: 0.2.1
status: draft
vendor: AWS
technology:
  - AWS KMS
  - AWS Certificate Manager
  - Elastic Load Balancing
eramba_module: Internal Controls
summary: Checks KMS key rotation, certificate expiry and TLS settings on load balancers.
trigger: Audit planned date
controls:
  - Cryptographic Key and Certificate Lifecycle Review
policies:
  - Cryptography > Certificate Management
audit_frequency: quarterly
secrets:
  - aws_access_key_id
  - aws_secret_access_key
variables:
  - REGIONS
  - EXPIRY_WARNING_DAYS
  - MAX_RESOURCES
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

# Cryptographic Key and Certificate Lifecycle Review

**Technology:** AWS KMS, ACM and Elastic Load Balancing.

Read service evidence and save the audit result in eramba. **Draft: functional and installation validation pending.**

## 1. Controls and policies

Tests **Cryptographic Key and Certificate Lifecycle Review** from the [control templates](../../../GRC%20Templates/LLM%20-%20GRC%20Templates/Controls/internal_controls.csv). Policy mapping: Cryptography > Certificate Management. The methodology defines the checks.

**Schedule:** quarterly; this is a current-state review. It does not prove configuration was unchanged between executions.

## 2. What it checks

| Check | Passing condition |
|---|---|
| Keys | Active supported key metadata and a future automatic rotation date. |
| Certificates | Valid certificate, known SHA-256/384/512 RSA/ECDSA signature; expiry beyond the warning window or managed renewal currently pending. |
| TLS listeners | TLS 1.2/1.3 only; no DES, RC4 or MD5 ciphers; issued ACM certificates are inventoried. |

Passed requires every mandatory check to pass. Unsupported rotation evidence produces Pending; it is not automatically treated as a proven violation. A definitive Failed is saved only when no required evidence review remains. Authentication, permission, incomplete collection and reporting errors abort execution; they do not become control failures.

## 3. Coverage

| Methodology requirement | Implementation |
|---|---|
| Key register: algorithm, length, creation and next rotation | KMS metadata and automatic rotation status. Symmetric default keys use AES-256; numbered key specs identify the algorithm/size. |
| No overdue rotation | Active AWS_KMS symmetric keys must have automatic rotation enabled and a future next rotation date. Manual/imported/asymmetric rotation, or unavailable automatic scheduling evidence, remains pending for review of the applicable schedule and rotation records. |
| Certificate inventory and expiry | ACM details; certificates within 30 days need a current renewal in progress. Expired/revoked certificates fail. |
| No TLS 1.0/1.1 or deprecated algorithms | ALB/NLB front-end TLS policies, cipher names and ACM signature algorithms. Unknown algorithms fail rather than being assumed safe. |
| Findings and quarterly review | Evidence and conclusion on each quarterly audit. |

**Scope:** KMS keys, ACM certificates and TLS terminated on Application/Network Load Balancers in the configured regions. Classic Load Balancers, CloudFront, API Gateway, service-specific TLS, TLS behind TCP listeners, application key stores and other accounts are outside this integration.

This integration supports automatic rotation evidence for AWS_KMS symmetric keys. Other active key types remain visible and need rotation-record review before the audit can be completed. Disabled/deletion-pending keys and unissued certificates are retained as inactive observations. Attached listener certificates must be issued and present in ACM; IAM-stored certificates cannot pass this integration.

Each required evidence category must be nonempty across the selected regions. Use a control scoped to these services; this is not a statement about every cryptographic use in an AWS account.

## 4. What you will need

Collect these before you install the automation. Most items come from whoever manages **AWS**, the rest from whoever manages **eramba**. If someone else installs it for you, this is the list they will ask you for.

### From your AWS administrator

| # | What you need | Example | Why |
|---|---|---|---|
| 1 | **The AWS regions** where your KMS keys, ACM certificates and load balancers are. | `eu-west-1`, `us-east-1` | The automation only looks in these regions. |
| 2 | **Confirmation of how your KMS keys are rotated.** | AWS automatic rotation | This version only recognises AWS automatic rotation of symmetric keys. Other rotation methods show as failed. |
| 3 | **A dedicated AWS user for eramba** (an IAM user, not a person's account) with the read-only permissions listed in §5. The key policy of each KMS key must allow it too. Your AWS administrator can copy the policy from there. | `eramba-automation` | eramba reads AWS as this user. It can only read. |
| 4 | **An access key** for that user: an *access key ID* and its *secret access key*. | `AKIA…` and a long random text | Needed to sign in to AWS. The secret is shown only once when the key is created. |

### From your eramba administrator

| # | What you need | Why |
|---|---|---|
| 5 | **eramba Enterprise.** Automations are not available in other editions. |  |
| 6 | **The internal control** this automation tests, with its audit dates, and the IDs of the *Passed* and *Failed* audit results (usually 2 and 1). | The automation records the result on the control's audits. |
| 7 | **A test audit** on that control, used once to check the installation. | The first runs write a result; a test audit keeps real audits clean. |
| 8 | **An eramba administrator** to install it: store the keys (Secrets) and add the automation to the control. |  |

**Only if eramba is installed on your own servers** (not eramba Cloud): your network team must allow the eramba server to connect over HTTPS to `kms.<region>.amazonaws.com`, `acm.<region>.amazonaws.com` and `elasticloadbalancing.<region>.amazonaws.com`.

### Keys and passwords

Item 4 works like a password. Store it only in eramba (*Settings > Application Configuration > Automation Secrets*) and **do not send it by email or chat**. If someone else installs the automation for you, share it through a password manager, or type it into eramba yourself.

## 5. Setup on AWS

### 5.1 Identity

Create a dedicated read-only IAM identity and access key. Apply the policy below and grant the required key-policy access. Allow HTTPS to the regional KMS, ACM and Elastic Load Balancing endpoints.

### 5.2 Permissions

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "kms:ListKeys",
        "kms:DescribeKey",
        "kms:GetKeyRotationStatus",
        "acm:ListCertificates",
        "acm:DescribeCertificate",
        "elasticloadbalancing:DescribeLoadBalancers",
        "elasticloadbalancing:DescribeListeners",
        "elasticloadbalancing:DescribeSSLPolicies",
        "elasticloadbalancing:DescribeListenerCertificates"
      ],
      "Resource": "*"
    }
  ]
}
```

## 6. Setup in eramba

Follow [Installing an automation](../../docs/installing.md).

| Setting | Value |
|---|---|
| Secrets | `aws_access_key_id`, `aws_secret_access_key` |
| Composer packages | `aws/aws-sdk-php:^3.398` |
| Timeout | 240 seconds |
| Code | [run.php](run.php) |
| Audit dates | 1 January, April, July and October; Automated execution |

Default execution saves results. Use `DRY_RUN=true` for initial inspection; restore `false` and validate a disposable audit before scheduling.

## 7. Variables

| Variable | Default | Meaning |
|---|---|---|
| `REGIONS` | `['eu-west-1']` | 1–20 unique AWS regions. |
| `EXPIRY_WARNING_DAYS` | `30` | 30–365 days; cannot weaken the methodology's 30-day minimum. |
| `MAX_RESOURCES` | `100` | 1–500 resources/listeners; aborts when exceeded. |
| `DRY_RUN` | `false` | True prevents uploads, audit edits and comments. |
| `RESULT_PASSED_ID` | `2` | Passed option ID. |
| `RESULT_FAILED_ID` | `1` | Failed option ID; must differ from Passed. |
| `MAX_LOG_ITEMS` | `5` | 1–10 failure examples; full detail remains in CSV. |

Collection has a bounded time, page and evidence budget. Exceeding a limit aborts without saving partial results. Secrets and access tokens are excluded from evidence.

## 8. Results

Saves Passed/Failed, conclusion and UTC dates only after all required evidence can be evaluated. Otherwise saves evidence and a pending-review comment without changing the result or dates. Pending does not clear prior results or schedule a retry; use a fresh audit. Evidence is CSV plus configuration TXT. Collection errors save no result. Uploads may remain after a failed edit; a failed comment can leave a saved result. Inspect before retrying.

## 9. Troubleshooting

| Problem | Action |
|---|---|
| Missing secret / invalid configuration | Check §6–7 and run against an internal-control audit |
| API authentication or permission error | Check credentials, IAM permissions and KMS key policies |
| Missing or unsupported evidence | Inspect the CSV and coverage limits in §3; do not infer success from absence |
| Collection, pagination or evidence limit | Reduce/split the scope with a suitable integration; no partial audit is saved |
| eramba write error | Inspect the audit before retrying |
| Simulation without saved result | Restore DRY_RUN=false for scheduled use |

## 10. Customising

Adjust the documented variables to your environment. Broader control scopes and unsupported evidence patterns require additional integration; changing a result threshold cannot supply missing evidence.

## 11. Removing

Unlink the automation, retain historical audit evidence and remove its dedicated secrets and permissions when unused elsewhere. Leave operational monitoring and security controls enabled.

## 12. Changelog

| Version | Change |
|---|---|
| 0.2.1 | GENEVE, QUIC and TCP_QUIC listeners are recognised as non-TLS (they no longer fail as unknown); Ed25519 KMS keys (`ECC_NIST_EDWARDS25519`) are valid; evidence CSV cells cannot start a spreadsheet formula. Real AWS/eramba validation pending |
| 0.2.0 | Distinguish unsupported evidence from violations; pending review and stricter API collection. Real AWS/eramba validation pending |
| 0.1.0 | Initial draft; functional and installation validation pending |

References: [Key rotation](https://docs.aws.amazon.com/kms/latest/APIReference/API_GetKeyRotationStatus.html), [certificate renewal](https://docs.aws.amazon.com/acm/latest/APIReference/API_RenewalSummary.html), [TLS policies](https://docs.aws.amazon.com/elasticloadbalancing/latest/APIReference/API_DescribeSSLPolicies.html).
