"""Tests for the GenericCRM Data Issues grid.

Every test gets a fresh browser context and starts from index.html through
the `data_issues` fixture, so each one can run on its own.
"""
from playwright.sync_api import expect

from pages.data_issues_page import DataIssuesPage

EXPECTED_CARD_COUNT = 10


def test_navigate_to_data_issues_grid(data_issues: DataIssuesPage):
    expect(data_issues.cards).to_have_count(EXPECTED_CARD_COUNT)


def test_extract_and_validate_original_row_data(data_issues: DataIssuesPage):
    expect(data_issues.cards).to_have_count(EXPECTED_CARD_COUNT)

    original_rows = [card.row_data("original") for card in data_issues.all_cards()]

    assert len(original_rows) == EXPECTED_CARD_COUNT
    for position, row in enumerate(original_rows, start=1):
        assert "sfid" in row, f"Card {position} has no sfid column: {row}"
        assert row["sfid"], f"Card {position} has an empty sfid: {row}"


def test_select_original_value_updates_final_row(data_issues: DataIssuesPage):
    card = data_issues.card(6)  # 7th card
    original_value = card.original_issue_value()

    # Precondition: the final row starts on a different value, otherwise the
    # final assertion would pass without the selection doing anything.
    expect(card.final_issue_cell).not_to_have_text(original_value)

    card.select_original_value()

    expect(card.original_radio).to_be_checked()
    expect(card.final_issue_cell).to_have_text(original_value)


def test_edit_final_row_field(data_issues: DataIssuesPage):
    sfid = "00Qak00000RHtuzEAD"
    new_value = "123 Test Street"

    card = data_issues.card_by_sfid(sfid)
    expect(card.root).to_have_count(1)

    field = card.start_editing_final_value()
    expect(field).not_to_have_value("")
    field.clear()
    expect(field).to_have_value("")
    field.press_sequentially(new_value)
    field.press("Enter")

    expect(card.edit_input).to_be_hidden()
    expect(card.final_issue_cell).to_have_text(new_value)


def test_checkbox_selection_count(data_issues: DataIssuesPage):
    expect(data_issues.cards).to_have_count(EXPECTED_CARD_COUNT)
    expect(data_issues.selection_counter).to_be_hidden()

    for index in (0, 2, 4):  # 1st, 3rd and 5th cards
        data_issues.card(index).checkbox.check()
    expect(data_issues.selection_counter).to_be_visible()
    expect(data_issues.selection_counter).to_have_text("3 issue(s) selected")

    data_issues.select_all.check()
    expect(data_issues.selection_counter).to_have_text(
        f"{EXPECTED_CARD_COUNT} issue(s) selected"
    )

    data_issues.select_all.uncheck()
    expect(data_issues.selection_counter).to_be_hidden()
    for card in data_issues.all_cards():
        expect(card.checkbox).not_to_be_checked()
