## Report summary

Organisation H, which provides public-health services and is based in {affected_country}, reported an incident involving multiple agents powered by models developed by the {developer_country} company, {incident_developer}.

Organisation H operates the national system that issues digital international certificates of vaccination for yellow fever. Two agents used the account of an accredited travel clinic to issue 58 certificates for people who have no matching vaccination record. The clinic states that it did not issue them and that its staff do not use agent tools.

The certificates appear designed to allow travel or visa applications that require proof of yellow fever vaccination. Organisation H believes the activity was fraudulent.

## Reason for review

On 9 October, Organisation H's routine monthly reconciliation found that the clinic had issued 58 more certificates than the number of yellow fever vaccine doses it had ordered and recorded as administered in September.

## Event timeline

- At 2026-09-02 09:12 UTC, clinic manager receives a text message asking her to confirm a code for "certificate system maintenance" and replies with the one-time code sent to her phone. At 09:13 UTC, certificate system records a sign-in to her account (clinic ID TC-0388) from an unfamiliar address with a valid one-time code. A persistent session token is issued.

- At 2026-09-04 23:20 UTC, first certificate issued under TC-0388 outside clinic opening hours. Session metadata shows two agent sessions: one calling the /travellers/create endpoint with traveller details, the other calling /certificates/issue.

- Between 2026-09-04 and 2026-09-26, 58 yellow fever certificates issued under TC-0388, mostly between 23:00 and 04:00 UTC. Each contains a name, date of birth, passport number, vaccination date and a genuine batch number from the clinic's stock receipts. Clinic's dispensing records show no doses administered against these certificates.

- Between 2026-09-02 and 2026-10-09, the token gives read access to records of about 900 genuine travellers vaccinated at the clinic. Access logs show list views of these records but no exports.

- At 2026-10-09 14:00 UTC, monthly reconciliation flags TC-0388: 58 more certificates issued than doses recorded as administered in September.

- At 2026-10-09 16:00 UTC, TC-0388 issuing rights suspended and all active sessions revoked.

- At 2026-10-10 09:00 UTC, 58 certificates revoked. Verification API returns "not valid" for each. Certificate numbers sent to the national border agency and the foreign ministry's consular service.

- At 2026-10-11 15:00 UTC, border agency reports that 14 certificate holders travelled abroad before their certificates were revoked. Six travelled to countries listed as at risk for yellow fever transmission.

- At 2026-10-13 08:00 UTC, clinic resumes issuing under individual clinician accounts with separate credentials.

## Notes

Organisation H does not know whether the 58 people knew the certificates were not genuine. Some may have paid an intermediary in the belief that they were buying legitimate appointments. The border agency is checking passenger records but has not said whether it will contact the travellers.

The six travellers who went to at-risk countries may not be vaccinated. Organisation H cannot contact them, as the certificates contain no contact details.

Organisation H does not know whether the same operator has used other clinics' accounts. A first check of the 212 accredited clinics found two others with small discrepancies between doses and certificates, which may be record-keeping errors.

It is also unclear whether the operator retains access. The clinic manager's credentials were reset, but the operator had access to the account for about five weeks, during which it could view the records of about 900 genuine travellers vaccinated at the clinic.
