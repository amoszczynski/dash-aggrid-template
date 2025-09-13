"""
Modal-related callback functions.

This module contains callbacks for managing modal dialogs including:
- Toggle modal visibility
- Handle form data and validation
- Process raw entry data
"""

from dash import Output, Input, State, ctx, no_update
from datetime import datetime
from utils.data_processing import (
    calculate_date_sort_key, 
    get_date_summary, 
    parse_time_input, 
    parse_location_input, 
    process_raw_entry,
    _clean_int,
    _clean_float
)


def register_modal_callbacks(app):
    """Register all modal-related callbacks."""
    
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
