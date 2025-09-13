"""
Data processing and parsing utilities for the Dash AG Grid application.

Contains functions for:
- Date parsing and formatting
- Location parsing 
- Data cleaning and validation
- Date sorting calculations
"""

from datetime import datetime
import re


def _clean_int(v):
    """Clean and convert value to integer."""
    try:
        if v in ("", None):
            return None
        v2 = int(float(v))
        return v2
    except Exception:
        return None


def _clean_float(v):
    """Clean and convert value to float."""
    try:
        if v in ("", None):
            return None
        return float(v)
    except Exception:
        return None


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
