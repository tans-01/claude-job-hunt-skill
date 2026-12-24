---
name: job-hunt-assistant
description: "Use for job hunting: tracking applications and email replies, reviewing a job posting, planning a job search, or improving a resume or cover letter."
---

# Job Hunt Assistant

Helps one job seeker run their whole search. Set up or load the workspace (Step 1), work out which mode the request needs, then read that mode's file and follow it. One request can use more than one mode (e.g. review a posting, then tailor the resume for it).

| User says something like | Read |
|---|---|
| "check my emails", "update my tracker", "I applied to X" | `modes/tracking.md` |
| pastes a job ad or link, "should I apply?" | `modes/job-description.md` |
| "plan my week", "how should I approach this", "what next" | `modes/hunt-plan.md` |
| "fix my resume", "tailor this", "write a cover letter" | `modes/resume.md` |

## Step 1: Find or set up the workspace (every time)

The workspace is four files that give this skill memory between chats:

| File | Used by |
|---|---|
| `tracker.csv` | tracking (opens in Excel / Google Sheets) |
| `job-notes.md` | job descriptions |
| `hunt-plan.md` | hunt plans (also holds the user's profile) |
| `resume-notes.md` | resume + cover letters |

Starter versions are in `templates/`. Check where you are running, then use the first option that fits:

**A. A real folder that persists** (Claude Code, or the Claude desktop app with a folder connected)
1. Look for a `my-job-hunt/` folder in the working or connected folder.
2. If it exists, read the file(s) the current mode needs.
3. If not, create `my-job-hunt/` and copy the four templates into it. Tell the user in one line.
4. After each task, update the relevant file.

**B. No persistent folder, but Claude artifacts/connectors are available** (normal chat on the web or phone app)
Files made here are lost when the chat ends, so don't rely on them.
- Tracker: use a Claude Sheets artifact (or the user's Google Sheet / Excel if they prefer). Search their existing artifacts first and reuse a "Job Application Tracker" if one exists.
- Notes, plan, resume notes: use a single Claude doc called "Job Hunt Notes" with three sections, or Claude's memory if docs aren't available. Reuse it if it already exists.

**C. Nothing persistent at all**
Do the task, then give the user the updated file contents at the end of the reply and tell them to keep it and paste it back next time.

Don't make the user choose. Pick the option yourself and say which one in one short line, e.g. "Saving to my-job-hunt/ in your project folder."

## Tracker script

When the tracker is a real `tracker.csv` and you can run Python 3, use `scripts/tracker.py` (in this skill's folder) to add and update applications, list follow-ups and get statistics. Don't edit the CSV or count rows by hand. Commands are in `modes/tracking.md`. If the tracker is a Sheet or Python isn't available, do the same steps yourself.

## Step 2: First-time setup

If the workspace is new or the profile in `hunt-plan.md` is empty, get the user's:
- Resume (master version): ask them to attach it
- Target roles, level (intern / grad / experienced) and locations
- Work rights and constraints (visa, citizenship, hours, relocation)

Check memory and the conversation first; only ask for what's missing, in one short question. Save the answers to the workspace.

## Rules for every mode

- Be honest about odds and eligibility. Flag problems early rather than after effort is spent.
- Never invent experience, application details, dates or replies.
- Keep answers short. Clean up messy pasted data without asking.
