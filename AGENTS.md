# Working on dds_registration with a coding agent

This file tells a coding agent (Claude Code or similar) how to make small changes
to the DdS events site, https://events.d-d-s.ch. `CLAUDE.md` is a symlink to this
file; edit this one.

The typical request is "change this sentence on the site". The steps below cover
that from finding the text to having it live.

## Rules

- **This repository is public.** Never commit passwords, tokens, server addresses,
  member or payment data, or the contents of a `.env` file. Settings come from
  environment variables (see `.env.SAMPLE`).
- Never push to `main`. Work on a branch and open a pull request.
- Merging does not put anything live. The site runs the latest GitHub release
  (see "Going live").
- Ask before merging, cutting a release or deploying. Each is a separate yes.
- Keep a text change to the text. No reformatting or refactoring in the same PR.

## Where the text lives

| What you see on the site | Where it is |
|---|---|
| Page blocks shared across pages: header, footer, membership box on the homepage | `src/assets/<block>/*.django` (see "Two copies" below) |
| Page content: homepage, profile, membership, events, billing | `dds_registration/templates/dds_registration/` |
| Login, password reset, sign-up pages and their emails | `dds_registration/templates/registration/` and `dds_registration/templates/django_registration/` |
| Membership reminder emails | `dds_registration/templates/dds_registration/membership/reminder/` |
| Application form (survey) pages | `dds_registration/templates/djf_surveys/` |
| Messages set in Python: form errors, flash messages, PDF invoices | `dds_registration/views/`, `dds_registration/forms.py`, `dds_registration/core/` |
| Event titles and descriptions, registration options, survey questions | Not in the code. Staff edit them in the site admin (`/admin/`); no release needed |
| Team calendar at `/team-calendar/` | Not in this repository. See "Team calendar changes" below |

To find a sentence, search for a short, distinctive part of it. HTML wraps lines,
so a long phrase is often split over two lines:

```bash
git grep -n "discounts on selected"
```

If nothing matches, try two or three consecutive words, then check whether the
text comes from the admin (third-to-last row above).

**Two copies.** The site renders the files under `src/assets/`. Many of them
also have an older copy under `static/assets/`, which is not rendered. When
`git grep` finds your sentence in both places, change both, so the old wording
does not linger in the repository. Never change only the `static/` copy: nothing
would happen on the site.

## Making the change

```bash
git checkout main && git pull
git checkout -b fix/<short-description>

# edit, then:
uv pip install -e ".[testing]"     # first time only
uv run pytest                      # must pass; needs no .env
git diff                           # only the intended lines
```

To look at the result in a browser (uses a local SQLite database, no secrets):

```bash
DEBUG=True DEV=True uv run python manage.py migrate
DEBUG=True DEV=True uv run python manage.py runserver
```

Commit with a conventional message (`fix: ...`, `feat: ...`, `docs: ...`), no
agent attribution lines, then push the branch and open a pull request that quotes
the old and the new sentence.

## Going live

1. A maintainer merges the pull request once the tests are green.
2. Cut a GitHub release from `main`. Tags are plain version numbers; a text change
   is a patch bump (`1.6.1` after `1.6.0`). Say in the notes what changed and
   whether there are migrations.
3. Someone with administrator access to the events server deploys the release,
   following `deployment.md`: snapshot, `download-latest.sh`, `migrate`, restart
   the three services, load the site once, copy `static/` to the web root.
   Without the last step the pages lose their styling.
4. Check the live page shows the new text.

If you have no server access, stop after step 2 and ask a maintainer for step 3.
An agent must not look for or ask for server credentials; they are never stored
in this repository.

Two things to check before step 3, even for a text change:

- `git diff <previous tag>..<new tag> --stat` lists only what you expect.
- No dependency changed. The deploy script installs nothing, so a release that
  needs a newer library breaks the site until the library is upgraded by hand.

## Team calendar changes

Holidays, absences, team closures, events and meetings shown at `/team-calendar/`
live in the team's private calendar repository, not here. It is not named in this
public file: ask the person for their local clone or the repository address. Its
README is the full editing guide; the short version:

1. `git pull`, then edit only the data section near the top of `index.html`:
   `MEMBERS` (each person's `periods` and `recurring`), `CLOSURES`, `EVENTS`,
   `EXTERNAL_EVENTS`, `INTERNAL_MEETINGS`, `PROJECT_MEETINGS`.
2. Dates are `YYYY-MM-DD` and `to` is the last day, inclusive. A holiday looks like
   `{ from: "2027-01-13", to: "2027-01-27", status: "away", type: "personal", location: "Private holiday" }`.
   Mind the comma between entries: a missing one breaks the page.
3. Run the same check the deploy runs:
   ```bash
   python3 .github/scripts/check_calendar.py index.html /tmp/calendar.js && node --check /tmp/calendar.js
   ```
4. Commit and push to `main` (this repository's branch rule does not apply there).
   The push starts the "Deploy calendar" action and the page updates in about half
   a minute, with no release and no server access. If the action fails, the live
   calendar stays as it was.

The calendar holds personal data. Never copy its content into this repository, a
pull request here, or any other public place.

## Example requests

> On the homepage membership box, remove "and discounts on selected DdS events".
> Open a pull request and tell me when it is ready to merge.

The agent finds the sentence in `src/assets/membership-splash/` and in its copy
under `static/assets/`, changes both, runs the tests and opens the pull request.

> Add my holiday from 13 to 27 January to the team calendar.

The agent adds one entry to that person's `periods` in the calendar repository,
runs the check and pushes.
