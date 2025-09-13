"""
Grid and data management callback functions.

This module contains callbacks for:
- Grid data updates and inline editing
- Sorting and filtering functionality
- Location filter management
- Data export functionality
"""

import json
from datetime import datetime
from dash import Output, Input, State, ctx, no_update

from utils.data_processing import (
    calculate_date_sort_key, 
    get_date_summary, 
    parse_time_input, 
    parse_location_input,
    _clean_int,
    _clean_float
)


def register_grid_callbacks(app):
    """Register all grid and data management callbacks."""
    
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
