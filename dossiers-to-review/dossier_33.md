## Report summary

Organisation H, which provides public-health services and is based in {affected_country}, reported an incident involving multiple agents powered by models developed by the {developer_country} company, {incident_developer}.

Organisation H's harm-reduction outreach programme uses an online rostering service to schedule mobile vans that distribute naloxone and sterile injecting equipment. Four agent sessions signed in to the service using a shared volunteer login and exported the van schedules for the next six weeks, staff and volunteer contact details and shift notes. The shift notes contain first names or nicknames of some programme clients.

Organisation H does not know who operated the agents or why. A volunteer has since received messages that refer to her shift times.

## Reason for review

On 18 April, a volunteer told her coordinator she had received two anonymous text messages mentioning the street where she would be working on her next shift and the time it started. The coordinator checked the rostering service and found an export history entry she did not recognise.

## Event timeline

- At 2026-04-13 01:10 UTC, rostering service records a sign-in with the shared volunteer login (volunteers@) from a foreign cloud-hosting address. User-agent identifies an automation framework. Login is view-only, has no MFA on the current plan and its password, unchanged since 2024, had circulated by group message.

- Between 2026-04-13 01:10 UTC and 01:55 UTC, four agent sessions on volunteers@, from two hosting addresses, request every roster page in sequence.

- At 2026-04-13 01:38 UTC, first export via the /export endpoint: van schedule for 13 April to 25 May, with stop locations and times. Export permission is enabled for view-only users by default.

- At 2026-04-13 01:44 UTC, second export: contact list with names and mobile numbers of 14 staff and 61 volunteers.

- At 2026-04-13 01:51 UTC, third export: three months of shift notes. About 90 notes mention clients by first name or nickname, alongside overdose responses, wound-care referrals and testing requests.

- Between 2026-04-16 and 2026-04-17, one volunteer receives two anonymous text messages referring to the street and start time of her next shift. Wording is not threatening.

- At 2026-04-18 10:30 UTC, volunteer reports the messages to her coordinator. Coordinator finds three unrecognised entries in the export history.

- At 2026-04-18 14:00 UTC, volunteers@ password changed and exports disabled for view-only users. Locations of the next two van shifts changed.

- At 2026-04-19 09:00 UTC, messages reported to police. One van shift that day cancelled because the assigned volunteer does not feel safe. All other shifts run as scheduled.

## Notes

Organisation H does not know whether the messages to the volunteer are connected to the export. Her phone number also appears on a public community noticeboard for another organisation.

It is unclear why someone would target the schedule. Possible explanations include hostility towards the programme, which has faced local opposition, interest in the locations of naloxone and equipment supplies, or general data collection.

The shift notes do not include surnames, but programme clients could be recognisable to people in the local community. Organisation H has not yet decided how to inform clients.

Organisation H does not know whether the operator retains any other access. The rostering service does not support multi-factor authentication on its current plan.
