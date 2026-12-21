# SolarMatch

A marketplace where homeowners describe their home once, installers compete with quotes,
and the homeowner compares them side by side and accepts one.

- **Backend:** Python 3.14, Django 6.1, Django REST Framework, PostgreSQL 17
- **Frontend:** Vue 3, TypeScript, Vite, Vue Router, Pinia, Pico.css
- **Tests:** pytest with pytest-django against a real PostgreSQL database, Vitest

## Run

    git clone https://github.com/bojan-92/solarmatch.git
    cd solarmatch
    docker compose up --build

Open http://localhost:5173. The first start builds the images and takes a few minutes.
Migrations and demo data run automatically.

| Role      | Email                 | Password          |
|-----------|-----------------------|-------------------|
| Homeowner | homeowner@example.com | SolarMatch-Demo-1 |
| Installer | installer@example.com | SolarMatch-Demo-1 |

Two more demo accounts use the same password: `jordan@example.com` (homeowner) and
`bright@example.com` (installer).

Load the demo data by hand (safe to run again):

    docker compose exec backend python manage.py seed

Start over with a fresh database:

    docker compose down -v && docker compose up

`.env` is optional. `docker-compose.yml` has development defaults, and `.env` overrides
them (see `.env.example`). If port 5432 is already taken on your machine, set
`POSTGRES_PORT=5433` in `.env`.

| Service  | URL                       |
|----------|---------------------------|
| Frontend | http://localhost:5173     |
| API      | http://localhost:8000/api |
| Database | localhost:5432            |

### Demo walkthrough

| Log in as             | What to look at                                                       |
|-----------------------|-----------------------------------------------------------------------|
| homeowner@example.com | 12 Oak Street: three quotes to sort and compare, then accept one      |
| homeowner@example.com | 7 Elm Road: a closed project with one accepted and one declined quote |
| installer@example.com | Open projects: no street addresses, filter by state                   |
| installer@example.com | Cedar Lane or Pine Avenue: submit a quote, then edit or withdraw it   |
| installer@example.com | My quotes: the street address shows only next to the accepted quote   |
| bright@example.com    | A declined quote on 7 Elm Road, still without the street address      |

## Test

    docker compose exec backend python -m pytest
    docker compose exec frontend npm run test:unit -- --run

The backend tests create their own database (`test_solarmatch`) in the same PostgreSQL
server. The concurrency tests in `backend/tests/test_concurrency.py` send two real
requests at the same moment, each on its own database connection.

## Lint and type checks

    docker compose exec backend ruff format --check .
    docker compose exec backend ruff check .
    docker compose exec backend mypy .
    docker compose exec frontend npm run lint
    docker compose exec frontend npm run type-check

- Backend: ruff (formatting and lint), mypy with the Django and DRF plugins
- Frontend: oxlint and ESLint, vue-tsc, Prettier

## Run without Docker

Needs Python 3.14 and Node.js 22.18+ or 24.12+. The database still runs in Docker.

    cp .env.example .env
    docker compose up -d db

    cd backend
    python -m venv ../.venv && source ../.venv/bin/activate
    pip install -r requirements.txt
    python manage.py migrate && python manage.py seed
    python manage.py runserver

    cd ../frontend
    npm ci
    npm run dev

## API

| Method   | Path                            | Who                    |
|----------|---------------------------------|------------------------|
| POST     | `/api/auth/register`            | anyone                 |
| POST     | `/api/auth/login`               | anyone                 |
| POST     | `/api/auth/logout`              | logged in              |
| GET      | `/api/auth/me`                  | anyone                 |
| GET      | `/api/choices`                  | logged in              |
| GET      | `/api/projects`                 | homeowner: own; installer: open, `?state=` |
| POST     | `/api/projects`                 | homeowner              |
| GET      | `/api/projects/{id}`            | owner; installer if open or quoted |
| GET      | `/api/projects/{id}/quotes`     | owner, `?sort=total_price\|price_per_watt\|warranty` |
| POST     | `/api/projects/{id}/quotes`     | installer              |
| GET      | `/api/quotes`                   | installer: own quotes  |
| GET, PUT | `/api/quotes/{id}`              | the quote's installer  |
| POST     | `/api/quotes/{id}/withdraw`     | the quote's installer  |
| POST     | `/api/quotes/{id}/accept`       | the project's owner    |

A Postman collection with every request is in `docs/SolarMatch.postman_collection.json`.

## Project layout

    backend/
      accounts/        user model, registration, login, role permissions
      marketplace/     projects and quotes: models, serializers, views, services
        services.py    every state change that must hold under concurrency
        management/commands/seed.py
      tests/
    frontend/src/
      api/             fetch wrapper (CSRF, errors) and API types
      stores/auth.ts   who is logged in
      router/          routes and the role guard
      views/           homeowner/ and installer/ pages
      components/      QuoteForm, FieldError, StatusBadge

## Decisions and trade-offs

**Django and DRF.** I know Django best, and it ships sessions, CSRF protection,
password hashing and migrations, so the time went into the marketplace rules. Views are
plain `APIView`s rather than generic views or viewsets: behaviour differs by role and
accepting a quote is a command, not CRUD, so each endpoint reads top to bottom. With many
plain CRUD resources I would use generics.

**Session cookie, not JWT.** One frontend talks to one backend. An HttpOnly session
cookie cannot be read by JavaScript, and logout takes effect immediately because the
session is deleted. The cost is CSRF protection, which Django provides. The Vite dev
server proxies `/api`, so the browser sees one origin and needs no CORS. Passwords are
hashed with Argon2id.

**The rules live in the database where they can.**
- A partial unique index (`one_accepted_quote_per_project`) allows at most one accepted
  quote per project.
- CHECK constraints refuse zero or negative sizes, prices and counts, unknown statuses,
  roof types and states, ZIP codes that are not 5 digits, and an installer without a
  company name.
- Money is `NUMERIC` (`DecimalField`) end to end and travels as strings in JSON.

The serializers check the same rules first, so a user gets a 400 with a message under
the field instead of a database error.

**Concurrency.** Every operation that changes a project's quotes (submit, edit, withdraw,
accept) first locks the project row with `SELECT ... FOR UPDATE` and re-reads the quote,
so they run one after another per project. Two simultaneous accepts give one 200 and
one 409, and a quote submitted while the project is being accepted is either declined
with the others or refused. Accepting declines every other pending quote in one UPDATE
and closes the project in the same transaction. The unique index is the last line of
defence if the code had a bug.

**Optimistic versions.** A quote has a `version` that grows on every change. The
homeowner accepts the version they saw, and the installer edits the version they loaded.
If it changed in the meantime, the API returns 409 instead of accepting a price the
homeowner never saw. The database lock covers two requests at the same moment; the
version covers the minutes between loading a page and clicking.

**Address protection.** Installers get a serializer that has no `street_address` field
at all, rather than one that removes it, so it cannot leak by accident. Only the
installer whose quote was accepted gets a serializer with the address. Other people's
projects and quotes return 404, not 403, so their existence is not revealed. Installers
do not see the homeowner's name either. The project note is visible to installers, and
the form warns not to put the address in it.

**Visibility.** Open projects are a public listing for every installer (without the
address). A closed project stays visible only to installers who quoted on it, so they
can see the outcome. Installers see only their own quotes; homeowners see their own
projects and the quotes on them.

**Price per watt** is computed by the backend from the stored price and size, rounded
half up to 2 decimals (`$10,050 / 2 kW = $5.03`). It is a property, not a column, so it
cannot go stale after an edit.

**Quotes.** An installer may send several quotes to one project as alternatives. When the
homeowner accepts one, the installer's other alternatives are declined too. Edits are
full replacements (PUT). Only pending quotes can be edited or withdrawn. Withdrawn quotes
stay in the installer's history but are hidden from the homeowner's comparison.

**ZIP codes are 5 digits only.** ZIP+4 can identify a single block or building, which
would weaken the address rule. The state is chosen separately, because some ZIP codes
span two states; the two are not cross-checked.

**Lists.** Project and quote lists use page-number pagination (20 per page). The quote
comparison for one project is not paginated and is sorted in Python, because price per
watt is computed and a project has only a few quotes.

**Configuration.** Settings come from environment variables. The code has no defaults
for `SECRET_KEY` or `DATABASE_URL`; `docker-compose.yml` provides development values, and
the app refuses to start with the development key when `DEBUG` is off.

**Demo data** is a management command (`seed`), not a data migration, so production and
test databases never get demo accounts. The backend container runs it on start when
`SEED_DEMO_DATA=true`, which only `docker-compose.yml` sets. It goes through the same
service as the API to accept a quote, so the demo data cannot be in an impossible state.

**Frontend.** One `fetch` wrapper adds the CSRF header and turns errors into messages
shown under the matching field. The router guard only improves navigation; the backend
enforces every rule. The state and roof type lists come from `GET /api/choices`, so a new
roof type is a backend change only. Password rules live only in the backend; the
password confirmation is also checked in the browser for instant feedback.

## Left out, and what I would change

- Homeowners cannot cancel a project without accepting a quote. I would add a
  `cancelled` status (not deletion, so installers keep their history), using the same
  project lock.
- No login rate limiting, email verification or password reset.
- Production setup: HTTPS with secure cookies, a real application server (gunicorn), and
  the frontend built to static files instead of the Vite dev server. `manage.py check
  --deploy` lists the rest.
- Development tools are in `requirements.txt` and therefore in the image; I would split
  out `requirements-dev.txt`.
- No end-to-end tests; `TEST_PLAN.md` lists the flows that deserve them.
- The concurrency tests make a race very likely but cannot guarantee it on every run.
- In "My quotes", a declined alternative of the winning installer does not show the
  address, while the project page does. Both are safe; the list could explain it better.

## Time spent

About 7-8 hours over 5 days.

## AI assistants

I used Claude as a pair programmer: to plan the work, explain Django, DRF and Vue
concepts I had not used before, and draft code and tests. I ran, read and changed every
piece myself, checked that each test fails when the rule it covers is broken, and made
the design decisions above.
