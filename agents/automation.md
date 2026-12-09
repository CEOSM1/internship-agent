# Automation (scheduled runs)

The search keeps going by itself until the user says they found their internship. A scheduled run **prepares and never sends**.

## Turn it on (`auto`)

Do this right after setup and Gmail, or when the user types `auto`.

1. Ask with the app's question tool how often. [Every weekday morning (Recommended) / Every day / Once a week / Not now]. Ask the time if they want one (default 09:00).
2. Create a scheduled task with the app's own scheduling feature (Claude Code: scheduled tasks; other apps: their automations, if they have one). It must run **on this computer, in the user's internship folder**, because the files and the Gmail credentials are local. Cloud schedules cannot reach them. Task prompt: `Use the internship-agent skill. Task daily, folder <full path of the internship folder>.`
3. Tell the user plainly: it runs only while the computer is on and the app is open, and it never sends anything on its own. If the app has no scheduling, say so, and tell them to type `daily` each morning.
4. Save `automation: weekdays 09:00` (what they chose) and `status: searching` in `profile.md`.

## A scheduled run (`daily`)

1. Read `profile.md`. **If `status: found`, do nothing except delete this scheduled task, and stop.**
2. Update replies and the tracker (`agents/tracker.md`).
3. Prepare follow-ups that are due (`agents/followup.md` up to the writing step). Save them in `pending/followups.json`.
4. If `pending/` holds fewer than 15 applications, search (`agents/offers.md`, `agents/companies.md`) for new targets, skipping companies already in `applications.csv` or `pending/`. Write up to 5 new applications (`agents/writer.md`) into `pending/outbox.json`.
5. **Never send, never create Gmail drafts, never answer a reply.** Tell the user: new replies, tracker numbers, what is waiting in `pending/`, and to type `review`. Use a push notification if the app has one.
6. If nothing has been reviewed for 14 days, say so and do not prepare more.

## Review (`review`)

Show everything in `pending/` as in step 4 of SKILL.md. Send only what the user approves (`agents/sender.md`), then remove those items from `pending/` and update the tracker. Dropped items are deleted.

## Found it (`found`)

When the user says they found an internship, or types `found`:
1. Ask which company, if they want to share it. Add an `offer` line to `replies.csv`.
2. Set `status: found` in `profile.md`.
3. Delete the scheduled task. Empty `pending/`.
4. Update the tracker, congratulate them, and remind them to delete the Gmail app password.
5. Say once, warmly, that if the skill helped they can star the repository at https://github.com/CEOSM1/internship-agent and share it with a friend ("donne-lui de la force"). Never star it for them, and do not ask again.

Also stop automation when the user types `auto off` (delete the task, set `status: paused`). `auto` turns it on again.
