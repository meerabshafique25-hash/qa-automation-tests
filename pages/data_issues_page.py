"""Page objects for the GenericCRM Data Issues screen.

The app is nested two iframes deep:

    index.html  ->  #outerFrame (vf-container.html)  ->  #appFrame (app.html)

so every app locator is built from a FrameLocator chain.
"""
from __future__ import annotations

import re
from typing import Dict, List

from playwright.sync_api import Locator, Page, expect

EMPTY_PLACEHOLDER = "—"  # the app renders empty values as an em dash


class IssueCard:
    """One issue card: a header with a checkbox, and an Original/Suggested/Final table."""

    def __init__(self, root: Locator):
        self.root = root
        self.checkbox = root.locator("input.issue-checkbox")
        self.original_row = root.locator('tr[data-row-type="original"]')
        self.final_row = root.locator('tr[data-row-type="final"]')
        # The issue column is the only one with a radio in the original row
        # and an editable cell in the final row.
        self.original_issue_cell = self.original_row.locator("td.cell-issue")
        self.original_radio = self.original_row.locator('input[type="radio"]')
        self.final_issue_cell = self.final_row.locator(".cell-editable")
        self.edit_input = self.final_row.locator("input.inline-edit-input")

    def column_headers(self) -> List[str]:
        # Prefer each header's first <span>: the issue column header also
        # contains tooltip text that must not leak into the column name.
        # Headers without a span (such as "sfid") use their own text.
        return self.root.locator("thead th").evaluate_all(
            "ths => ths.map(th => (th.querySelector('span') ?? th).textContent.trim())"
        )

    def row_data(self, row_type: str) -> Dict[str, str]:
        """Return a row as {column name: value}, including the sfid column.

        Empty values (shown as an em dash) come back as empty strings.
        """
        headers = self.column_headers()
        cells = [
            text.strip()
            for text in self.root.locator(
                f'tr[data-row-type="{row_type}"] > td'
            ).all_text_contents()
        ]
        values = ["" if c == EMPTY_PLACEHOLDER else c for c in cells]
        # Skip the first column: it is the row label (Original/Suggested/Final).
        return dict(zip(headers[1:], values[1:]))

    def original_issue_value(self) -> str:
        return self.original_issue_cell.inner_text().strip()

    def select_original_value(self) -> None:
        self.original_radio.check()

    def start_editing_final_value(self) -> Locator:
        self.final_issue_cell.click()
        expect(self.edit_input).to_be_visible()
        return self.edit_input


class DataIssuesPage:
    def __init__(self, page: Page):
        self.page = page
        self.container = page.frame_locator("#outerFrame")
        self.app = self.container.frame_locator("#appFrame")

        self.welcome_dialog = page.get_by_role("dialog", name="Welcome to GenericCRM")
        self.loading_overlay = self.container.locator("#spinnerOverlay")
        self.review_button = self.app.get_by_role("button", name="Review & Fix Issues")
        self.grid_loading = self.app.locator("#issueCardsContainer .grid-loading")

        # Deliberately not using [data-testid="issue_grid"]: the app only
        # puts it on every third card.
        self.cards = self.app.locator("#issueCardsContainer > .issue-card")
        self.select_all = self.app.get_by_role("checkbox", name="Select all issues")
        self.selection_counter = self.app.locator("#confirmBar")

    def open(self) -> "DataIssuesPage":
        self.page.goto("/index.html")
        self._dismiss_welcome_dialog()
        self._wait_for_container_spinner()
        self.review_button.click()
        self._wait_for_grid()
        return self

    def _dismiss_welcome_dialog(self) -> None:
        # The dialog appears ~0.8 s after load and blocks every click beneath it.
        self.welcome_dialog.get_by_role("button", name="Got it").click()
        expect(self.welcome_dialog).to_be_hidden()

    def _wait_for_container_spinner(self) -> None:
        # The overlay never leaves the DOM; it fades out by gaining a "hidden" class.
        expect(self.loading_overlay).to_have_class(re.compile(r"\bhidden\b"))

    def _wait_for_grid(self) -> None:
        # Cards render after a random 0.5-5 s "Loading issues..." state.
        expect(self.grid_loading).to_have_count(0)
        expect(self.cards.first).to_be_visible()

    def card(self, index: int) -> IssueCard:
        """Card by zero-based position on the grid."""
        return IssueCard(self.cards.nth(index))

    def card_by_sfid(self, sfid: str) -> IssueCard:
        sfid_cell = self.app.locator('tr[data-row-type="original"] > td:last-child', has_text=sfid)
        return IssueCard(self.cards.filter(has=sfid_cell))

    def all_cards(self) -> List[IssueCard]:
        return [self.card(i) for i in range(self.cards.count())]
