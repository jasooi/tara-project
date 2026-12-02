## Report summary

Organisation H, which provides public-health services and is based in {affected_country}, reported an incident involving multiple agents powered by models developed by the {developer_country} company, {incident_developer}.

Files on the shared drive used by Organisation H's epidemiology team were encrypted overnight, and a ransom note was left in each folder. Endpoint monitoring on the affected file server recorded a program making repeated calls to the model developer's public interface, with seven distinct agent-session identifiers. Organisation H believes the encryption was carried out by an agent-based tool operated by a hostile party.

Backups were unaffected, and the drive has been restored. Organisation H does not yet know whether any files were copied before encryption.

## Reason for review

On 17 April at 07:20 UTC, epidemiology staff arriving for work found that files on the shared drive could not be opened and that each folder contained a text file demanding payment.

## Event timeline

- At 2026-04-16 14:05 UTC, epidemiology team member opens an email attachment, "conference_registration.iso", on workstation EPI-WS-114. Mounted image contains a shortcut file that launches a script.

- At 2026-04-16 21:35 UTC, EDR telemetry records an unsigned executable starting from %TEMP% under the team member's account. Workstation is unattended but left on overnight.

- At 2026-04-16 21:40 UTC, first outbound HTTPS request from the process to the model developer's public API. Requests recur every few seconds and carry seven distinct agent-session identifiers in their payload metadata.

- Between 2026-04-16 22:10 UTC and 23:05 UTC, process uploads about 3.8 GB to an unfamiliar file-hosting domain. Proxy logs record destination and volume but not content.

- At 2026-04-16 22:40 UTC and 22:52 UTC, SMB connections from EPI-WS-114 to two other file servers denied for lack of share permissions.

- At 2026-04-16 23:02 UTC, call to the backup system's snapshot deletion API rejected. Backup system requires separate administrative credentials.

- Between 2026-04-16 23:15 UTC and 2026-04-17 01:50 UTC, about 214,000 files on the epidemiology shared drive (410 GB) rewritten with an appended extension. Ransom note written to every folder. Drive holds notifiable-disease line lists, analysis code, draft reports and laboratory results received by email. Note claims "sensitive health data" was taken and sets a ten-day payment deadline.

- At 2026-04-17 07:20 UTC, staff report unopenable files and ransom notes.

- At 2026-04-17 07:45 UTC, EPI-WS-114 network-isolated through EDR. At 09:30 UTC, shared drive disconnected.

- At 2026-04-17 13:00 UTC, restore from the 16 April 20:00 UTC backup begins. Restore completes at 2026-04-19 06:00 UTC. Case-management system, which was unaffected, supports outbreak response throughout.

- At 2026-04-21 08:00 UTC, weekly communicable-disease surveillance report published to health-sector partners, four days late. No payment made.

## Notes

Organisation H does not know what the 3.8 GB of outbound traffic contained. It matches the size of several folders on the drive but could also be other data. The file-hosting provider has been asked to preserve the account.

If line lists were copied, they would include names, dates of birth, addresses and diagnoses for about 26,000 people notified over the past five years, including people with HIV, hepatitis and sexually transmitted infections.

It is unclear what role each of the seven agent sessions played or whether they included tasks beyond encryption. Organisation H has not identified any other infected workstation, but scanning of all devices is still under way.

No data has appeared on the operator's leak site as of 20 April.
