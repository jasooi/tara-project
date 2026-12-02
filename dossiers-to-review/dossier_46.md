## Report summary

Organisation H, which provides public-health services and is based in {affected_country}, reported an incident involving multiple agents powered by models developed by the {developer_country} company, {incident_developer}.

Members of the public who had recently been in contact with Organisation H's vaccine injury support line have reported receiving calls from voices claiming to be Organisation H staff. The callers referred to each person's recent contact with the support line and offered "compensation payments", asking for bank or card details. Telephone recordings shared by two recipients indicate that the calls were made by voice agents, with at least three distinct voices. Organisation H does not make such calls or payments.

Organisation H has not established how the callers knew who had contacted the support line. It regards the calls as fraud by an unknown party.

## Reason for review

On 14 May, a woman telephoned the support line to ask when her compensation payment would arrive, saying she had given her card details to "Organisation H" two days earlier. The call handler escalated the call to the support line manager.

## Event timeline

- Between 2026-03-15 and 2026-04-30, the nine people later targeted contact the vaccine injury support line: five through the web enquiry form, four by telephone only. Web form submissions are processed by a third-party form service and pushed to the case-management system by webhook.

- At 2026-04-11 14:30 UTC, according to the form service provider's later report, an administrator account on its platform is accessed by an unknown party.

- At 2026-05-08 01:20 UTC, first reported outbound call to a former support-line caller from a mobile number presenting as "Organisation H Support". Caller references the vaccine received and symptoms previously described, and offers a "compensation payment" requiring bank or card details.

- Between 2026-05-08 and 2026-05-20, nine people report similar calls. Two recipients supply recordings. Voice analysis of the recordings identifies three distinct synthetic voices. In one call, the first voice transfers to a second presenting as a "payments officer". Three recipients give card details; one reports unauthorised transactions of about 2,400 in local currency.

- At 2026-05-14 02:10 UTC, a recipient calls the support line asking when her payment will arrive. Call escalated to the support line manager.

- At 2026-05-15 06:00 UTC, case-management audit log review complete: no anomalous access to support-line records. 14 staff hold access.

- At 2026-05-16 03:00 UTC, warning SMS sent to all 1,860 people who contacted the support line in the previous six months. Police and the national fraud reporting service notified.

- At 2026-05-18 08:00 UTC, form service provider notifies Organisation H of the April administrator-account compromise and states it is assessing which customers' submissions were exposed.

## Notes

Organisation H does not know whether the callers obtained details through the form service, from Organisation H's own systems or by another route. Four of the nine recipients contacted the support line only by telephone, not through the web form, which suggests the form service may not be the only source.

It is unclear how many people have received calls but not reported them.

The people targeted had all described health problems they attribute to vaccination. Some are in financial difficulty or poor health. Organisation H is concerned that further calls could cause financial and emotional harm and could undermine trust in the support line.
