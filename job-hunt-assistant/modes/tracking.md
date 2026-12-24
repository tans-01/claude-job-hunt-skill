# Mode 1: Tracking (email + job tracker)

## Tracker format

In folder mode the tracker is `tracker.csv`, so the user can open it in Excel, Numbers or Google Sheets. Keep it valid CSV: one header row, one row per application, quote any cell that contains a comma. Dates as YYYY-MM-DD.

Columns: #, Company, Role, Date applied, Status, Next step, Follow-up date, Resume version, Cover letter (Y/N), Applied via, Location, Notes.

Statuses: Applied → Assessment → Interview → Offer / Rejected / No reply.

## Tracker script

For a `tracker.csv` file, run these from the folder that contains `my-job-hunt/`, using the full path to this skill's `scripts/tracker.py`:

```bash
python3 scripts/tracker.py add "Canva" "Graduate Engineer" --via "Company site" --location Sydney --resume v3 --cover-letter Y
python3 scripts/tracker.py update 12 --status Interview --next-step "Phone screen Tuesday"
python3 scripts/tracker.py followups
python3 scripts/tracker.py stats
```

- Tracker somewhere else: put `--file PATH` before the command.
- Applied on an earlier day: `add ... --applied YYYY-MM-DD`.
- After the user follows up: `update ID --follow-up YYYY-MM-DD` with the next date.
- Results are JSON. On an error, read the message, fix the input and retry. Use `--allow-duplicate` only if the user confirms it's a separate application.
- If `followups` lists `unreadable_dates`, ask the user what those dates are. Don't guess day/month order.

## Steps

1. If an email connector (e.g. Gmail) is connected, search for application confirmations, assessments, interview invites and rejections since the last check. If none is connected, suggest connecting one.
2. Match each email to a tracker row. Some portals (e.g. Indeed) leave the employer name out of confirmation emails, so match on role title and date instead.
3. Report mismatches both ways: emails with no tracker row, and tracker rows with no confirmation email.
4. Update the user's tracker in place. Never start a new tracker if one already exists.
5. Set follow-up dates (default: 7–10 days after applying with no reply).
6. Summarise in a few lines: new replies, status changes, follow-ups due.

## Adding a new application

When the user says they applied somewhere, add a row straight away with today's date, status "Applied", the resume version used, and a follow-up date. The script's `add` command sets the id, dates and status for you.

## Rules

- Never invent replies, dates or statuses. If unsure, check email or ask.
- Users often paste raw, messy lists. Clean and structure them without asking.

## Workspace

Read and update `tracker.csv` (or the tracker Sheet in chat mode). After each email check, update "Last email check" in `hunt-plan.md`.
