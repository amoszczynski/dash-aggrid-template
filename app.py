
import json
from datetime import datetime
import pandas as pd
from dash import Dash, html, dcc, Input, Output, State, ctx, no_update
import dash_ag_grid as dag
import dash_bootstrap_components as dbc

# ----------------------------
# Date calculation and formatting functions
# ----------------------------
def calculate_date_sort_key(row):
    """
    Calculate a sortable tuple for hierarchical date sorting.
    
    Sort order: date1, date2, date3, date4
    Each date is converted to YYYYMM format for proper sorting.
    None dates are treated as 999999 to sort them last.
    
    Args:
        row: Dictionary with month1, year1, month2, year2, month3, year3, month4, year4
    
    Returns:
        Tuple of 4 integers for sorting (date1, date2, date3, date4)
    """
    def date_to_sort_key(month, year):
        if month is None or year is None:
            return 999999  # Sort None dates to the end
        try:
            return int(year) * 100 + int(month)  # YYYYMM format
        except (ValueError, TypeError):
            return 999999
    
    date1 = date_to_sort_key(row.get("month1"), row.get("year1"))
    date2 = date_to_sort_key(row.get("month2"), row.get("year2"))
    date3 = date_to_sort_key(row.get("month3"), row.get("year3"))
    date4 = date_to_sort_key(row.get("month4"), row.get("year4"))
    
    return (date1, date2, date3, date4)

def format_date_for_display(month, year):
    """
    Format a month/year pair for display.
    
    Args:
        month: Month number (1-12) or None
        year: Year number or None
    
    Returns:
        String like "Jan-25" or "none"
    """
    if month is None or year is None:
        return "none"
    
    try:
        month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                      "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
        month_idx = int(month) - 1
        if 0 <= month_idx < 12:
            return f"{month_names[month_idx]}-{str(year)[-2:]}"
        else:
            return "none"
    except (ValueError, TypeError, IndexError):
        return "none"

def get_date_summary(row):
    """
    Get a readable summary of all dates in a row.
    
    Args:
        row: Dictionary with month/year fields
    
    Returns:
        String like "Feb-26, Mar-26, none, none"
    """
    date1 = format_date_for_display(row.get("month1"), row.get("year1"))
    date2 = format_date_for_display(row.get("month2"), row.get("year2"))
    date3 = format_date_for_display(row.get("month3"), row.get("year3"))
    date4 = format_date_for_display(row.get("month4"), row.get("year4"))
    
    # Create compact display - only show non-none dates
    dates = [date1, date2, date3, date4]
    non_none_dates = [d for d in dates if d != "none"]
    
    if not non_none_dates:
        return "no dates"
    
    return ", ".join(non_none_dates)

# ----------------------------
# Initial sample dataset
# ----------------------------
def sample_data():
    rows = [
        {
            "time": datetime.now().strftime("%H:%M:%S"),
            "field1": "Option A",
            "time_input": "Jan 2026 - Dec 2026",
            "location_input": "Site1/Site2",
            "month1": 1, "year1": 2026,
            "month2": 12, "year2": 2026,
            "month3": None, "year3": None,
            "month4": None, "year4": None,
            "location1": "Site1", "location2": "Site2",
            "field4": "type1",
            "value1": -5.60, "value2": -5.80, "value3": 2.15, "value4": -1.30, "value5": 0.95
        },
        {
            "time": datetime.now().strftime("%H:%M:%S"),
            "field1": "Option B",
            "time_input": "Jan 2026 - Dec 2027",
            "location_input": "Site3/Site4",
            "month1": 1, "year1": 2026,
            "month2": 12, "year2": 2026,
            "month3": 1, "year3": 2027,
            "month4": 12, "year4": 2027,
            "location1": "Site3", "location2": "Site4",
            "field4": "type1",
            "value1": 1.25, "value2": 1.45, "value3": -0.85, "value4": 3.20, "value5": -2.10
        },
        # Entry with only date 1 (month1/year1)
        {
            "time": datetime.now().strftime("%H:%M:%S"),
            "field1": "Option C",
            "time_input": "Mar 2026",
            "location_input": "Site5/Site6",
            "month1": 3, "year1": 2026,
            "month2": None, "year2": None,
            "month3": None, "year3": None,
            "month4": None, "year4": None,
            "location1": "Site5", "location2": "Site6",
            "field4": "type2",
            "value1": 4.75, "value2": -1.20, "value3": 2.85, "value4": 0.95, "value5": -3.45
        },
        # Entry with date 1 and date 2 only
        {
            "time": datetime.now().strftime("%H:%M:%S"),
            "field1": "Option D",
            "time_input": "Jun 2026 - Sep 2026",
            "location_input": "Site7/Site8",
            "month1": 6, "year1": 2026,
            "month2": 9, "year2": 2026,
            "month3": None, "year3": None,
            "month4": None, "year4": None,
            "location1": "Site7", "location2": "Site8",
            "field4": "type3",
            "value1": -2.35, "value2": 1.80, "value3": -4.60, "value4": 2.40, "value5": 1.15
        },
        # Entry with date 1 and date 3 only
        {
            "time": datetime.now().strftime("%H:%M:%S"),
            "field1": "Option E",
            "time_input": "Apr 2026 - Jul 2027",
            "location_input": "Site9/Site10",
            "month1": 4, "year1": 2026,
            "month2": None, "year2": None,
            "month3": 7, "year3": 2027,
            "month4": None, "year4": None,
            "location1": "Site9", "location2": "Site10",
            "field4": "type1",
            "value1": 0.65, "value2": -2.75, "value3": 3.90, "value4": -1.05, "value5": 2.30
        },
        # Entry with all four dates
        {
            "time": datetime.now().strftime("%H:%M:%S"),
            "field1": "Option F",
            "time_input": "Feb 2026 - Nov 2028",
            "location_input": "Site11/Site12",
            "month1": 2, "year1": 2026,
            "month2": 8, "year2": 2026,
            "month3": 3, "year3": 2027,
            "month4": 11, "year4": 2028,
            "location1": "Site11", "location2": "Site12",
            "field4": "type2",
            "value1": -3.15, "value2": 4.25, "value3": -0.75, "value4": 1.85, "value5": -2.65
        },
        # Entry with only date 1, different location format
        {
            "time": datetime.now().strftime("%H:%M:%S"),
            "field1": "Option G",
            "time_input": "Oct 2025",
            "location_input": "LocationA-LocationB",
            "month1": 10, "year1": 2025,
            "month2": None, "year2": None,
            "month3": None, "year3": None,
            "month4": None, "year4": None,
            "location1": "LocationA", "location2": "LocationB",
            "field4": "type3",
            "value1": 2.95, "value2": -4.10, "value3": 1.35, "value4": -0.55, "value5": 3.75
        },
        # Entry with date 1, 2, and 4 (skipping date 3)
        {
            "time": datetime.now().strftime("%H:%M:%S"),
            "field1": "Option H",
            "time_input": "May 2026 - Jan 2029",
            "location_input": "Site13|Site14",
            "month1": 5, "year1": 2026,
            "month2": 12, "year2": 2026,
            "month3": None, "year3": None,
            "month4": 1, "year4": 2029,
            "location1": "Site13", "location2": "Site14",
            "field4": "type1",
            "value1": -1.45, "value2": 0.85, "value3": 4.30, "value4": -3.70, "value5": 1.95
        }
    ]
    # Add calculated fields to each row dict before creating DataFrame
    for row in rows:
        sort_key = calculate_date_sort_key(row)
        row['_date_sort_key'] = sort_key
        row['_date_summary'] = get_date_summary(row)
    
    return pd.DataFrame(rows)

# ----------------------------
# Column definitions for AG Grid
# ----------------------------
def make_column_defs():
    number_cols = ["month1","year1","month2","year2","month3","year3","month4","year4","value1","value2","value3","value4","value5"]
    base_cols = [
        {"headerName": "Time", "field": "time", "editable": True, "width": 85, "sortable": True},
        {"headerName": "Field1", "field": "field1", "editable": True, "minWidth": 90, "sortable": True},
        {
            "headerName": "Time Input", 
            "field": "time_input", 
            "editable": True, 
            "minWidth": 140,
            "sortable": True,
            "comparator": {"function": "customDateComparator"}
        },
        {
            "headerName": "Location Input", 
            "field": "location_input", 
            "editable": True, 
            "minWidth": 140,
            "sortable": True
        },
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
            "headerName": "Field4",
            "field": "field4",
            "editable": True,
            "cellEditor": "agSelectCellEditor",
            "cellEditorParams": {
                "values": ["type1", "type2", "type3"]
            },
            "width": 80,
            "sortable": True
        },
        {"headerName": "Value1", "field": "value1", "editable": True, "type": ["rightAligned","numericColumn"], "width": 80},
        {"headerName": "Value2", "field": "value2", "editable": True, "type": ["rightAligned","numericColumn"], "width": 80},
        {"headerName": "Value3", "field": "value3", "editable": True, "type": ["rightAligned","numericColumn"], "width": 80},
        {"headerName": "Value4", "field": "value4", "editable": True, "type": ["rightAligned","numericColumn"], "width": 80},
        {"headerName": "Value5", "field": "value5", "editable": True, "type": ["rightAligned","numericColumn"], "width": 80},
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

# ----------------------------
# Modal form for raw entry input
# ----------------------------
def raw_entry_modal():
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

# ----------------------------
# Build the app
# ----------------------------
app = Dash(__name__, external_stylesheets=[dbc.themes.FLATLY])
app.title = "Data Grid Template"
server = app.server

# Add custom CSS for alternating row colors (Excel-style)
app.index_string = '''
<!DOCTYPE html>
<html>
    <head>
        {%metas%}
        <title>{%title%}</title>
        {%favicon%}
        {%css%}
        <style>
            /* Excel-style alternating row colors */
            .ag-theme-quartz .ag-row-even {
                background-color: #E8F4FD !important;
            }
            .ag-theme-quartz .ag-row-odd {
                background-color: #FFFFFF !important;
            }
            .ag-theme-quartz .ag-row-hover {
                background-color: #D1E7F7 !important;
            }
            .ag-theme-quartz .ag-row-selected {
                background-color: #B3D9F0 !important;
            }
            /* Ensure text remains readable */
            .ag-theme-quartz .ag-row {
                color: #333333;
            }
            /* Header styling to match */
            .ag-theme-quartz .ag-header {
                background-color: #4A90C2;
                color: white;
                font-weight: bold;
            }
            .ag-theme-quartz .ag-header-cell {
                background-color: #4A90C2;
                color: white;
            }
        </style>
    </head>
    <body>
        {%app_entry%}
        <footer>
            {%config%}
            {%scripts%}
            {%renderer%}
        </footer>
    </body>
</html>
'''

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
                dbc.Col(dbc.Button("Adding Raw Entry", id="btn-open-raw-modal", color="info", className="ms-2"), width="auto"),
                dbc.Col(dbc.Button("Export JSON", id="btn-export", color="secondary", className="ms-2"), width="auto"),
                dcc.Download(id="download-json"),
            ],
            className="my-2"
        ),
        # Smart Sort and Filter Controls
        dbc.Row(
            [
                dbc.Col(html.H6("Smart Date Sort:", className="mb-0"), width="auto"),
                dbc.Col(dbc.Button("📅 Earliest First", id="btn-sort-earliest", color="outline-primary", size="sm"), width="auto"),
                dbc.Col(dbc.Button("📅 Latest First", id="btn-sort-latest", color="outline-primary", size="sm"), width="auto"),
                dbc.Col(
                    dbc.Badge(
                        id="sort-status",
                        children="Earliest first",
                        color="light",
                        text_color="dark",
                        className="ms-2"
                    ),
                    width="auto"
                ),
                dbc.Col(html.H6("Location Filter:", className="mb-0 ms-4"), width="auto"),
                dbc.Col(
                    dcc.Dropdown(
                        id="location-filter",
                        options=[
                            {"label": "LocationA", "value": "LocationA"},
                            {"label": "LocationB", "value": "LocationB"},
                            {"label": "Site1", "value": "Site1"},
                            {"label": "Site10", "value": "Site10"},
                            {"label": "Site11", "value": "Site11"},
                            {"label": "Site12", "value": "Site12"},
                            {"label": "Site13", "value": "Site13"},
                            {"label": "Site14", "value": "Site14"},
                            {"label": "Site2", "value": "Site2"},
                            {"label": "Site3", "value": "Site3"},
                            {"label": "Site4", "value": "Site4"},
                            {"label": "Site5", "value": "Site5"},
                            {"label": "Site6", "value": "Site6"},
                            {"label": "Site7", "value": "Site7"},
                            {"label": "Site8", "value": "Site8"},
                            {"label": "Site9", "value": "Site9"}
                        ],
                        value=[],
                        multi=True,
                        placeholder="Filter by locations...",
                        style={"minWidth": "200px"}
                    ),
                    width=3
                ),
                dbc.Col(
                    dbc.Badge(
                        id="filter-status",
                        children="All locations",
                        color="info",
                        className="ms-2"
                    ),
                    width="auto"
                ),
            ],
            className="mb-2 align-items-center"
        ),
        dcc.Store(id="store", data=store0),
        dcc.Store(id="validation-errors", data=[]),
        dcc.Store(id="prepopulated-data", data={}),
        dcc.Store(id="sort-state", data={"mode": "earliest"}),
        dcc.Store(id="location-filter-data", data=[]),
        dcc.Store(id="location-update-trigger", data=0),
        dag.AgGrid(
            id="grid",
            columnDefs=make_column_defs(),
            rowData=store0,
            defaultColDef={
                "sortable": True,
                "resizable": True,
                "filter": False,
                "floatingFilter": False,
                "editable": True,
            },
            dashGridOptions={
                "animateRows": True,
                "rowSelection": "single",
                "suppressMenuHide": True,
                "readOnlyEdit": False,
                "enableFilter": False,
                "floatingFilter": False,
                "suppressColumnVirtualisation": True,
                "onGridReady": {
                    "function": """function(params) {
                        // Custom date comparator for Time Input column
                        window.customDateComparator = function(valueA, valueB) {
                            function parseTimeInput(input) {
                                if (!input) return [999999, 999999, 999999, 999999];
                                
                                const monthMap = {
                                    'jan': 1, 'feb': 2, 'mar': 3, 'apr': 4, 'may': 5, 'jun': 6,
                                    'jul': 7, 'aug': 8, 'sep': 9, 'oct': 10, 'nov': 11, 'dec': 12
                                };
                                
                                const text = input.toLowerCase();
                                const years = text.match(/\\b(20\\d{2})\\b/g) || [];
                                const dates = [999999, 999999, 999999, 999999];
                                
                                let yearIndex = 0;
                                for (const [month, num] of Object.entries(monthMap)) {
                                    if (text.includes(month) && yearIndex < years.length) {
                                        dates[yearIndex] = parseInt(years[yearIndex]) * 100 + num;
                                        yearIndex++;
                                    }
                                }
                                
                                return dates;
                            }
                            
                            const datesA = parseTimeInput(valueA);
                            const datesB = parseTimeInput(valueB);
                            
                            for (let i = 0; i < 4; i++) {
                                if (datesA[i] !== datesB[i]) {
                                    return datesA[i] - datesB[i];
                                }
                            }
                            return 0;
                        };
                    }"""
                }
            },
            style={"height": "70vh", "width": "100%"},
            className="ag-theme-quartz",
        ),
        add_row_modal(),
        raw_entry_modal(),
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

@app.callback(
    Output("raw-modal", "is_open"),
    [Input("btn-open-raw-modal", "n_clicks"), Input("btn-raw-cancel", "n_clicks"), Input("btn-raw-process", "n_clicks")],
    [State("raw-modal", "is_open")],
    prevent_initial_call=True
)
def toggle_raw_modal(open_clicks, cancel_clicks, process_clicks, is_open):
    if ctx.triggered_id in ("btn-open-raw-modal", "btn-raw-cancel", "btn-raw-process"):
        return not is_open
    return is_open

@app.callback(
    [Output("add-modal", "is_open", allow_duplicate=True),
     Output("store", "data", allow_duplicate=True),
     Output("grid", "rowData", allow_duplicate=True),
     Output("prepopulated-data", "data"),
     Output("validation-errors", "data"),
     Output("debug", "children", allow_duplicate=True)],
    Input("btn-raw-process", "n_clicks"),
    [State("raw-text-input", "value"),
     State("store", "data")],
    prevent_initial_call=True
)
def process_raw_entry_callback(n_clicks, raw_text, current_data):
    """Process raw entry and either add to grid or open manual entry modal"""
    if not n_clicks or not raw_text:
        return no_update, no_update, no_update, no_update, no_update, no_update
    
    # Process the raw text
    parsed_data, success, error_fields = process_raw_entry(raw_text)
    
    if success:
        # Success - add directly to the grid
        if current_data is None:
            current_data = []
        
        # Add calculated fields to parsed data
        parsed_data['_date_sort_key'] = calculate_date_sort_key(parsed_data)
        parsed_data['_date_summary'] = get_date_summary(parsed_data)
        
        current_data.append(parsed_data)
        debug_msg = "Raw entry processed successfully and added to grid."
        
        return False, current_data, current_data, {}, [], debug_msg
    else:
        # Failure - open manual entry modal with pre-populated data and errors
        debug_msg = f"Raw entry partially processed. Manual entry required for fields: {', '.join(error_fields)}"
        
        return True, no_update, no_update, parsed_data, error_fields, debug_msg

@app.callback(
    [Output("inp-time", "value"),
     Output("inp-field1", "value"),
     Output("inp-time-input", "value"),
     Output("inp-location-input", "value"),
     Output("inp-field4", "value"),
     Output("inp-value1", "value"),
     Output("inp-value2", "value"),
     Output("inp-value3", "value"),
     Output("inp-value4", "value"),
     Output("inp-value5", "value"),
     Output("validation-alert", "children"),
     Output("validation-alert", "is_open")],
    [Input("prepopulated-data", "data"),
     Input("validation-errors", "data"),
     Input("btn-open-modal", "n_clicks")],
    prevent_initial_call=True
)
def update_form_inputs(prepopulated_data, validation_errors, manual_open_clicks):
    """Update form inputs with prepopulated data and show validation alerts"""
    
    # If modal was opened manually (not from raw entry), clear everything
    if ctx.triggered_id == "btn-open-modal":
        return ("", "", "", "", "type1", None, None, None, None, None, "", False)
    
    # If we have prepopulated data, use it
    if prepopulated_data:
        alert_text = ""
        alert_open = False
        
        if validation_errors:
            alert_text = f"Please manually fill in the following fields that could not be parsed: {', '.join(validation_errors)}"
            alert_open = True
        
        return (
            prepopulated_data.get("time", ""),
            prepopulated_data.get("field1", ""),
            prepopulated_data.get("time_input", ""),
            prepopulated_data.get("location_input", ""),
            prepopulated_data.get("field4", "type1"),
            prepopulated_data.get("value1"),
            prepopulated_data.get("value2"),
            prepopulated_data.get("value3"),
            prepopulated_data.get("value4"),
            prepopulated_data.get("value5"),
            alert_text,
            alert_open
        )
    
    # No change
    return no_update, no_update, no_update, no_update, no_update, no_update, no_update, no_update, no_update, no_update, no_update, no_update

# Callback to clear prepopulated data after successful save
@app.callback(
    [Output("prepopulated-data", "data", allow_duplicate=True),
     Output("validation-errors", "data", allow_duplicate=True)],
    Input("btn-save", "n_clicks"),
    prevent_initial_call=True
)
def clear_prepopulated_data(n_clicks):
    """Clear prepopulated data and validation errors after successful save"""
    if n_clicks:
        return {}, []
    return no_update, no_update

# Callback to clear raw text input when modal opens
@app.callback(
    Output("raw-text-input", "value"),
    Input("btn-open-raw-modal", "n_clicks"),
    prevent_initial_call=True
)
def clear_raw_text_input(n_clicks):
    """Clear raw text input when modal opens"""
    if n_clicks:
        return ""
    return no_update

# Callback to populate location filter options
@app.callback(
    Output("location-filter", "options"),
    [Input("store", "data"),
     Input("location-update-trigger", "data")]
)
def update_location_filter_options(data, trigger):
    """Extract all unique locations from location1 and location2 fields"""
    if not data:
        return []
    
    locations = set()
    for row in data:
        loc1 = row.get("location1", "").strip()
        loc2 = row.get("location2", "").strip()
        
        if loc1:
            locations.add(loc1)
        if loc2:
            locations.add(loc2)
    
    # Sort locations alphabetically
    sorted_locations = sorted(locations)
    
    # Create dropdown options
    options = [{"label": loc, "value": loc} for loc in sorted_locations]
    
    return options

# Callback for smart sort and location filter
@app.callback(
    [Output("sort-state", "data"),
     Output("sort-status", "children"),
     Output("filter-status", "children"),
     Output("grid", "rowData", allow_duplicate=True)],
    [Input("btn-sort-earliest", "n_clicks"),
     Input("btn-sort-latest", "n_clicks"),
     Input("location-filter", "value")],
    [State("store", "data"),
     State("sort-state", "data")],
    prevent_initial_call=True
)
def update_sort_and_filter(earliest_clicks, latest_clicks, selected_locations, data, sort_state):
    """Handle smart sorting and location filtering of data"""
    if not data:
        return sort_state, "No data", "No data", []
    
    # Determine which button was clicked or if data changed
    triggered_id = ctx.triggered_id if ctx.triggered else None
    current_mode = sort_state.get("mode", "earliest")
    
    # Update sort mode based on button clicks
    if triggered_id == "btn-sort-earliest":
        new_mode = "earliest"
    elif triggered_id == "btn-sort-latest":
        new_mode = "latest"
    else:
        # Data changed or filter changed, maintain current sort mode
        new_mode = current_mode
    
    # Apply location filter first
    if selected_locations:
        filtered_data = []
        for row in data:
            loc1 = row.get("location1", "")
            loc2 = row.get("location2", "")
            # Include row if either location1 or location2 matches any selected location
            if loc1 in selected_locations or loc2 in selected_locations:
                filtered_data.append(row)
        filter_status = f"Showing {len(selected_locations)} location(s)"
    else:
        filtered_data = data
        filter_status = "All locations"
    
    # Sort the filtered data based on mode
    if new_mode == "earliest":
        # Sort by date key, earliest first
        sorted_data = sorted(filtered_data, key=lambda x: x.get('_date_sort_key', (999999, 999999, 999999, 999999)))
        status_msg = "Earliest first"
    else:  # latest
        # Sort by date key, latest first (reverse)
        sorted_data = sorted(filtered_data, key=lambda x: x.get('_date_sort_key', (999999, 999999, 999999, 999999)), reverse=True)
        status_msg = "Latest first"
    
    new_sort_state = {"mode": new_mode}
    
    return new_sort_state, status_msg, filter_status, sorted_data

# Callback to re-apply sort when store data changes
@app.callback(
    Output("grid", "rowData", allow_duplicate=True),
    Input("store", "data"),
    [State("sort-state", "data"),
     State("location-filter", "value")],
    prevent_initial_call=True
)
def update_grid_on_data_change(data, sort_state, selected_locations):
    """Re-apply current sort and filter when store data changes"""
    if not data:
        return []
    
    current_mode = sort_state.get("mode", "earliest")
    
    # Apply location filter first
    if selected_locations:
        filtered_data = []
        for row in data:
            loc1 = row.get("location1", "")
            loc2 = row.get("location2", "")
            # Include row if either location1 or location2 matches any selected location
            if loc1 in selected_locations or loc2 in selected_locations:
                filtered_data.append(row)
    else:
        filtered_data = data
    
    # Sort the filtered data based on current mode
    if current_mode == "earliest":
        # Sort by date key, earliest first
        sorted_data = sorted(filtered_data, key=lambda x: x.get('_date_sort_key', (999999, 999999, 999999, 999999)))
    else:  # latest
        # Sort by date key, latest first (reverse)
        sorted_data = sorted(filtered_data, key=lambda x: x.get('_date_sort_key', (999999, 999999, 999999, 999999)), reverse=True)
    
    return sorted_data

# Callback to parse time and location inputs automatically
@app.callback(
    [Output("inp-month1", "data"),
     Output("inp-year1", "data"),
     Output("inp-month2", "data"),
     Output("inp-year2", "data"),
     Output("inp-month3", "data"),
     Output("inp-year3", "data"),
     Output("inp-month4", "data"),
     Output("inp-year4", "data"),
     Output("inp-location1", "data"),
     Output("inp-location2", "data")],
    [Input("inp-time-input", "value"),
     Input("inp-location-input", "value")],
    prevent_initial_call=True
)
def parse_inputs(time_input_value, location_input_value):
    """Automatically parse time input and location input to populate hidden fields"""
    # Parse time input
    time_parsed = parse_time_input(time_input_value)
    
    # Parse location input  
    location_parsed = parse_location_input(location_input_value)
    
    return (
        time_parsed["month1"],
        time_parsed["year1"],
        time_parsed["month2"],
        time_parsed["year2"],
        time_parsed["month3"],
        time_parsed["year3"],
        time_parsed["month4"],
        time_parsed["year4"],
        location_parsed["location1"],
        location_parsed["location2"]
    )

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

def parse_time_input(time_input):
    """
    Parse time input string to extract month/year information.
    
    This is a dummy parser. In a real application, you would implement
    proper parsing logic for various time input formats.
    
    Args:
        time_input: String like "Jan 2026 - Dec 2026" or "Q1 2026 - Q2 2027"
    
    Returns:
        dict with month1, year1, month2, year2, month3, year3, month4, year4
    """
    if not time_input or not time_input.strip():
        return {
            "month1": None, "year1": None,
            "month2": None, "year2": None,
            "month3": None, "year3": None,
            "month4": None, "year4": None,
        }
    
    # Default values
    parsed = {
        "month1": None, "year1": None,
        "month2": None, "year2": None,
        "month3": None, "year3": None,
        "month4": None, "year4": None,
    }
    
    try:
        # Simple example parsing: "Jan 2026 - Dec 2027"
        text = time_input.strip().lower()
        
        # Extract years
        import re
        years = re.findall(r'\b(20\d{2})\b', text)
        
        # Map month names to numbers
        month_map = {
            'jan': 1, 'feb': 2, 'mar': 3, 'apr': 4, 'may': 5, 'jun': 6,
            'jul': 7, 'aug': 8, 'sep': 9, 'oct': 10, 'nov': 11, 'dec': 12
        }
        
        # Extract months
        months = []
        for month_name, month_num in month_map.items():
            if month_name in text:
                months.append(month_num)
        
        # Simple logic: assign first year/month to month1/year1, etc.
        if years and months:
            if len(years) >= 1:
                parsed["year1"] = int(years[0])
            if len(months) >= 1:
                parsed["month1"] = months[0]
            if len(years) >= 2:
                parsed["year2"] = int(years[1])
            elif len(years) >= 1:
                parsed["year2"] = int(years[0])  # Same year
            if len(months) >= 2:
                parsed["month2"] = months[1]
            elif "dec" in text and len(months) >= 1:
                parsed["month2"] = 12  # End of year
                
        # If format suggests a range across multiple years
        if len(years) > 1:
            parsed["year3"] = int(years[1]) if len(years) > 1 else None
            parsed["month3"] = 1  # Start of second year
            if "dec" in text:
                parsed["year4"] = int(years[-1])
                parsed["month4"] = 12
                
    except Exception:
        # If parsing fails, return defaults
        pass
    
    return parsed

def parse_location_input(location_input):
    """
    Parse location input string to extract location1 and location2.
    
    This is a dummy parser. In a real application, you would implement
    proper parsing logic for various location input formats.
    
    Args:
        location_input: String like "Site1/Site2" or "Location A - Location B"
    
    Returns:
        dict with location1 and location2
    """
    if not location_input or not location_input.strip():
        return {"location1": "", "location2": ""}

    
    try:
        # Simple parsing: split by common delimiters
        text = location_input.strip()
        
        # Try different delimiters
        for delimiter in ['/', '-', ',', '|']:
            if delimiter in text:
                parts = [p.strip() for p in text.split(delimiter, 1)]
                if len(parts) >= 2:
                    return {
                        "location1": parts[0],
                        "location2": parts[1]
                    }
        
        # If no delimiter found, put everything in location1
        return {
            "location1": text,
            "location2": ""
        }
        
    except Exception:
        return {"location1": "", "location2": ""}

def process_raw_entry(raw_text):
    """
    Process raw text input and return (data_dict, success_flag, error_fields)
    
    This is a placeholder function. In a real application, you would implement
    your specific parsing logic here (e.g., parsing CSV, JSON, natural language, etc.)
    
    Returns:
        - data_dict: Dictionary with field names as keys and parsed values
        - success_flag: Boolean indicating if parsing was completely successful
        - error_fields: List of field names that couldn't be parsed or were None
    """
    if not raw_text or not raw_text.strip():
        return {}, False, ["time", "field1", "time_input", "location_input"]
    
    # Example parsing logic - you can customize this based on your needs
    data = {
        "time": None,
        "field1": None,
        "time_input": None,
        "location_input": None,
        "month1": None,
        "year1": None,
        "month2": None,
        "year2": None,
        "month3": None,
        "year3": None,
        "month4": None,
        "year4": None,
        "location1": None,
        "location2": None,
        "field4": None,
        "value1": None,
        "value2": None,
        "value3": None,
        "value4": None,
        "value5": None,
    }
    
    error_fields = []
    
    try:
        # Simple example: try to parse as comma-separated values
        lines = [line.strip() for line in raw_text.strip().split('\n') if line.strip()]
        
        if lines:
            # Try to extract some basic information
            first_line = lines[0]
            parts = [p.strip() for p in first_line.split(',')]
            
            # Example parsing - customize based on your raw data format
            if len(parts) >= 1:
                data["field1"] = parts[0] if parts[0] else None
            if len(parts) >= 2:
                data["time_input"] = parts[1] if parts[1] else None
            if len(parts) >= 3:
                data["location_input"] = parts[2] if parts[2] else None
                
            # Try to parse numeric values
            for i, part in enumerate(parts):
                try:
                    val = float(part)
                    if i == 3:
                        data["value1"] = val
                    elif i == 4:
                        data["value2"] = val
                    elif i == 5:
                        data["value3"] = val
                    elif i == 6:
                        data["value4"] = val
                    elif i == 7:
                        data["value5"] = val
                except ValueError:
                    pass
            
            # Set time to current time
            data["time"] = datetime.now().strftime("%H:%M:%S")
            data["field4"] = "type1"  # Default value
    
    except Exception:
        # If parsing fails, most fields will be None
        pass
    
    # Check for None/missing values
    for key, value in data.items():
        if value is None and key in ["time", "field1", "time_input", "location_input"]:
            error_fields.append(key)
    
    # Success if no critical fields are missing
    success_flag = len(error_fields) == 0
    
    return data, success_flag, error_fields

@app.callback(
    Output("store", "data"),
    Output("debug", "children"),
    Output("location-update-trigger", "data"),
    Input("btn-save", "n_clicks"),
    Input("grid", "cellValueChanged"),
    State("store", "data"),
    # Form fields
    State("inp-time", "value"),
    State("inp-field1", "value"),
    State("inp-time-input", "value"),
    State("inp-location-input", "value"),
    State("inp-month1", "data"),
    State("inp-year1", "data"),
    State("inp-month2", "data"),
    State("inp-year2", "data"),
    State("inp-month3", "data"),
    State("inp-year3", "data"),
    State("inp-month4", "data"),
    State("inp-year4", "data"),
    State("inp-location1", "data"),
    State("inp-location2", "data"),
    State("inp-field4", "value"),
    State("inp-value1", "value"),
    State("inp-value2", "value"),
    State("inp-value3", "value"),
    State("inp-value4", "value"),
    State("inp-value5", "value"),
    State("location-update-trigger", "data"),
    prevent_initial_call=True
)
def update_store(save_clicks, cell_change, data,
                 time_val, field1, time_input, location_input, m1, y1, m2, y2, m3, y3, m4, y4, loc1, loc2, field4, value1, value2, value3, value4, value5, location_trigger):
    """
    Two pathways:
    - Modal "Add Row" (btn-save): append clean row to store
    - Inline cell edit (cellValueChanged): update the corresponding row/field
    """
    if data is None:
        data = []

    debug_msg = ""
    location_updated = False
    new_trigger = location_trigger if location_trigger is not None else 0

    # Inline edit pathway
    if ctx.triggered_id == "grid":
        try:
            # cell_change comes as a list, get the first item
            if cell_change and len(cell_change) > 0:
                change_event = cell_change[0]
                if "data" in change_event and "colId" in change_event:
                    row = change_event["data"]
                    col = change_event["colId"]
                # Coerce types for numeric columns
                if col in {"month1","year1","month2","year2","month3","year3","month4","year4"}:
                    row[col] = _clean_int(row.get(col))
                elif col in {"value1","value2","value3","value4","value5"}:
                    row[col] = _clean_float(row.get(col))

                # Use rowIndex from the change event for reliable row identification
                idx = change_event.get("rowIndex", 0)
                
                # Make sure the index is valid
                if idx >= len(data):
                    data.append(row)
                    idx = len(data) - 1

                # If a date field was edited, recalculate sort fields
                if col in {"month1", "year1", "month2", "year2", "month3", "year3", "month4", "year4"}:
                    row['_date_sort_key'] = calculate_date_sort_key(row)
                    row['_date_summary'] = get_date_summary(row)
                
                # If time_input was edited, reparse and update hidden date fields
                elif col == "time_input":
                    time_parsed = parse_time_input(row.get("time_input", ""))
                    row.update({
                        "month1": time_parsed["month1"],
                        "year1": time_parsed["year1"],
                        "month2": time_parsed["month2"],
                        "year2": time_parsed["year2"],
                        "month3": time_parsed["month3"],
                        "year3": time_parsed["year3"],
                        "month4": time_parsed["month4"],
                        "year4": time_parsed["year4"]
                    })
                    row['_date_sort_key'] = calculate_date_sort_key(row)
                    row['_date_summary'] = get_date_summary(row)
                
                # If location_input was edited, reparse and update hidden location fields
                elif col == "location_input":
                    location_input_val = row.get("location_input", "")
                    location_parsed = parse_location_input(location_input_val)
                    row.update({
                        "location1": location_parsed["location1"],
                        "location2": location_parsed["location2"]
                    })
                    location_updated = True
                
                data[idx] = row
                debug_msg = f'Edited {col} on row {idx}.'
        except Exception as e:
            debug_msg = f"Edit error: {e}"

    # Add row via modal
    if ctx.triggered_id == "btn-save":
        # Parse time and location inputs if needed
        if time_input:
            time_parsed = parse_time_input(time_input)
            m1, y1, m2, y2, m3, y3, m4, y4 = (
                time_parsed["month1"], time_parsed["year1"],
                time_parsed["month2"], time_parsed["year2"],
                time_parsed["month3"], time_parsed["year3"],
                time_parsed["month4"], time_parsed["year4"]
            )
        
        if location_input:
            location_parsed = parse_location_input(location_input)
            loc1, loc2 = location_parsed["location1"], location_parsed["location2"]
        
        new_row = {
            "time": time_val if time_val else datetime.now().strftime("%H:%M:%S"),
            "field1": (field1 or "").strip(),
            "time_input": (time_input or "").strip(),
            "location_input": (location_input or "").strip(),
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
            "field4": (field4 or "type1"),
            "value1": _clean_float(value1),
            "value2": _clean_float(value2),
            "value3": _clean_float(value3),
            "value4": _clean_float(value4),
            "value5": _clean_float(value5),
        }
        
        # Add calculated fields
        new_row['_date_sort_key'] = calculate_date_sort_key(new_row)
        new_row['_date_summary'] = get_date_summary(new_row)
        
        data.append(new_row)
        debug_msg = "Added new row." if not debug_msg else debug_msg + " Added new row."
        location_updated = True  # New rows add locations

    # Increment trigger if locations were updated
    if location_updated:
        new_trigger = new_trigger + 1
    
    return data, debug_msg, new_trigger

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
