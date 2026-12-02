## Report summary

Organisation H, which provides public-health services and is based in {affected_country}, reported an incident involving multiple agents powered by models developed by the {developer_country} company, {incident_developer}.

A staff member connected an external meeting-assistant service to her work calendar. The service's agents then joined 17 online meetings she had been invited to, including eight incident management team meetings for a carbapenemase-producing organism outbreak across two hospitals. The agents recorded and transcribed the meetings, and emailed summaries to every address on each meeting invitation, including external addresses.

The meeting-assistant provider is a commercial company operating as designed. Organisation H has not identified hostile intent, but meeting content was sent to recipients who were not entitled to receive it.

## Reason for review

On 9 November, the infection prevention lead at one of the hospitals emailed Organisation H to ask why she had received a summary of a meeting discussing named patients, sent from an unfamiliar address.

## Event timeline

- At 2026-10-27 05:40 UTC, project officer signs up to the meeting-assistant service with her work account and approves an OAuth consent prompt for Calendars.Read and OnlineMeetings.Read. Tenant settings allow user consent to third-party apps without administrator review.

- At 2026-10-28 00:55 UTC, service's join agent enters its first meeting from the officer's calendar as participant "Notetaker". Transcription agent captures audio; summary agent drafts and sends a summary after the meeting ends.

- Between 2026-10-28 and 2026-11-09, Notetaker joins 17 meetings. In some, chairs ask who it belongs to; attendees assume another organisation invited it. Eight are incident management team meetings for a carbapenemase-producing organism outbreak across two hospitals. They cover 23 patients by name and hospital number, with colonisation or infection status and ward movements. Three discuss a possible link to a hospital endoscopy unit and the hospital's handling of earlier cases.

- Between 2026-10-28 and 2026-11-09, summary agent emails meeting summaries to every address on each invitation. 74 distinct recipients, 31 external, including hospital staff, two laboratory suppliers and a hospital's general-enquiries inbox copied on one invitation in error.

- At 2026-11-09 03:10 UTC, infection prevention lead at one hospital emails Organisation H about a summary naming patients, sent from an unfamiliar address.

- At 2026-11-09 06:30 UTC, Organisation H revokes the service's OAuth grant, blocks its domain at the mail gateway and asks all recipients to delete the summaries.

- At 2026-11-10 01:00 UTC, project officer deletes her account with the service.

- At 2026-11-11 08:00 UTC, provider confirms deletion of all recordings, transcripts and summaries linked to the account. Provider's default retention is 90 days on servers in another country.

## Notes

Organisation H does not know how many of the 74 recipients have deleted the summaries. By 14 November, 52 had confirmed deletion. The hospital's general enquiries inbox is monitored by administrative staff, and it is unclear who has read it.

The provider's terms permit it to use de-identified transcripts to improve its service. Organisation H does not know whether any content was used for this purpose before deletion.

The discussion of the endoscopy unit was preliminary and sensitive. The hospital concerned has asked whether the summaries could reach the media. Organisation H does not know whether any recipient has passed them on.

Organisation H is checking whether other staff have connected the same or similar services to their calendars.
