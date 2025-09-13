# Dash AG Grid Template - Modular Version

A modular, maintainable Dash application with AG Grid for data entry and management.

## Features

- **Editable AG Grid** with inline editing
- **Modal forms** for structured data entry
- **Raw text processing** with intelligent parsing
- **Smart date sorting** and location filtering
- **Dynamic location filter** that updates automatically
- **Excel-style row colors** and professional appearance
- **JSON export** functionality
- **Modular architecture** for easy maintenance and scaling

## Project Structure

```
├── app.py                 # Original monolithic app (for reference)
├── app_modular.py         # New modular main application
├── README.md             # This documentation
├── callbacks/            # Callback functions organized by feature
│   ├── __init__.py
│   ├── grid_callbacks.py     # Grid data management and sorting
│   └── modal_callbacks.py    # Modal form handling and validation
├── components/           # UI components
│   ├── __init__.py
│   ├── grid.py              # AG Grid configuration and column definitions
│   └── modals.py            # Modal dialog components
├── config/               # Configuration and settings
│   ├── __init__.py
│   └── settings.py          # App-wide configuration constants
└── utils/                # Utility functions
    ├── __init__.py
    ├── data_processing.py   # Data parsing, cleaning, and processing
    └── sample_data.py       # Sample data generation
```

## Installation

```bash
pip install dash dash-ag-grid dash-bootstrap-components pandas
```

## Running the Application

### Run the Modular Version (Recommended)
```bash
python app_modular.py
```

### Run the Original Version
```bash
python app.py
```

The application will be available at `http://localhost:8050`

## Key Components

### Main Application (`app_modular.py`)
- Orchestrates all components and modules
- Defines the main layout
- Registers callback functions
- Contains custom CSS styling

### Callbacks (`callbacks/`)
- **`modal_callbacks.py`**: Handles modal form interactions, validation, and raw text processing
- **`grid_callbacks.py`**: Manages grid data updates, sorting, filtering, and export functionality

### Components (`components/`)
- **`grid.py`**: AG Grid column definitions and configuration
- **`modals.py`**: Modal dialog UI components for data entry

### Utilities (`utils/`)
- **`data_processing.py`**: Core data processing functions including date parsing, location parsing, and data cleaning
- **`sample_data.py`**: Generates sample data for the application

### Configuration (`config/`)
- **`settings.py`**: Centralized configuration constants for easy customization

## Key Features Explained

### Smart Date Sorting
- Uses hierarchical date sorting (date1, date2, date3, date4)
- Converts dates to YYYYMM format for proper chronological ordering
- Handles missing dates gracefully

### Dynamic Location Filtering
- Automatically extracts unique locations from data
- Updates filter options when new locations are added via inline editing
- Supports filtering by multiple locations simultaneously

### Inline Editing with Auto-parsing
- Edit "Time Input" cells to automatically update hidden date fields
- Edit "Location Input" cells to automatically update hidden location fields
- Maintains data consistency across related fields

### Raw Text Processing
- Processes comma-separated raw text input
- Attempts to auto-populate form fields
- Falls back to manual entry with pre-populated data for failed parsing

## Benefits of Modular Architecture

1. **Maintainability**: Easy to locate and modify specific functionality
2. **Scalability**: Simple to add new features without affecting existing code
3. **Testability**: Individual modules can be tested in isolation
4. **Reusability**: Components can be reused across different parts of the application
5. **Team Development**: Multiple developers can work on different modules simultaneously
6. **Code Organization**: Clear separation of concerns and logical grouping

## Customization

### Styling
- Modify `ROW_COLORS` and `HEADER_COLORS` in `config/settings.py`
- Update the CSS in `app_modular.py` for advanced styling

### Data Processing
- Customize parsing logic in `utils/data_processing.py`
- Add new field types or validation rules

### UI Components
- Modify grid columns in `components/grid.py`
- Update modal forms in `components/modals.py`

## Migration from Original App

The original `app.py` file remains unchanged for reference. The new modular version (`app_modular.py`) provides the same functionality but with improved organization:

- All callbacks are now organized into logical groups
- UI components are extracted into reusable functions
- Utility functions are centralized and documented
- Configuration is externalized for easy customization
