# Job Hunt Assistant: a Claude Skill

![Claude Skill](https://img.shields.io/badge/Claude-Skill-D97757?style=for-the-badge&logo=anthropic&logoColor=white)
![Claude Code](https://img.shields.io/badge/Claude%20Code-Supported-black?style=for-the-badge&logo=anthropic&logoColor=white)
![Claude.ai](https://img.shields.io/badge/Claude.ai-Supported-D97757?style=for-the-badge)
![License](https://img.shields.io/github/license/tans-01/claude-job-hunt-skill?style=for-the-badge)
![Last commit](https://img.shields.io/github/last-commit/tans-01/claude-job-hunt-skill?style=for-the-badge)
![Stars](https://img.shields.io/github/stars/tans-01/claude-job-hunt-skill?style=for-the-badge&logo=github)
![Tests](https://github.com/tans-01/claude-job-hunt-skill/actions/workflows/tests.yml/badge.svg)

A [Claude Skill](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview) that turns Claude into a job-hunting assistant. It tracks your applications, reviews job postings, plans your search and improves your resume. It also keeps notes, so it remembers your search from one chat to the next.

![Job Hunt Assistant](banner.png)

https://github.com/user-attachments/assets/71248f0d-0e0e-4ebd-9be2-7ba5d31558f1

*Animated demo with made-up applications. The script output is real, shortened to fit.*

## What it does

| Mode | Ask something like | What you get |
|---|---|---|
| **1. Tracking** | "Check my emails and update my tracker" | Finds confirmations, interview invites and rejections in your email and updates your application tracker |
| **2. Job description** | "Here's a posting, should I apply?" | A short review: fit, must-haves, deal-breakers, red flags, and an apply / skip verdict |
| **3. Hunt plan** | "Plan my job hunt for this week" | Weekly targets, a mix of long shots and realistic roles, follow-ups due |
| **4. Resume & cover letter** | "Tailor my resume for this role" | Proposed edits shown first for your approval, plus cover letters that sound like you |

You don't need to name the skill. Claude loads it automatically when your request is about job hunting.

## How it works

### 1. Claude picks the right mode
A skill is a folder of instructions. Claude always knows the skill exists, but reads the full instructions only when you ask something job-related. Then `SKILL.md` sends it to the one guide it needs in `modes/`, so it doesn't load everything at once.

### 2. It sets up a workspace to remember your search
The first time you use it, Claude asks for your resume, target roles and work rights, then creates four files:

| File | What's in it |
|---|---|
| `tracker.csv` | Every application: company, role, date, status, follow-up date and more. **Opens in Excel or Google Sheets.** |
| `job-notes.md` | Saved reviews of each posting you've looked at |
| `hunt-plan.md` | Your profile, weekly plans and weekly reviews |
| `resume-notes.md` | Claims you've confirmed are true, things never to claim, approved edits, your style rules |

From then on, Claude reads these before each task and updates them after. You never start from scratch.

### 3. Where your workspace is saved depends on where you use Claude
Claude checks this by itself. You don't have to choose.

| Where you use Claude | Where your workspace is saved | Remembered next time? |
|---|---|---|
| **Claude Code** | A `my-job-hunt/` folder in your project | ✅ Yes, the files are on your computer |
| **Claude desktop app** with a folder connected | A `my-job-hunt/` folder in that folder | ✅ Yes, the files are on your computer |
| **Claude website or phone app** | Tracker as a **Claude Sheet**, notes in a **"Job Hunt Notes" doc** | ✅ Yes, saved to your Claude account |
| Somewhere with no storage | Claude gives you the updated contents at the end of the reply | ⚠️ Only if you keep them and paste them back |

**Why the difference?** On the website, files Claude makes in a chat are deleted when that chat ends, so the skill saves to a Sheet and a doc in your account instead. In Claude Code and the desktop app, Claude can write real files to your computer, so it uses a normal folder.

### 4. Exact work is done by code, judgement by Claude
Language models are good at reading a messy email and deciding "this is a rejection from Canva". They are less reliable at counting 90 rows or doing date arithmetic. So the skill splits the work:

| Claude decides | `scripts/tracker.py` guarantees |
|---|---|
| Which application an email is about | Unique ids and no accidental duplicates |
| What the new status should be | Only valid statuses and dates are saved |
| What to do about a low reply rate | Reply rates and overdue follow-ups are calculated, not estimated |

The script needs Python 3.11+ and nothing else. Claude runs it for you, but it also works by itself:

```bash
python3 job-hunt-assistant/scripts/tracker.py --file my-job-hunt/tracker.csv stats
```

It returns JSON that Claude can read, and error messages that say how to fix the problem so Claude can correct itself. It's used when your tracker is a CSV file; with a Claude Sheet, Claude updates the Sheet directly.

## Installation

### Claude website / desktop / phone app
1. Download this repo (green **Code** button → **Download ZIP**) and unzip it.
2. Zip the inner `job-hunt-assistant/` folder (the one containing `SKILL.md`).
3. In Claude, open **Settings**, find the **Skills** section and upload the zip.
4. Make sure the skill is switched on.

For automatic email tracking, also connect **Gmail** in Claude's connectors.

### Claude Code
Copy the skill folder into your skills directory:

```bash
# available in all your projects
cp -r job-hunt-assistant ~/.claude/skills/

# or only in the current project
cp -r job-hunt-assistant .claude/skills/
```

Then start Claude Code in the folder where you want `my-job-hunt/` to be created and ask a job-hunt question.

## Example prompts

```
Here's my resume. Help me set up my job hunt.
```
```
Here's a job posting: [paste]. Should I apply?
```
```
I applied to Atlassian for the Graduate Software Engineer role today.
```
```
Check my Gmail for any replies and update my tracker.
```
```
Tailor my resume for this role. Show me the edits first.
```
```
Write a cover letter for this posting.
```
```
Plan my job hunt for this week.
```

To force it, mention it directly: *"Use the job-hunt-assistant skill to review this posting."*

## Key principles

- **No edits without approval.** Claude lists every resume change before making it.
- **Defensible claims only.** No inflated wording, no made-up skills, no cherry-picked numbers.
- **Short and honest.** Quick verdicts, clear eligibility warnings, realistic odds.
- **Apply directly.** Always checks the company's own careers site for the same role.
- **Your data stays yours.** The skill contains no personal information. Everything about you lives in your own workspace.

## Repository layout

```
claude-job-hunt-skill/
├── README.md
├── LICENSE
├── tests/                       ← pytest tests for the tracker script
└── job-hunt-assistant/          ← the skill (this is the folder you install)
    ├── SKILL.md                 ← main file: sets up workspace, picks the mode
    ├── modes/
    │   ├── tracking.md          ← 1. email + job tracking
    │   ├── job-description.md   ← 2. reading a job posting
    │   ├── hunt-plan.md         ← 3. job hunt plans
    │   └── resume.md            ← 4. resume + cover letters
    ├── scripts/
    │   └── tracker.py           ← adds, updates, follow-ups and stats
    └── templates/               ← starter files copied into your workspace
        ├── tracker.csv
        ├── job-notes.md
        ├── hunt-plan.md
        └── resume-notes.md
```

## Customising

- **Change how a mode works:** edit its file in `modes/` (e.g. cover letter length in `modes/resume.md`).
- **Change tracker columns:** add extra columns to `templates/tracker.csv` and to the list in `modes/tracking.md`. Keep the original columns, because the script needs them.
- **Change your own rules:** you don't need to edit the skill. Tell Claude (e.g. "never use em dashes") and it saves the rule to your `resume-notes.md`.

## Running the tests

```bash
pip install pytest
pytest
```

## Contributing

Issues and pull requests are welcome. Ideas for future versions:
- A script to match email confirmations to tracker rows automatically
- A keyword-match score between a posting and a resume

## License

MIT
