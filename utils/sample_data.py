"""
Sample data generation for the Dash AG Grid application.

Contains the initial dataset with various date combinations and locations.
"""

from datetime import datetime
import pandas as pd
from .data_processing import calculate_date_sort_key, get_date_summary


def sample_data():
    """Generate sample data with various date combinations."""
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
