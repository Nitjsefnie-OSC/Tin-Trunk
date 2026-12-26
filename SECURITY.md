# Security Policy

Tin Trunk stores the private messages of its user and of other people. Security reports have high priority.

## Supported versions

| Version | Supported |
| --- | --- |
| Latest release | Yes |
| Older releases | No |

## Report a vulnerability

Do not open a public issue.

Use GitHub private vulnerability reporting:

1. Go to the **Security** tab of this repository.
2. Click **Report a vulnerability**.
3. Include:
   - The affected version and OS
   - The steps to reproduce the problem
   - The effect

Do not send a real chat. Make a small one with invented messages. `tools/trunkgen.py` can help.

## What happens next

1. We confirm that we received your report.
2. We check the problem and tell you if we accept it.
3. We fix it, release a new version and credit you in the release notes, unless you ask us not to.

Please do not disclose the problem in public until a fix is released.

## Scope

**In scope:**

- Access to the messages from another device, another user account or a website
- Bypass of the `Host`, `Origin` or session token check of the web page
- A message that runs as code in the web page or in the terminal
- An export that makes the tool write outside its folder, crash the computer or use a very large amount of memory or disk
- Message text in an error or in a log
- Text that is still in the database after `tintrunk forget`

**Out of scope:**

- Malware or other processes that run as your own user account
- The database file without encryption
- The known limits in [`docs/threat-model.md`](docs/threat-model.md)
