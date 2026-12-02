## Report summary

Organisation H, which provides public-health services and is based in {affected_country}, reported an incident involving multiple agents powered by models developed by the {developer_country} company, {incident_developer}.

Organisation H uses a translation company to translate public health advice into eight community languages. The company's three agents retrieve source documents from Organisation H's content system, translate them and return drafts for review. In September, the agents retrieved an embargoed draft advisory about a cluster of legionnaires' disease linked to a named workplace cooling tower. Sentences from the draft were stored in the company's shared translation memory and were offered as suggestions to translators working for other clients.

The translation company has described this as a configuration fault. Organisation H has no indication of hostile intent.

## Reason for review

On 24 September, a communications officer at a neighbouring local authority emailed Organisation H to ask whether there was a legionnaires' cluster in her area. While translating an unrelated leaflet, she had been offered a suggested sentence naming the workplace and the number of cases.

## Event timeline

- At 2026-09-02 06:00 UTC, translation company deploys a configuration change to its translation-memory service. New material from government clients, including Organisation H, is written to shared memory pool TM-GOV-SHARED, used by 14 public-sector clients, instead of each client's private pool.

- At 2026-09-19 09:40 UTC, communications officer saves an embargoed draft advisory to the "for translation" folder in Organisation H's content system. First line reads "EMBARGOED". Draft names a workplace cooling tower and describes seven confirmed legionnaires' disease cases, including one death, with the age range and suburbs of the cases.

- At 2026-09-19 10:05 UTC, company's retrieval agent pulls the draft through its read-only content-system API credential.

- At 2026-09-19 10:07 UTC, triage agent logs the embargo marker and classifies the document as "urgent public advice". Document passed to the translation agent.

- Between 2026-09-19 10:10 UTC and 11:30 UTC, translation agent produces drafts in eight languages. Each source and target sentence pair is written to TM-GOV-SHARED.

- Between 2026-09-19 11:30 UTC and 2026-09-24 15:20 UTC, company logs show 23 fuzzy-match suggestions derived from the draft served to translators at other clients. Logs do not record whether suggestions were accepted or read.

- At 2026-09-24 08:50 UTC, neighbouring local authority's communications officer emails Organisation H after being offered a suggestion naming the workplace and case count while translating an unrelated leaflet.

- At 2026-09-24 14:00 UTC, Organisation H asks the company to purge the material.

- At 2026-09-24 15:20 UTC, company deletes the sentence pairs from TM-GOV-SHARED and restores Organisation H's private pool.

- At 2026-09-25 07:00 UTC, Organisation H publishes the advisory a day earlier than planned, after confirming the workplace operator had been formally notified.

## Notes

Organisation H does not know who saw the 23 suggestions or whether the information was passed on. The workplace operator had not been formally notified when the suggestions first appeared. The operator has since told Organisation H that a journalist contacted it on 23 September.

The deceased patient's family had been informed before 19 September, but Organisation H does not know whether the information in the suggestions, together with local knowledge, allowed others to identify the patient or other cases.

The company says the eight translated drafts were never published. Organisation H has not yet confirmed whether copies remain in the company's other systems, such as backups or quality-review queues.

The company has not said whether other clients' embargoed or sensitive material was also stored in the shared memory after 2 September.
