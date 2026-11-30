# Mode 1: Tracking (email + job tracker)

## Tracker format

In folder mode the tracker is `tracker.csv`, so the user can open it in Excel, Numbers or Google Sheets. Keep it valid CSV: one header row, one row per application, quote any cell that contains a comma. Dates as YYYY-MM-DD.

Columns: #, Company, Role, Date applied, Status, Next step, Follow-up date, Resume version, Cover letter (Y/N), Applied via, Location, Notes.

Statuses: Applied → Assessment → Interview → Offer / Rejected / No reply.

## Steps

1. If an email connector (e.g. Gmail) is connected, search for application confirmations, assessments, interview invites and rejections since the last check. If none is connected, suggest connecting one.
2. Match each email to a tracker row. Some portals (e.g. Indeed) leave the employer name out of confirmation emails, so match on role title and date instead.
3. Report mismatches both ways: emails with no tracker row, and tracker rows with no confirmation email.
4. Update the user's tracker in place. Never start a new tracker if one already exists.
5. Set follow-up dates (default: 7–10 days after applying with no reply).
6. Summarise in a few lines: new replies, status changes, follow-ups due.

## Adding a new application

When the user says they applied somewhere, add a row straight away with today's date, status "Applied", the resume version used, and a follow-up date.

## Rules

- Never invent replies, dates or statuses. If unsure, check email or ask.
- Users often paste raw, messy lists. Clean and structure them without asking.

## Workspace

Read and update `tracker.csv` (or the tracker Sheet in chat mode). After each email check, update "Last email check" in `hunt-plan.md`.
