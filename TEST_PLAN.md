# Test plan

## What I would test next, and why

1. **A permission matrix.** One parametrized test over every endpoint × anonymous,
   homeowner, other homeowner, installer, other installer, checking the expected status.
   A new endpoint that forgets its permission would fail it immediately.
2. **An address-leak sweep.** As an installer who has not won, call every endpoint that
   returns a project and assert the street never appears anywhere in the raw response.
   Today this is checked on the main endpoints one by one.
3. **CSRF on every write.** Each POST and PUT without the token must return 403, not
   only login.
4. **More races.** Edit or withdraw while the homeowner accepts; two edits of the same
   quote. Also a deterministic version of the race tests (hold the row lock in the test
   and release it once both requests are waiting), so a missing lock fails every run.
5. **Money edges.** The largest allowed price and size, `x.xx5` rounding, more than two
   decimals, scientific notation such as `1e5` in JSON.
6. **Frontend.** The router guard sends each role to its own pages; the edit page reloads
   the current version after a 409; backend field errors appear under the right field.

## Flows that deserve an end-to-end test

1. **The whole deal.** A homeowner creates a project, two installers quote, the homeowner
   accepts one. The winner sees the street; the other installer sees "declined" and no
   street. This one flow crosses login, both roles, the address rule and the single
   winner.
2. **A stale quote.** The homeowner has the comparison open, the installer edits the
   price, the homeowner clicks Accept and gets the conflict message with the new price.
3. **Registration and roles.** Register as each role and land on the right page; an
   installer opening a homeowner URL is sent back.

## Checks by hand before a release

- `docker compose up --build` on a fresh clone, then log in with both demo accounts.
- As an installer, read the API responses in the browser's network tab: no street
  address before acceptance.
- Accept a quote with two browser windows open on the same project.
- Migrations run on a copy of the production database; `manage.py check --deploy` is
  clean.
- Log out, then press Back in the browser: no private page is still usable.
- The forms on a phone-sized screen.