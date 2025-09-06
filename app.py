
import json
from datetime import datetime
import pandas as pd
from dash import Dash, html, dcc, Input, Output, State, ctx, no_update
import dash_ag_grid as dag
import dash_bootstrap_components as dbc

# ----------------------------
# Initial sample dataset
# ----------------------------
def sample_data():
    rows = [
        {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "field1": "Option A",
            "field2": "Location1/Location2 Type1",
            "field3": "Config A",
            "month1": 1, "year1": 2026,
            "month2": 12, "year2": 2026,
            "month3": None, "year3": None,
            "month4": None, "year4": None,
            "location1": "Site1", "location2": "Site2",
            "schedule": "type1",
            "value1": -5.60, "value2": -5.80
        },
        {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "field1": "Option B",
            "field2": "Location3/Location4 Type2",
            "field3": "Config B",
            "month1": 1, "year1": 2026,
            "month2": 12, "year2": 2026,
            "month3": 1, "year3": 2027,
            "month4": 12, "year4": 2027,
            "location1": "Site3", "location2": "Site4",
            "schedule": "type1",
            "value1": 1.25, "value2": 1.45
        }
    ]
    return pd.DataFrame(rows)

# ----------------------------
# Column definitions for AG Grid
# ----------------------------
def make_column_defs():
    number_cols = ["month1","year1","month2","year2","month3","year3","month4","year4","value1","value2"]
    base_cols = [
        {"headerName": "Timestamp", "field": "timestamp", "editable": True, "minWidth": 170},
        {"headerName": "Field1", "field": "field1", "editable": True, "minWidth": 90},
        {"headerName": "Field2", "field": "field2", "editable": True, "minWidth": 160},
        {"headerName": "Field3", "field": "field3", "editable": True, "minWidth": 160},
        {"headerName": "Month1", "field": "month1", "editable": True, "type": "rightAligned", "hide":True},
        {"headerName": "Year1", "field": "year1", "editable": True, "type": "rightAligned", "hide":True},
        {"headerName": "Month2", "field": "month2", "editable": True, "type": "rightAligned", "hide":True},
        {"headerName": "Year2", "field": "year2", "editable": True, "type": "rightAligned", "hide":True},
        {"headerName": "Month3", "field": "month3", "editable": True, "type": "rightAligned", "hide":True},
        {"headerName": "Year3", "field": "year3", "editable": True, "type": "rightAligned", "hide":True},
        {"headerName": "Month4", "field": "month4", "editable": True, "type": "rightAligned", "hide":True},
        {"headerName": "Year4", "field": "year4", "editable": True, "type": "rightAligned", "hide":True},
        {"headerName": "Location1", "field": "location1", "editable": True, "minWidth": 110, "hide":True},
        {"headerName": "Location2", "field": "location2", "editable": True, "minWidth": 110, "hide":True},
        {
            "headerName": "Schedule",
            "field": "schedule",
            "editable": True,
            "cellEditor": "agSelectCellEditor",
            "cellEditorParams": {"values": ["type1", "type2", "type3"]},
            "minWidth": 100
        },
        {"headerName": "Value1", "field": "value1", "editable": True, "type": ["rightAligned","numericColumn"]},
        {"headerName": "Value2", "field": "value2", "editable": True, "type": ["rightAligned","numericColumn"]},
    ]

    # Add value parser for numeric columns to coerce input to number
    for col in base_cols:
        if col["field"] in number_cols:
            col.update({
                "valueParser": {"function": "return (params.newValue === '' || params.newValue == null) ? null : Number(params.newValue);"}
            })
    return base_cols

# ----------------------------
# Modal form for adding a row
# ----------------------------
def add_row_modal():
    def num_input(id_, placeholder):
        return dbc.Input(id=id_, type="number", placeholder=placeholder, debounce=True)

    def text_input(id_, placeholder):
        return dbc.Input(id=id_, type="text", placeholder=placeholder, debounce=True)

    return dbc.Modal(
        [
            dbc.ModalHeader(dbc.ModalTitle("Add Data Entry")),
            dbc.ModalBody(
                dbc.Row([
                    dbc.Col([dbc.Label("Timestamp"), text_input("inp-timestamp", "YYYY-MM-DD HH:MM:SS")], md=6),
                    dbc.Col([dbc.Label("Field1"), text_input("inp-field1", "Option A")], md=6),

                    dbc.Col([dbc.Label("Field2"), text_input("inp-field2", "Description")], md=6),
                    dbc.Col([dbc.Label("Field3"), text_input("inp-field3", "Config A")], md=6),

                    dbc.Col([dbc.Label("Month1"), num_input("inp-month1", "1-12")], md=3),
                    dbc.Col([dbc.Label("Year1"), num_input("inp-year1", "YYYY")], md=3),
                    dbc.Col([dbc.Label("Month2"), num_input("inp-month2", "1-12")], md=3),
                    dbc.Col([dbc.Label("Year2"), num_input("inp-year2", "YYYY")], md=3),

                    dbc.Col([dbc.Label("Month3"), num_input("inp-month3", "1-12")], md=3),
                    dbc.Col([dbc.Label("Year3"), num_input("inp-year3", "YYYY")], md=3),
                    dbc.Col([dbc.Label("Month4"), num_input("inp-month4", "1-12")], md=3),
                    dbc.Col([dbc.Label("Year4"), num_input("inp-year4", "YYYY")], md=3),

                    dbc.Col([dbc.Label("Location1"), text_input("inp-location1", "Site1")], md=6),
                    dbc.Col([dbc.Label("Location2"), text_input("inp-location2", "Site2")], md=6),

                    dbc.Col([
                        dbc.Label("Schedule"),
                        dcc.Dropdown(
                            id="inp-schedule",
                            options=[
                                {"label": "Type1", "value": "type1"},
                                {"label": "Type2", "value": "type2"},
                                {"label": "Type3", "value": "type3"},
                            ],
                            value="type1",
                            clearable=False
                        )
                    ], md=6),
                    dbc.Col([dbc.Label("Value1"), num_input("inp-value1", "0.00")], md=3),
                    dbc.Col([dbc.Label("Value2"), num_input("inp-value2", "0.00")], md=3),
                ], className="g-2")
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

# ----------------------------
# Build the app
# ----------------------------
app = Dash(__name__, external_stylesheets=[dbc.themes.FLATLY])
app.title = "Data Grid Template"
server = app.server

# Store holds our canonical rows
df0 = sample_data()
store0 = df0.to_dict("records")

app.layout = dbc.Container(
    [
        html.H2("Data Grid Template"),
        html.Div(
            "Editable grid + modal input form. Template for data entry and management."
        ),
        dbc.Row(
            [
                dbc.Col(dbc.Button("Add Entry", id="btn-open-modal", color="primary"), width="auto"),
                dbc.Col(dbc.Button("Export JSON", id="btn-export", color="secondary", className="ms-2"), width="auto"),
                dcc.Download(id="download-json"),
            ],
            className="my-2"
        ),
        dcc.Store(id="store", data=store0),
        dag.AgGrid(
            id="grid",
            columnDefs=make_column_defs(),
            rowData=store0,
            defaultColDef={
                "sortable": True,
                "resizable": True,
                "filter": True,
                "floatingFilter": False,
                "editable": True,
            },
            dashGridOptions={
                "animateRows": True,
                "rowSelection": "single",
                "suppressMenuHide": True,
                "readOnlyEdit": False,  # allow inline editors
            },
            style={"height": "70vh", "width": "100%"},
            className="ag-theme-quartz",
        ),
        add_row_modal(),
        html.Div(id="debug", style={"fontSize": "12px", "color": "#6c757d", "marginTop": "8px"}),
    ],
    fluid=True, className="py-3"
)

# ----------------------------
# Callbacks
# ----------------------------
@app.callback(
    Output("add-modal", "is_open"),
    [Input("btn-open-modal", "n_clicks"), Input("btn-cancel", "n_clicks"), Input("btn-save", "n_clicks")],
    [State("add-modal", "is_open")],
    prevent_initial_call=True
)
def toggle_modal(open_clicks, cancel_clicks, save_clicks, is_open):
    if ctx.triggered_id in ("btn-open-modal", "btn-cancel", "btn-save"):
        return not is_open
    return is_open

def _clean_int(v):
    try:
        if v in ("", None):
            return None
        v2 = int(float(v))
        return v2
    except Exception:
        return None

def _clean_float(v):
    try:
        if v in ("", None):
            return None
        return float(v)
    except Exception:
        return None

@app.callback(
    Output("store", "data"),
    Output("grid", "rowData"),
    Output("debug", "children"),
    Input("btn-save", "n_clicks"),
    Input("grid", "cellValueChanged"),
    State("store", "data"),
    # Form fields (many)
    State("inp-timestamp", "value"),
    State("inp-field1", "value"),
    State("inp-field2", "value"),
    State("inp-field3", "value"),
    State("inp-month1", "value"),
    State("inp-year1", "value"),
    State("inp-month2", "value"),
    State("inp-year2", "value"),
    State("inp-month3", "value"),
    State("inp-year3", "value"),
    State("inp-month4", "value"),
    State("inp-year4", "value"),
    State("inp-location1", "value"),
    State("inp-location2", "value"),
    State("inp-schedule", "value"),
    State("inp-value1", "value"),
    State("inp-value2", "value"),
    prevent_initial_call=True
)
def update_store(save_clicks, cell_change, data,
                 ts, field1, field2, field3, m1, y1, m2, y2, m3, y3, m4, y4, loc1, loc2, sched, value1, value2):
    """
    Two pathways:
    - Modal "Add Row" (btn-save): append clean row to store
    - Inline cell edit (cellValueChanged): update the corresponding row/field
    """
    if data is None:
        data = []

    debug_msg = ""

    # Inline edit pathway
    if ctx.triggered_id == "grid":
        try:
            if cell_change and "data" in cell_change and "colId" in cell_change:
                row = cell_change["data"]
                col = cell_change["colId"]
                # Coerce types for numeric columns
                if col in {"month1","year1","month2","year2","month3","year3","month4","year4"}:
                    row[col] = _clean_int(row.get(col))
                elif col in {"value1","value2"}:
                    row[col] = _clean_float(row.get(col))

                # Find row index by identity (we'll use the row's position match fallback)
                # Better is to use a proper unique id (e.g., UUID) in real app.
                # Here, we'll match by object identity or closest dict match.
                try:
                    idx = data.index(next(d for d in data if d is row))
                except Exception:
                    # fallback: match by equality on a subset of fields
                    def approx_equal(a, b):
                        keys = ["timestamp","field1","field2","field3","month1","year1","month2","year2",
                                "month3","year3","month4","year4","location1","location2","schedule","value1","value2"]
                        return all(a.get(k) == b.get(k) for k in keys)
                    idx = next((i for i, d in enumerate(data) if approx_equal(d, cell_change["oldData"])), None)
                    if idx is None:
                        # Last resort: append
                        data.append(row)
                        idx = len(data) - 1

                data[idx] = row
                debug_msg = f'Edited {col} on row {idx}.'
        except Exception as e:
            debug_msg = f"Edit error: {e}"

    # Add row via modal
    if ctx.triggered_id == "btn-save":
        new_row = {
            "timestamp": ts if ts else datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "field1": (field1 or "").strip(),
            "field2": (field2 or "").strip(),
            "field3": (field3 or "").strip(),
            "month1": _clean_int(m1),
            "year1": _clean_int(y1),
            "month2": _clean_int(m2),
            "year2": _clean_int(y2),
            "month3": _clean_int(m3),
            "year3": _clean_int(y3),
            "month4": _clean_int(m4),
            "year4": _clean_int(y4),
            "location1": (loc1 or "").strip(),
            "location2": (loc2 or "").strip(),
            "schedule": (sched or "type1"),
            "value1": _clean_float(value1),
            "value2": _clean_float(value2),
        }
        data.append(new_row)
        debug_msg = "Added new row." if not debug_msg else debug_msg + " Added new row."

    return data, data, debug_msg

# Export current data to JSON
@app.callback(
    Output("download-json", "data"),
    Input("btn-export", "n_clicks"),
    State("store", "data"),
    prevent_initial_call=True
)
def export_json(n, data):
    if not data:
        return no_update
    # Pretty JSON
    text = json.dumps(data, indent=2, default=str)
    return dict(content=text, filename=f"data_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")

if __name__ == "__main__":
    app.run_server(debug=True, host="0.0.0.0", port=8050)
