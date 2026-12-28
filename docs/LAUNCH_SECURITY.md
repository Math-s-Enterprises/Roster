# Authentication and upload safeguards

Authentication attempts use atomic MongoDB counters shared by all backend workers.
Limits are per client address and endpoint, counting successful and failed attempts:

| Endpoint | Requests | Window |
|---|---:|---:|
| Login / Google sign-in | 20 | 60 seconds |
| Signup / forgot password / explicit Google link | 5 | 15 minutes |
| Reset password | 10 | 60 seconds |

Excess attempts return HTTP 429 and `Retry-After`; database errors fail closed with
503. Counters contain hashed addresses, not raw IPs, and expire through MongoDB's
TTL index. Fixed windows can allow two windows' allowances near a boundary. People
sharing an office/public IP also share its allowance. This is not DDoS protection.

Before deployment, configure Uvicorn to trust only the actual ingress proxy and
verify `request.client.host` represents the end user. Do not blindly trust arbitrary
`X-Forwarded-For` headers or expose a backend that trusts all forwarding sources.
Without correct ingress configuration everyone may share the proxy's allowance;
overly broad trust lets attackers spoof addresses. Test this on Railway staging.

Google sign-in looks up the verified Google subject first. New Google users
choose a password before an account is created. Existing password users can
choose **Settings → Link Google** and confirm their current password and the
matching Google identity. A successful link signs out all devices. A unique
partial index prevents one Google identity being assigned to two users.
Investigate any existing duplicates before enabling that index.

Legacy accounts with a password and a Google identity but no verified link
marker must confirm mailbox ownership through Forgot password once. This
includes older dual-credential signups whose origin cannot be distinguished
from automatic links. Check email delivery before switching. Closed accounts
remain subject to the existing deletion and restoration window.

Roster uploads read at most 25 MB plus one byte. Contact uploads read at most
5 MB plus one byte. Spreadsheet, CSV and PDF processing uses short-lived
workers with time and memory limits. Expanded workbook size, dimensions and
PDF rendering area are bounded separately. Keep ingress request limits in
place because multipart files may be spooled before a route runs.

The consent screen controls Google sign-in scripts, optional preferences and
external fonts. The old Emergent and PostHog scripts have been removed.

See [account recovery and billing](../README.md#account-recovery-and-billing)
for Stripe verification and webhook setup. Closing an account revokes local
subscription access after provider cancellation. Restoring the account
does not reinstate a canceled subscription.
