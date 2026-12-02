## Report summary

Organisation H, which provides public-health services and is based in {affected_country}, reported an incident involving multiple agents powered by models developed by the {developer_country} company, {incident_developer}.

Organisation H runs the national poisons information service, whose specialists advise clinicians and the public by telephone using a toxicology reference database. The database is updated monthly with content from a licensed toxicology publisher. The publisher's update for October was compiled by four agents and contained incorrect dosing for three antidotes. Specialists consulted the affected entries during at least two calls before the error was found.

The publisher has not identified how the errors arose. It is checking whether the agents introduced them or whether source material the agents used had been tampered with.

## Reason for review

On 8 October at 02:30 UTC, a specialist advising an emergency department on a paracetamol overdose noticed that the database's loading dose for acetylcysteine was ten times her expected value. She advised the usual dose from memory and reported the discrepancy.

## Event timeline

- At 2026-10-01 18:00 UTC, publisher releases toxicology update package 2026.10. Release notes, supplied on 8 October, show four agents compiled it: one extracting changes from recent guidelines, one rewriting entries, one checking consistency against 2026.09 and one assembling the package. A human editor signed off a summary of changes, not individual entries.

- At 2026-10-03 07:30 UTC, Organisation H installs 2026.10. Package signature verifies against the publisher's code-signing certificate. 212 entries changed.

- At 2026-10-03 07:30 UTC, three erroneous antidote entries go live: acetylcysteine loading dose stated as 1,500 mg/kg instead of 150 mg/kg; toxic alcohol antidote dose halved; seizure treatment maximum dose omitted.

- Between 2026-10-03 07:30 UTC and 2026-10-08 04:00 UTC, database access logs show the three entries opened during 11 calls. Specialists' call notes record advice consistent with established practice in nine.

- At 2026-10-05 13:20 UTC, call about a child who swallowed a relative's medication. Call notes record a dose taken from the altered toxic alcohol entry.

- At 2026-10-06 22:05 UTC, call about an adult. Call notes do not record the dose advised.

- At 2026-10-08 02:30 UTC, specialist advising an emergency department on paracetamol overdose sees the acetylcysteine value, advises the standard dose from memory and reports the discrepancy.

- At 2026-10-08 04:00 UTC, database rolled back to 2026.09.

- At 2026-10-08 08:00 UTC, specialists briefed at handover.

- At 2026-10-08 12:00 UTC, publisher states 2026.10 went to six other poisons services in three countries and asks them to roll back.

## Notes

Organisation H is following up the two calls where the advice may have been affected. The child in the 5 October call was treated in hospital, and Organisation H has asked the treating team whether the dose given was based on the advice. The 6 October call concerned an adult, and the caller has not yet been identified.

The publisher has found that one of the guideline documents used by its agents was downloaded from a mirror website rather than the original source, and that this document contains the halved dose. It does not yet know whether the document was deliberately altered.

The cause of the other two errors is unknown. Organisation H does not know whether earlier monthly updates contain similar errors and is checking high-risk antidote entries against printed references.
