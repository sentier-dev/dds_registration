# {{cookiecutter.package_name}} Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Changed

- The site matches the look of the DdS homepage: Nunito, a beige page with dark green headings and sage link hover, a light header with the green logo, and 8px rounded corners. The colours live in `src/assets/shared/variables.scss`.
- The application form (survey) pages now use the site layout and Bootstrap instead of django-form-surveys' Tailwind pages. This covers the public form, responses and success pages and the staff dashboard, form builder, settings, question editor and summary; the overrides are in `dds_registration/templates/djf_surveys/`. Date questions use the browser's date picker.

- The team calendar is no longer shipped with the app. The view serves the file named by the `TEAM_CALENDAR_PATH` environment variable (deployed separately, see `deployment.md`), answers 503 when it cannot be read, and sandboxes the page with a `Content-Security-Policy` header. The bundled file is a placeholder without data.

### Fixed

- `npm ci` works again. A version-sync tool (41a06dc) had overwritten every package version in `package-lock.json` with the project version; the versions are restored from each entry's locked tarball URL, so the dependency tree is unchanged. `node_modules/` is gitignored, and `static/assets/styles.css.map` is rebuilt with `npm run update-assets`.

### Removed

- Sentry integration and the `sentry_sdk` dependency. The `SENTRY_DSN` setting is replaced by `ERROR_MONITORING_DSN`, which is read but not wired to any service; the init block in `settings.py` is kept as the entry point for a future error-monitoring backend.

### Added

- Staff can copy an application form (survey) from the survey dashboard. The copy is named "Copy of …", keeps the settings, questions and validators, gets fresh slugs and question keys, carries no answers and is not linked to an event; it opens in the form editor.
- Membership `started`/`until` are dates; membership runs one year from joining and early renewal extends from the current end date (admins can edit both dates). Existing rows migrate to `until = Dec 31 of the stored year`.
- Membership records `organization` and `organization_type`; existing members are asked to fill them in on their next visit (`/membership/details`).
- Membership admin lists name, last name, first name, email, organization, type and dates; filters, search and the Excel export are extended.
- Renewal reminders (60/30 days before, on expiry, 30/60 days after) sent by a Celery beat task; `manage.py send_membership_reminders --dry-run` previews them.
- `RegistrationOption.membership_until` (date) replaces `membership_end_year`; `Payment.mark_paid` still accepts the legacy key in stored payment data.
- Private team calendar at `/team-calendar/`, served behind login (`@login_required`).

## [0.1.0] - 2022-03-22

### Added

### Changed

### Removed
