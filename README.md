# Business Intelligence Platform - Project Documentation

This document summarizes the complete implementation of the Python-based BI Platform, built using Django, Pandas, Plotly, and SQLAlchemy.

---

## 1. Project Initialization & Architecture
*   **Environment Setup**: Initialized a Django project named `config` and created a modular application structure:
    *   `users`: Authentication and Role-Based Access Control (RBAC).
    *   `datasource`: Management of data inputs (CSV, Excel, SQL, API).
    *   `etl`: Extraction, Transformation, and Loading pipeline.
    *   `quality`: Data validation and cleaning.
    *   `analytics`: KPI engine and AI-driven suggestions.
    *   `dashboard`: Visualization engine using Plotly.
    *   `reports`: PDF report generation.
*   **Data Warehouse**: Configured a separate SQLite database (`warehouse.db`) to serve as the data warehouse, isolated from the application's operational database.

## 2. Module 1: Data Source Manager
*   **Multi-Source Support**: Developed a dynamic system to handle:
    *   **Files**: CSV and Excel uploads.
    *   **Databases**: Connection strings for SQL databases (e.g., PostgreSQL, SQLite).
    *   **APIs**: Fetching JSON data from external REST endpoints.
*   **Dynamic UI**: Implemented JavaScript-driven forms that toggle fields based on the selected source type.
*   **Data Preview**: Built a preview engine that reads the first 10 rows of any source using Pandas and displays them in a formatted table.

## 3. Module 2: ETL Engine & Quality Control
*   **Robust Extraction**: 
    *   Implemented automatic CSV separator detection.
    *   Added automatic **BOM (Byte Order Mark) removal** and column name cleaning (stripping spaces, lowercase conversion).
*   **Quality Checking**: Created a validation layer that detects:
    *   Missing values (Nulls).
    *   Duplicate rows.
    *   Numerical outliers using Z-score detection.
*   **Loading**: Automated the creation of "Fact Tables" in the warehouse database based on the source name.

## 4. Module 3: KPI Engine & AI Suggestions
*   **Heuristic Suggestions**: Developed logic to analyze column names (e.g., "revenue", "sales") and automatically suggest metrics like "Total Revenue" (Sum) or "Average Profit".
*   **Auto-Calculation**: Integrated the engine to calculate these values immediately after the ETL process.

## 5. Module 4: Dashboard Builder
*   **Visualizations**: Integrated **Plotly** to support multiple chart types: Bar, Line, Pie, Scatter, and Heatmap.
*   **Interactive Config**:
    *   Implemented a widget system where users can map X and Y axes to warehouse columns.
    *   **Dynamic Dropdowns**: Created a JavaScript utility that fetches real column names from the warehouse so users don't have to type them manually.
*   **CRUD Operations**: Full support for creating, updating, and deleting both dashboards and individual widgets.

## 6. Module 5: Advanced Collaboration & Sharing
*   **RBAC (Role-Based Access Control)**:
    *   Roles: **Administrator**, **Analyst**, and **Viewer**.
    *   Permissions: Restricted sensitive operations (like data uploads) to Admin/Analyst roles using custom decorators.
*   **Google-style Sharing**:
    *   Implemented a Many-to-Many sharing system for Data Sources and Dashboards.
    *   Unified list views showing both "Owned" and "Shared" resources with distinct color badges.
*   **Signup with Roles**: Added a registration page allowing users to select their initial role for testing purposes.

## 7. Module 6: Reporting & Utility
*   **PDF Reporting**: Integrated **ReportLab** to generate professional PDF summaries of datasets, including metadata and data tables.
*   **Browser Print**: Added a CSS-optimized print functionality for dashboards.
*   **Data Merging**: 
    *   **Append Mode**: Stacks datasets vertically (ideal for similar monthly reports like Rabat.csv and Agadir.csv).
    *   **Join Mode**: Merges datasets horizontally based on a common key (like 'id' or 'agence').

---

## Technical Stack
*   **Backend**: Python 3.13, Django 6.0
*   **Data Processing**: Pandas, NumPy
*   **Visualization**: Plotly Express
*   **Database Connectivity**: SQLAlchemy
*   **Reporting**: ReportLab
*   **Task Queue**: Celery & Redis (Architecture ready)
