# Security Policy

## Supported versions

The demos track the latest Tina4 3.x release. Fixes land on `main`; there are no release branches.

A problem in a Tina4 framework itself (tina4-python, tina4-php, tina4-ruby or tina4-nodejs) is reported the same way, here or in that framework's repository, and is fixed there.

## Reporting a vulnerability

Please do not open a public issue, pull request or discussion for a security problem.

Report it privately, using either of these:

1. **GitHub private vulnerability reporting** (preferred): open the repository's **Security** tab and choose **Report a vulnerability**. You and the maintainers get a private advisory to work in.
2. **Email:** info@tina4.com, with `SECURITY` in the subject line.

The full policy, including our safe-harbour commitment for good-faith research, is at https://tina4.com/general/security-research.html.

Please include:

- the affected demo and framework, and the framework version
- the language/framework and database engine, where relevant
- steps to reproduce, or a proof of concept
- the impact you believe it has

## What happens next

| Step | Target |
|---|---|
| Acknowledge your report | 3 business days |
| Triage and severity (CVSS v3.1) | 10 business days |
| Fix released: Critical / High | 30 days from triage |
| Fix released: Medium / Low | next scheduled release, at most 90 days |
| Public advisory (GitHub Security Advisory, CVE where applicable) | when the fix ships |

Tina4 ships one framework in four languages (Python, PHP, Ruby, Node.js). A vulnerability found in one is checked in all four, and fixed in every affected framework in the same release.

We practise coordinated disclosure. Please give us the time above before disclosing publicly; we will agree a date with you and credit you in the advisory unless you ask us not to.

## Scope

In scope: the demo code in this repository and its CI.

Out of scope: applications built from a demo (report those to their owners). Some demo routes take no token and answer only while `TINA4_DEBUG=true`; each demo's README says which. A report that depends on exposing a demo running in debug mode to an untrusted network is out of scope. A report that shows a demo route answering, or a demo token opening an application route, with debug off is in scope.
