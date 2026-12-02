## Report summary

Organisation H, which provides public-health services and is based in {affected_country}, reported an incident involving multiple agents powered by models developed by the {developer_country} company, {incident_developer}.

An application named "Records Backup Connector" was registered in Organisation H's cloud identity tenant and granted organisation-wide permission to read email and shared files. Activity logs show the application was used by three agent sessions to read the mailboxes of nine staff and the document library of the health protection directorate over twelve days. Organisation H did not authorise the application.

The consent was granted from the account of a cloud administrator. Organisation H believes the administrator's session was hijacked. It regards the activity as hostile, and the operator is unknown.

## Reason for review

On 23 January, an engineer carrying out the monthly review of registered applications found the connector, which did not match any approved integration, and escalated it to the head of IT security.

## Event timeline

- At 2026-01-08 19:40 UTC, unapproved browser extension installed on the cloud administrator's laptop.

- At 2026-01-10 21:14 UTC, identity provider logs a sign-in to the administrator's account from an unfamiliar address using an existing session token, with no interactive authentication. Administrator states she was not signed in at the time. Consistent with replay of a stolen session token.

- At 2026-01-10 21:20 UTC, app registration "Records Backup Connector" created in the tenant. Administrator consent granted for application permissions Mail.Read and Files.Read.All across the organisation. Client secret with a two-year expiry added.

- At 2026-01-10 21:26 UTC, second client secret added to the existing app registration for the reporting integration. Secret is never used.

- At 2026-01-11 02:05 UTC, first token request using the connector's client credentials. Graph API activity shows three agent sessions, each with a distinct target set.

- Between 2026-01-11 and 2026-01-22, session one reads mailboxes of nine staff: the director of health protection, two communicable disease consultants, the chief medical officer's office manager and five communications staff. Session two enumerates and downloads files from the health protection document library. Session three resolves and downloads files linked from emails. Totals: 4,860 messages opened and 1,227 files downloaded, including outbreak management plans, pandemic exercise reports, partner contact lists and hepatitis A situation reports with case names.

- At 2026-01-23 11:30 UTC, monthly app-registration review flags the connector as unapproved.

- At 2026-01-23 14:10 UTC, connector disabled and its secret deleted. Administrator's refresh tokens revoked and extension removed.

- At 2026-01-24 16:00 UTC, manual tenant review finds the unused secret on the reporting integration and deletes it. Audit logs show no modification or deletion of data.

## Notes

Organisation H does not know where the downloaded material went or how it is intended to be used. No ransom demand or publication has occurred.

It is unclear whether other persistence mechanisms remain. The second secret was found only through a manual review, and the tenant's change history is retained for 30 days. Organisation H cannot rule out changes made before that period if the administrator's session had been compromised earlier.

The pandemic exercise reports include assessments of weaknesses in regional response capacity. Organisation H has not yet assessed whether their disclosure creates a risk for future emergency response.

The case names in the hepatitis A situation reports relate to 37 people. Organisation H has not yet decided whether to notify them.
