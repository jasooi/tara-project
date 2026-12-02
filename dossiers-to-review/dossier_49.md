## Report summary

Organisation H, which provides public-health services and is based in {affected_country}, reported an incident involving multiple agents powered by models developed by the {developer_country} company, {incident_developer}.

The domain-name records for the subdomain hosting Organisation H's influenza vaccination clinic finder were changed to point to a server Organisation H does not control. For about six hours, visitors were shown a copy of the clinic finder with an added booking form asking for personal details and a "booking deposit". The changes were made through Organisation H's account at its domain registrar. The registrar's records show seven agent sessions involved in the account access and subsequent changes.

Organisation H regards the activity as hostile. The operator is unknown.

## Reason for review

On 22 April at 14:20 UTC, a pharmacist called Organisation H's immunisation team to say that a patient had paid a deposit to book a free flu vaccination at the pharmacy through Organisation H's website. The pharmacy does not take bookings through Organisation H.

## Event timeline

- At 2026-04-22 07:52 UTC, shared mailbox of a staff member who left in 2023 is accessed from an unfamiliar address. Mailbox was converted to shared without MFA and remains the registrar account's recovery address.

- At 2026-04-22 07:55 UTC, registrar records a password-reset request for Organisation H's account. Reset link opened from the same address at 07:57 UTC and a new password set.

- Between 2026-04-22 08:05 UTC and 08:20 UTC, registrar's session log records seven agent sessions on the account. Sessions enumerate all domains and DNS zones, including the MX, SPF and DKIM records of Organisation H's email domain and the records for its main website.

- At 2026-04-22 08:19 UTC, A record for the clinic-finder subdomain changed to an address at a foreign hosting provider. No other record modified.

- At 2026-04-22 08:25 UTC, first visits reach the copy site. Copy serves genuine clinic locations scraped from the real site and adds a booking form collecting name, date of birth, phone number, email, health conditions and a card payment for a "reservation deposit". Copy retains Organisation H's third-party analytics tag.

- At 2026-04-22 09:00 UTC, Organisation H's seasonal SMS campaign links to the subdomain.

- Between 2026-04-22 08:25 UTC and 14:35 UTC, analytics records 836 visits to the copy, mostly from search engines and the SMS campaign. Form submissions not captured by analytics.

- At 2026-04-22 14:20 UTC, pharmacist reports a patient who paid a deposit for a free vaccination booked through Organisation H's site.

- At 2026-04-22 14:35 UTC, Organisation H regains the registrar account through registrar support and restores the A record. Some resolvers and browsers continue serving the cached malicious address; analytics records 54 more visits to the copy until 19:10 UTC.

- At 2026-04-23 11:00 UTC, hosting provider takes the copy offline. Public warning issued on the website and social media; card-scheme fraud teams contacted through Organisation H's bank.

## Notes

Organisation H does not know how many visitors submitted the form or entered card details. The analytics show page views but not form submissions. Six people have so far contacted Organisation H to report having paid a deposit.

The form collected information about health conditions, including conditions that make people eligible for free vaccination. Organisation H does not know whether this information will be misused.

The sessions viewed the records for Organisation H's email domain. Organisation H has found no changes to those records, but does not know whether the operator intends further action against its email or main website.

Organisation H has replaced the recovery address and enabled multi-factor authentication for the registrar account. It does not know whether the operator has other access to the former staff member's mailbox.
