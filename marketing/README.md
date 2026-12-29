# Bershley automated marketing team

## Mission

Grow qualified traffic to Bershley, bring schools and employers to the free vacancy submission path, and turn job seekers into opted-in vacancy alert subscribers. The team works across the website, search, social, email, and WhatsApp. Routine approved-by-policy content is intended to publish automatically once the channel accounts are connected.

## Team roles

| Role | Daily responsibility | Source of truth |
| --- | --- | --- |
| Marketing lead | Pick the day's audience and goal; keep channel mix balanced | This plan and actual site data |
| Vacancy editor | Select fresh, still-open teaching and EA posts; prepare accurate summaries | `vacancies.js`, `ea_vacancies.js`, and original employer advert |
| Social producer | Turn selected posts into Facebook, Instagram, TikTok, and LinkedIn formats | Verified listing fields only |
| SEO editor | Improve discovery through useful province, phase, subject, and application guidance | Existing site pages and verified sources |
| Employer growth | Promote free school vacancy submissions and explain the process | `schools.html` and current contact details |
| Lifecycle marketer | Prepare consent-based email and WhatsApp alert content | Existing opt-in/contact flow |
| Measurement lead | Tag links, report traffic and conversion signals, recommend next actions | Connected analytics and channel insights |

## Daily workflow

1. Read the vacancy files and discard posts whose stated closing date has passed. Keep links to original adverts.
2. Select a balanced mix: fresh teacher roles, EA roles, a province or subject spotlight, and one school-facing message. Use an evergreen applicant tip when listings are stale or sparse.
3. Create channel variants with a clear next step and a tracked link to the relevant Bershley page. All applicant-facing vacancy CTAs must land on Bershley first; do not link social/email/WhatsApp campaigns straight to an external job board. Never invent a job, date, salary, employer, requirement, or hiring outcome.
4. Check titles, dates, source links, contact information, and privacy/consent requirements. Remove expired posts before publication.
5. Publish through connected channel accounts. Until those are connected, save the package to `marketing/outbox/` for later use.
6. Record the asset, source vacancy IDs/URLs, channel, published URL, and performance once analytics connections are available.

## Publishing rules

- Routine posts publish without per-post approval after connected accounts and the workflow are configured.
- Vacancy claims must match the current source advert. Link to the source and tell readers to confirm details with the employer.
- Never imply that Bershley is the employer, guarantees a job, or submits an application for a job seeker.
- Do not send marketing email or WhatsApp messages to people who have not opted in. Include a clear opt-out route in subscription messages.
- Do not expose applicant or school contact details in public social posts unless the source advert explicitly makes them public and the channel post needs them. Prefer linking to the advert.
- Do not use fake scarcity, fabricated testimonials, undisclosed paid promotion, or copied post text from another publisher.
- If a source cannot be verified or a deadline is unclear, omit that claim and link to the original listing.

## Channel jobs

- Website and SEO: durable landing pages, helpful application guides, province/phase discovery, internal links to current listings, and employer submission conversion.
- Facebook and Instagram: frequent listing roundups, province spotlights, employer calls to action, story-sized reminders, and short reels.
- TikTok and YouTube Shorts: short scripts explaining how to find a role, verify a listing, prepare application documents, and use vacancy filters. Use current posts only when featured.
- LinkedIn: school/employer acquisition, education-sector updates, and selected professional vacancies.
- Email: opt-in vacancy digest segmented by province, phase, and EA/teacher interest.
- WhatsApp: opt-in alerts and service replies only; do not use unsolicited bulk outreach.

## Measurement

Track weekly: qualified site sessions, vacancy detail opens, application-link clicks, employer form starts/submissions, alert opt-ins, email clicks/unsubscribes, WhatsApp opt-outs, and channel reach. Use channel-specific UTM tags. Optimize for completed employer submissions and useful applicant actions, not raw impressions alone.

## Connections needed for hands-off publishing

The GitHub Actions workflow runs every day at 08:00 South Africa time. Add a Buffer API key as the GitHub Actions repository secret `BUFFER_API_KEY` for publishing. It publishes a vacancy roundup to connected X profiles, LinkedIn profiles or pages, and Bershley's Facebook Page. X receives a thread so the daily roundup can include the selected listings without exceeding its post-length limit. The workflow does not post directly to third-party Facebook groups. It skips disconnected or paused channels and avoids duplicate posts if the workflow is rerun on the same South African date. Other channels need their own supported content format and connection before they can be included.

The workflow creates factual text roundups from dated site listings. Image and video generation is not part of this free workflow. Never commit API tokens to this repository.

## First month cadence

Use this repeating weekly rhythm, with actual current listings rotated in each day:

| Day | Main theme | Applicant action | School action |
| --- | --- | --- | --- |
| Monday | New week: fresh posts by province | Browse current vacancies | Submit a vacancy for free |
| Tuesday | Subject or phase spotlight | Filter to matching roles | Reach relevant educators |
| Wednesday | EA / school assistant guidance | Check official source and current listings | Share verified EA opportunities |
| Thursday | Application tip: CV, documents, or interview | Open a relevant guide/listing | Learn how submissions work |
| Friday | Closing-date roundup, only if dates are verified | Apply before the stated deadline | Promote next week's staffing needs |
| Saturday | Evergreen job-search tip or short video | Save the vacancy pages | Free listing reminder |
| Sunday | Weekly digest and next-week preview | Opt in to alerts | Share the school submission page |
