"""
Configuration settings for the Dash AG Grid application.

Contains application-wide constants and configuration values.
"""

# Application settings
APP_TITLE = "Data Grid Template"
APP_DESCRIPTION = "Editable grid + modal input form. Template for data entry and management."
DEBUG_MODE = True
HOST = "0.0.0.0"
PORT = 8050

# Theme settings
BOOTSTRAP_THEME = "FLATLY"  # Available themes: BOOTSTRAP, CERULEAN, COSMO, etc.

# Grid settings
GRID_HEIGHT = "70vh"
GRID_THEME = "ag-theme-quartz"

# Excel-style row colors
ROW_COLORS = {
    "even": "#E8F4FD",
    "odd": "#FFFFFF", 
    "hover": "#D1E7F7",
    "selected": "#B3D9F0"
}

# Header colors
HEADER_COLORS = {
    "background": "#4A90C2",
    "text": "white"
}

# Default field values
DEFAULT_FIELD4_VALUE = "type1"
DEFAULT_FIELD4_OPTIONS = [
    {"label": "Type1", "value": "type1"},
    {"label": "Type2", "value": "type2"},
    {"label": "Type3", "value": "type3"},
]

# Date parsing settings
MONTH_MAP = {
    'jan': 1, 'feb': 2, 'mar': 3, 'apr': 4, 'may': 5, 'jun': 6,
    'jul': 7, 'aug': 8, 'sep': 9, 'oct': 10, 'nov': 11, 'dec': 12
}

# Location input delimiters
LOCATION_DELIMITERS = ['/', '-', ',', '|']

# Export settings
EXPORT_DATE_FORMAT = "%Y%m%d_%H%M%S"
