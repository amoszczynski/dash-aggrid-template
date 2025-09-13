"""
AG Grid configuration and column definitions.

Contains the grid setup, column definitions, and grid options.
"""

import dash_ag_grid as dag


def make_column_defs():
    """Create column definitions for the AG Grid."""
    number_cols = ["month1", "year1", "month2", "year2", "month3", "year3", 
                   "month4", "year4", "value1", "value2", "value3", "value4", "value5"]
    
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
        {"headerName": "Month1", "field": "month1", "editable": True, "type": "rightAligned", "hide": True},
        {"headerName": "Year1", "field": "year1", "editable": True, "type": "rightAligned", "hide": True},
        {"headerName": "Month2", "field": "month2", "editable": True, "type": "rightAligned", "hide": True},
        {"headerName": "Year2", "field": "year2", "editable": True, "type": "rightAligned", "hide": True},
        {"headerName": "Month3", "field": "month3", "editable": True, "type": "rightAligned", "hide": True},
        {"headerName": "Year3", "field": "year3", "editable": True, "type": "rightAligned", "hide": True},
        {"headerName": "Month4", "field": "month4", "editable": True, "type": "rightAligned", "hide": True},
        {"headerName": "Year4", "field": "year4", "editable": True, "type": "rightAligned", "hide": True},
        {"headerName": "Location1", "field": "location1", "editable": True, "minWidth": 110, "hide": True},
        {"headerName": "Location2", "field": "location2", "editable": True, "minWidth": 110, "hide": True},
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
        {"headerName": "Value1", "field": "value1", "editable": True, "type": ["rightAligned", "numericColumn"], "width": 80},
        {"headerName": "Value2", "field": "value2", "editable": True, "type": ["rightAligned", "numericColumn"], "width": 80},
        {"headerName": "Value3", "field": "value3", "editable": True, "type": ["rightAligned", "numericColumn"], "width": 80},
        {"headerName": "Value4", "field": "value4", "editable": True, "type": ["rightAligned", "numericColumn"], "width": 80},
        {"headerName": "Value5", "field": "value5", "editable": True, "type": ["rightAligned", "numericColumn"], "width": 80},
    ]

    # Add value parser for numeric columns to coerce input to number
    for col in base_cols:
        if col["field"] in number_cols:
            col.update({
                "valueParser": {"function": "return (params.newValue === '' || params.newValue == null) ? null : Number(params.newValue);"}
            })
    
    return base_cols


def create_ag_grid(store_data):
    """Create the AG Grid component with all configurations."""
    return dag.AgGrid(
        id="grid",
        columnDefs=make_column_defs(),
        rowData=store_data,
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
    )
