# GenericCRM Data Issues: Playwright Tests

Automated UI tests for the GenericCRM mock data quality app, written with
**Playwright (Python, sync API)** and **pytest**.

## What is covered

| Test | What it checks |
|------|----------------|
| `test_navigate_to_data_issues_grid` | The Data Issues grid shows 10 issue cards. |
| `test_extract_and_validate_original_row_data` | The original row of every card is extracted as `{column: value}` and each has a non-empty `sfid`. |
| `test_select_original_value_updates_final_row` | Choosing the original value on the 7th card updates its final row to that value. |
| `test_edit_final_row_field` | On card `00Qak00000RHtuzEAD`, the final row's issue field can be cleared, set to `123 Test Street` and saved. |
| `test_checkbox_selection_count` | Selecting cards 1, 3 and 5 shows `3 issue(s) selected`, select all shows `10 issue(s) selected`, and deselect all hides the counter. |

## Requirements

- Python 3.9 or newer
- The app files from the assessment (not included in this repository)

## Setup

Download the repository and step into its folder:

```bash
git clone https://github.com/meerabshafique25-hash/qa-automation-tests.git
cd qa-automation-tests
```

Run every command below from this folder, the one that contains `pytest.ini`.

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium
```

## Running the tests

**Option 1: serve the app yourself.** In one terminal, from the app folder:

```bash
python3 -m http.server 8080
```

Then, in a second terminal, from this repository's folder:

```bash
pytest
```

**Option 2: let the tests serve the app.** If nothing is listening on port
8080, point `APP_DIR` at the app folder and the suite starts a local server
for the duration of the run:

```bash
APP_DIR=/path/to/app pytest
```

### Useful options

Tests run in Chromium by default. Pass `--browser` to choose others.

```bash
pytest -v                                   # one line per test
pytest -k checkbox                          # run a single test by name
pytest --headed --slowmo 300                # watch the browser
pytest --browser firefox --browser webkit   # other engines (run `playwright install` first)
pytest --base-url http://localhost:9000     # app on a different address
```

On failure, a screenshot and a Playwright trace are saved under
`test-results/`. Open a trace with `playwright show-trace <path>/trace.zip`.

## Project layout

```
conftest.py                 fixtures: app server check, Data Issues page fixture
pages/data_issues_page.py   page objects for the Data Issues screen and its cards
tests/test_data_issues.py   the five tests
pytest.ini                  base URL, screenshot and trace settings
```

## Design notes

- **Page objects.** Locators and interactions live in `pages/`, so the tests
  read as the scenario they verify.
- **Nested iframes.** The app sits two iframes deep (`index.html` >
  `vf-container.html` > `app.html`), so app locators are built from a
  `frame_locator` chain.
- **No fixed sleeps.** Every wait uses Playwright's auto-waiting `expect`
  assertions. The suite handles the welcome dialog (appears after ~0.8 s),
  the container loading overlay (~1.5 s), the grid's random 0.5–5 s load
  and the 0.5–1 s "Saving..." state after edits. The assertion timeout is
  raised to 10 s in `conftest.py` because the grid can take longer than
  Playwright's 5 s default.
- **Stable locators.** Cards are located by their container and class, not by
  `data-testid="issue_grid"`, which the app only sets on every third card.
  The issue column is found by its role in the table (the radio in the original
  row, the editable cell in the final row) rather than by a hard-coded column
  name or value, since it differs per card.
- **Meaningful assertions.** Test 3 first asserts that the final value differs
  from the original, so it cannot pass if the selection does nothing. Test 4
  asserts the field was cleared before typing.
- **Independent tests.** Each test gets a fresh browser context from
  pytest-playwright and starts from `index.html`.
