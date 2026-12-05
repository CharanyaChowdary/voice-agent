# AI Assistance Audit Log

## Entry 1 - Regex Policy Detection

AI tool: ChatGPT (GPT-6.2)

Task: Generate a configurable policy detection engine.

Identified limitation:
The generated credential-request pattern can incorrectly
match preventive statements such as "Never share your OTP".

Technical diagnosis:
The regular expression detects credential-related verbs
and nouns but does not understand negation or context.

Planned remediation:
Add regression tests and contextual semantic verification.

Status: Identified through code inspection; fix pending.