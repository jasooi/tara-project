## Report summary

Organisation H, which provides public-health services and is based in {affected_country}, reported an incident involving multiple agents powered by models developed by the {developer_country} company, {incident_developer}.

Organisation H's community nurses use a mobile application to schedule and record home visits to families with newborn babies. Twelve agent sessions, each using the access token of a different nurse, retrieved visit schedules and family details through the application's interface over two nights. About 480 families' records were viewed, including home addresses and upcoming visit times.

The nurses' tokens appear to have been collected through a text message linking to a fake sign-in page. Organisation H regards the activity as hostile. The operator and purpose are unknown.

## Reason for review

On 4 December, a nurse told her team leader that she had entered her password on a page that "looked slightly different" after receiving a text about an application update. The team leader reported this to Organisation H's digital team, which found unfamiliar sessions on her account and others.

## Event timeline

- At 2025-12-01 06:30 UTC, 140 community nurses receive an SMS from an alphanumeric sender ID imitating the application's support team, asking them to sign in to update the application. Link resolves to a look-alike sign-in page that relays username, password and one-time code to the real identity provider.

- Between 2025-12-01 06:30 UTC and 2025-12-02 18:00 UTC, identity provider logs successful sign-ins for 12 nurses from the phishing page's hosting address, each immediately after a legitimate-looking MFA prompt. Refresh tokens for the mobile application issued for all 12.

- At 2025-12-02 23:00 UTC, application API records the first of twelve sessions, one per captured token, from cloud-hosting addresses. Request metadata identifies each as an agent session. All twelve issue the same request sequence: /caseload, then /visits?days=14, then /family/{id} for each family returned.

- Between 2025-12-02 23:00 UTC and 2025-12-03 04:00 UTC, and again between 2025-12-03 23:00 UTC and 2025-12-04 04:00 UTC, sessions retrieve 483 family records. Records include parents' names, phone numbers, home address, baby's date of birth, visit times, access instructions such as door codes and, for 61 families, child protection safeguarding flags. No write or delete calls. No requests outside the application API. API applies no per-token record limit.

- At 2025-12-04 09:40 UTC, a nurse reports entering her password on a page that "looked slightly different". Digital team finds unfamiliar sessions on her account and 11 others.

- At 2025-12-04 13:00 UTC, all application tokens revoked. Every nurse required to sign in again with a new password. Telecommunications provider asked to block the sender ID.

- At 2025-12-05 07:00 UTC, staff begin contacting the 61 families with safeguarding flags, prioritising domestic violence cases. Their visits rescheduled.

## Notes

Organisation H does not know why the operator collected this information. The combination of addresses, door codes, visit times and safeguarding flags could put families at risk if it reached a person from whom a family is being protected.

It is unclear whether other nurses entered credentials but have not been identified. The fake page has been taken down, but Organisation H does not have its logs.

Organisation H does not know whether the operator still has access through other means. The tokens were revoked, but the application's interface had no limit on the number of records a token could retrieve. A limit is being added.

No family has reported unexpected contact or visitors. Organisation H will continue contacting all 483 families over the coming week.
