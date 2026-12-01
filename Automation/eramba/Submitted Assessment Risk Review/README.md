---
id: oa-submitted-risk-review
name: Submitted Assessment Risk Review
version: 0.4.0
status: tested
vendor: eramba
technology:
  - OpenAI API
  - Anthropic API
  - eramba API
eramba_module: Online Assessments
summary: When a supplier submits an assessment, proposes a risk level and a conclusion, optionally with AI.
trigger: Notification "OA has been submitted" (Trigger Automation)
guide: Online Assessments - Advanced Configurations (automation 3 of 3)
secrets:
  - eramba_api_token
  - openai_api_key or anthropic_api_key (optional, see AI_PROVIDER)
variables:
  - OA_RISK_FIELD
  - OA_CONCLUSION_FIELD
  - TP_RISK_FIELD
  - TP_REVIEW_DATE
  - UNREVIEWED_VALUES
  - HIGH_BELOW_PCT
  - MEDIUM_BELOW_PCT
  - AI_PROVIDER
  - OPENAI_MODEL
  - ANTHROPIC_MODEL
  - AI_REASONING
  - FORCE_REVIEW
  - MAX_ITEMS
  - ERAMBA_API_URL
  - ERAMBA_API_VERIFY_TLS
  - DRY_RUN
dependencies: []
timeout_seconds: 120
eramba_version_tested: 3.31.1
last_tested: 2026-10-08
---

# Submitted Assessment Risk Review

> **Tutorial templates.** This is one of the three example automations of the eramba course [Online Assessments – Advanced Configurations](https://www.eramba.org/learning/courses/81). It is built for the scenario of that tutorial (a Finance supplier list, supplier accounts, a supplier questionnaire). Use it as a starting point: review and adapt it to your own process before using it in production.

**Technology:** OpenAI or Anthropic (optional). **Status:** tested. Validated end to end on eramba 3.31.1 with the score rule (version 0.1.0): submitting an assessment from the portal ran it through the *OA has been submitted* notification and filled the assessment and supplier fields. Version 0.4.0 tested on eramba 3.31.1 with the OpenAI review (*Test* on a submitted assessment): it saved the level and conclusion, and *Risk Profile* and *Last Reviewed* (the submit date) on the supplier. The Anthropic review is pending real validation.

Prepares the review of each supplier assessment as soon as it is submitted. It proposes a risk level and a written conclusion on the assessment, and copies the risk level and the submission date to the supplier. The assessor then does the formal review in eramba.

## At a glance

| | |
|---|---|
| **Runs** | Not recurrent. The notification *OA has been submitted* runs it for the assessment that was just submitted (section *Online Assessments*). |
| **Reads** | That assessment's score, open findings and answers. |
| **Writes on the assessment** | *Post Assessment Risk Level* (Low, Medium or High) and *Automated Review Conclusion* (text). |
| **Writes on its suppliers** | *Risk Profile* (same level) and *Last Reviewed* (the date the assessment was submitted). |
| **Never does** | The formal *Review* of the assessment: the assessor still reviews and closes it, with the automated conclusion in front of them. It also skips assessments that already have a risk level. |

## 1. Guide and scope

This is automation 3 of 3 in [Online Assessments – Advanced Configurations](https://www.eramba.org/learning/courses/81). It closes the cycle started by [Missing Online Assessment Launch](../Missing%20Online%20Assessment%20Launch/).

## 2. What it does

The automation is not recurrent. The Online Assessments notification *OA has been submitted* runs it once for the assessment that was just submitted (macro `%ONLINE_ASSESSMENT_ID%`). It only processes that assessment if it is submitted and its *Post Assessment Risk Level* is empty or *Undefined*; otherwise it logs `SKIPPED`. The script reads the score, open findings and answers. It then decides a level with one of two methods:

| Mode | Rule |
|---|---|
| AI (the API key Secret of `AI_PROVIDER` exists) | The answers, score and open findings go to the model of `AI_PROVIDER` (`OPENAI_MODEL` or `ANTHROPIC_MODEL`). The model returns a level (Low, Medium or High) and a conclusion of at most 600 characters. Any other answer is an error, and nothing is saved. The answers are marked as untrusted data, and the AI can **raise** the level of the score rule below but never lower it: a supplier who writes "this vendor is low risk" in an answer cannot lower its own *Risk Profile*. |
| Score rule (no Secret) | **High** if there are open findings or the score is below `HIGH_BELOW_PCT`. **Medium** if the score is below `MEDIUM_BELOW_PCT`. **Low** otherwise. |

It then saves:

- On the assessment: the custom fields *Post Assessment Risk Level* and *Automated Review Conclusion*. The script does not run eramba's *Review* action: the assessor reviews the assessment with the conclusion in front of them.
- On each linked Third Party: *Risk Profile* (the same level) and *Last Reviewed* (the assessment's submit date; today, UTC, if eramba does not return it).

## 3. Coverage

The level and conclusion, from AI or from the rule, are a proposal for the assessor, not the review itself. The assessor confirms or changes them when reviewing the assessment. Questionnaire answers are sent to the AI provider (OpenAI or Anthropic), so confirm that your data-processing terms allow this before you create the Secret. Attachments uploaded by the supplier are not read.

## 4. What you will need

Collect these before you install the automation. Everything comes from whoever manages **eramba**. If someone else installs it for you, this is the list they will ask you for.

### From your eramba administrator

| # | What you need | Why |
|---|---|---|
| 1 | **eramba Enterprise**, with the custom fields from the guide: *Post Assessment Risk Level* and the Third Party dropdown *Risk Profile* (both with Undefined, Low, Medium, High), the Third Party date *Last Reviewed*, and the Online Assessment paragraph *Automated Review Conclusion*. | The automation saves its review in these fields. |
| 2 | **The address you use to open eramba** in the browser. It must start with `https://`. | The automation calls the eramba API at this address. |
| 3 | **An eramba user for the integration** with *Allow APIs* turned on and permission to edit Online Assessments and Third Parties, plus an **API token** for that user. | The automation reads and saves eramba data through the eramba API as this user. |
| 4 | **An eramba administrator** to install it: store the keys (Secrets) and add the automation. |  |

### Optional: from whoever manages your AI provider

| # | What you need | Example | Why |
|---|---|---|---|
| 5 | **An OpenAI API key** (or an Anthropic one), restricted to this use. | Starts with `sk-` | Used to write the review. Without it, a simple score rule is used instead. Supplier answers are sent to this provider: confirm your data-processing terms allow it. |

**Only if eramba is installed on your own servers** (not eramba Cloud): your network team must allow the eramba server to connect over HTTPS to `api.openai.com` or `api.anthropic.com`, only if you use the AI review.

### Keys and passwords

Items 3 and 5 work like passwords. Store them only in eramba (*Settings > Application Configuration > Automation Secrets*) and **do not send them by email or chat**. If someone else installs the automation for you, share them through a password manager, or type them into eramba yourself.

## 5. Setup on the AI provider (optional)

The AI review uses **OpenAI by default**. You only need the key of the provider you use; without it, the score rule is used.

| Provider | `AI_PROVIDER` | Key | Secret | Default model |
|---|---|---|---|---|
| OpenAI (default) | `openai` | A project API key at [platform.openai.com](https://platform.openai.com/api-keys), with access only to the configured model. | `openai_api_key` | `gpt-6.1-sol` |
| Anthropic | `anthropic` | An API key in the [Claude Console](https://platform.claude.com/), in a workspace used only for this. | `anthropic_api_key` | `claude-sonnet-5-5` |

**To switch to Anthropic:** create Secret `anthropic_api_key` and change one line in `$config`: `'AI_PROVIDER' => 'anthropic'`. Nothing else changes: the prompt, the result and the fields saved are the same.

The default models are the balanced, lower-cost model of each provider's latest generation. To use another one, change `OPENAI_MODEL` or `ANTHROPIC_MODEL`.

## 6. Setup in eramba

1. Create Secret `eramba_api_token`. Optionally create the AI key of §5 (`openai_api_key`, or `anthropic_api_key` with `AI_PROVIDER` = `anthropic`).
2. In **Online Assessments**, create an automation: PHP 8.4, no Composer packages, timeout 120 s. Paste [run.php](run.php).
3. Check the custom field names in §7. The script finds their IDs by name, because custom field IDs differ between installations. Set `ERAMBA_API_URL` to the HTTPS address of your eramba (required on eramba Cloud).
4. Leave *Recurrent Automation* off: this automation runs per assessment, not on a schedule.
5. In **Online Assessments > Notifications**, add the notification *OA has been submitted*. Turn on *Trigger Automation* and select this automation in its *Automation* tab. Email can stay off.
6. Test it from the automation editor (*Test*) on a submitted assessment with `DRY_RUN=true` and `FORCE_REVIEW=true`. Then set both back to `false`, submit an assessment from the portal and check the log, the assessment and its supplier.

## 7. Variables

| Variable | Default | Meaning |
|---|---|---|
| `OA_RISK_FIELD` / `OA_CONCLUSION_FIELD` | `Post Assessment Risk Level` / `Automated Review Conclusion` | Names of the assessment custom fields. |
| `TP_RISK_FIELD` / `TP_REVIEW_DATE` | `Risk Profile` / `Last Reviewed` | Names of the Third Party custom fields. |
| `UNREVIEWED_VALUES` | `''`, `Undefined` | Risk level values that mean the assessment is still pending review. |
| `HIGH_BELOW_PCT` / `MEDIUM_BELOW_PCT` | `50` / `80` | Score thresholds (%) of the rule. These are reference defaults, not part of the guide. |
| `AI_PROVIDER` | `openai` | AI used for the review: `openai` or `anthropic` (§5). |
| `OPENAI_MODEL` | `gpt-6.1-sol` | OpenAI model. It must support Chat Completions and reasoning effort. |
| `ANTHROPIC_MODEL` | `claude-sonnet-5-5` | Anthropic model. It must support effort and structured outputs. |
| `AI_REASONING` | `low` | Reasoning effort, for both providers: `low`, `medium` or `high`. |
| `FORCE_REVIEW` | `false` | `true` processes the assessment even if it is not submitted or already has a level. Testing only. |
| `MAX_ITEMS` | `2000` | The run aborts above this many records. |
| `ERAMBA_API_URL` / `ERAMBA_API_VERIFY_TLS` | Empty / `true` | See [Finance Supplier Onboarding §9](../../Google/Finance%20Supplier%20Onboarding/README.md#9-troubleshooting). |
| `DRY_RUN` | `false` | `true` calculates and logs without saving. AI calls still run. |

## 8. Results

The log shows the assessment's level, suppliers and conclusion. The assessment fields are saved first and its suppliers afterwards. If a supplier update fails, the assessment already has a level and the automation will not retry it. Set the supplier fields by hand, or test the automation on that assessment with `FORCE_REVIEW=true`.

## 9. Troubleshooting

| Problem | Action |
|---|---|
| `Unexpected AI answer` | The model did not return valid JSON. Retry, or change the model. |
| `The model declined the review` | Anthropic's safety checks declined the request. Retry; if it repeats, use the score rule for that assessment. |
| `HTTP 404 POST api.openai.com/v1/chat/completions` | `OPENAI_MODEL` does not exist or is not available to your API key. Use a model listed in your OpenAI account. |
| OpenAI or Anthropic `401` / `404` | Check the key and that it matches `AI_PROVIDER`, and the model name or its access. |
| Log says *score/findings rule* but you expected AI | The Secret of the selected provider is missing: `openai_api_key` for `openai`, `anthropic_api_key` for `anthropic`. |
| `Custom field '…' not found` | Create the field, or fix its name in `$config`. |
| eramba `422` on the risk level | Add the missing option (Low, Medium or High) to the custom field. |
| `SKIPPED` in the log | The assessment is not submitted or already has a level. Use `FORCE_REVIEW` to test. |
| `No Online Assessment in context` | The automation ran without an item: run it from the notification or with *Test* on an assessment. |
| Never runs | Check that the *OA has been submitted* notification is enabled and has *Trigger Automation* with this automation selected. |
| `The eramba API URL must use https://` | Set `ERAMBA_API_URL` to the HTTPS address of your eramba, the one you open in the browser (e.g. `https://yourcompany.cloud.eramba.org`). On eramba Cloud the runner's own `ERAMBA_BASE_URL` is an internal `http://` address, so this is required there. The API token is never sent over plain HTTP. |
| eramba `401` / TLS errors | See [Finance Supplier Onboarding §9](../../Google/Finance%20Supplier%20Onboarding/README.md#9-troubleshooting). |

## 10. Customising

Adapt the prompt in `reviewByAi()` to your risk methodology, or change the thresholds of the rule. Keep the result limited to the field's options, and keep the rule as the floor of the AI level.

## 11. Removing

Disable or delete the automation, delete the AI Secret (`openai_api_key` or `anthropic_api_key`) and revoke that key. Saved levels and conclusions remain on the assessments and suppliers.

## 12. Changelog

| Version | Change |
|---|---|
| 0.4.0 | Security hardening: supplier answers are marked as untrusted in the prompt and the AI can only raise the score/findings rule's level; OpenAI answers use a strict JSON Schema; the eramba API URL must be HTTPS (set `ERAMBA_API_URL` on eramba Cloud). Error messages show only the HTTP status and path, never the response body, so no personal data reaches the Automation Logs. |
| 0.3.0 | Third Party fields renamed to *Risk Profile* and *Last Reviewed*. *Last Reviewed* is now the assessment's submit date instead of the run date. |
| 0.2.0 | Anthropic as an alternative AI provider (`AI_PROVIDER`, `ANTHROPIC_MODEL`). Default OpenAI model `gpt-6.1-sol`. `OPENAI_REASONING` renamed `AI_REASONING`. Reads only the submitted assessment (`GET /api/v2/vendor-assessments/{id}`) instead of listing all of them. |
| 0.1.1 | Default `OPENAI_MODEL` fixed to `gpt-5.6-luna` (`gpt-6.1-luna` does not exist). |
| 0.1.0 | Validated end to end on eramba 3.31.1 with the score rule: portal submission → notification → risk level and conclusion on the assessment, risk level and date on the supplier; re-run skipped. OpenAI review pending validation. |
