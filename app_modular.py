"""
Main application file for the modularized Dash AG Grid application.

This is the reorganized version that imports components and utilities from separate modules.
"""

from dash import Dash, html, dcc
import dash_bootstrap_components as dbc
import dash_ag_grid as dag

# Import custom modules
from components.grid import make_column_defs
from components.modals import add_row_modal, raw_entry_modal
from utils.sample_data import sample_data
from callbacks.modal_callbacks import register_modal_callbacks
from callbacks.grid_callbacks import register_grid_callbacks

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

# Register all callbacks
register_modal_callbacks(app)
register_grid_callbacks(app)

if __name__ == "__main__":
    app.run_server(debug=True, host="0.0.0.0", port=8050)
