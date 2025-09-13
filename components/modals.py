"""
Modal components for data entry and raw input.

Contains the add entry modal and raw entry modal components.
"""

from dash import html, dcc
import dash_bootstrap_components as dbc


def add_row_modal():
    """Create the modal form for adding a row."""
    def num_input(id_, placeholder):
        return dbc.Input(id=id_, type="number", placeholder=placeholder, debounce=True)

    def text_input(id_, placeholder):
        return dbc.Input(id=id_, type="text", placeholder=placeholder, debounce=True)

    return dbc.Modal(
        [
            dbc.ModalHeader(dbc.ModalTitle("Add Data Entry")),
            dbc.ModalBody(
                [
                    dbc.Alert(
                        id="validation-alert",
                        children="",
                        color="warning",
                        is_open=False,
                        dismissable=True,
                        className="mb-3"
                    ),
                    dbc.Row([
                        dbc.Col([dbc.Label("Time"), text_input("inp-time", "HH:MM:SS")], md=6),
                        dbc.Col([dbc.Label("Field1"), text_input("inp-field1", "Option A")], md=6),

                        dbc.Col([dbc.Label("Time Input"), text_input("inp-time-input", "Jan 2026 - Dec 2026")], md=6),
                        dbc.Col([dbc.Label("Location Input"), text_input("inp-location-input", "Site1/Site2")], md=6),

                        # Hidden fields for parsed data - these will be auto-populated
                        html.Div([
                            dcc.Store(id="inp-month1"),
                            dcc.Store(id="inp-year1"),
                            dcc.Store(id="inp-month2"),
                            dcc.Store(id="inp-year2"),
                            dcc.Store(id="inp-month3"),
                            dcc.Store(id="inp-year3"),
                            dcc.Store(id="inp-month4"),
                            dcc.Store(id="inp-year4"),
                            dcc.Store(id="inp-location1"),
                            dcc.Store(id="inp-location2"),
                        ], style={"display": "none"}),

                        dbc.Col([
                            dbc.Label("Field4"),
                            dcc.Dropdown(
                                id="inp-field4",
                                options=[
                                    {"label": "Type1", "value": "type1"},
                                    {"label": "Type2", "value": "type2"},
                                    {"label": "Type3", "value": "type3"},
                                ],
                                value="type1",
                                clearable=False
                            )
                        ], md=6),
                        dbc.Col([dbc.Label("Value1"), num_input("inp-value1", "0.00")], md=2),
                        dbc.Col([dbc.Label("Value2"), num_input("inp-value2", "0.00")], md=2),
                        dbc.Col([dbc.Label("Value3"), num_input("inp-value3", "0.00")], md=2),
                        dbc.Col([dbc.Label("Value4"), num_input("inp-value4", "0.00")], md=2),
                        dbc.Col([dbc.Label("Value5"), num_input("inp-value5", "0.00")], md=2),
                        ], className="g-2")
                ]
            ),
            dbc.ModalFooter([
                dbc.Button("Cancel", id="btn-cancel", color="secondary", className="me-2"),
                dbc.Button("Add Row", id="btn-save", color="primary"),
            ]),
        ],
        id="add-modal",
        is_open=False,
        size="lg",
        backdrop="static",
        keyboard=False,
        scrollable=True
    )


def raw_entry_modal():
    """Create the modal form for raw entry input."""
    return dbc.Modal(
        [
            dbc.ModalHeader(dbc.ModalTitle("Add Raw Entry")),
            dbc.ModalBody(
                [
                    dbc.Label("Enter raw text data:"),
                    dbc.Textarea(
                        id="raw-text-input",
                        placeholder="Enter your raw data here...",
                        style={"height": "200px"},
                        debounce=True
                    )
                ]
            ),
            dbc.ModalFooter([
                dbc.Button("Cancel", id="btn-raw-cancel", color="secondary", className="me-2"),
                dbc.Button("Process", id="btn-raw-process", color="info"),
            ]),
        ],
        id="raw-modal",
        is_open=False,
        size="lg",
        backdrop="static",
        keyboard=False,
        scrollable=True
    )
