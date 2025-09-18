
# Streamlit Project Structure (Recommended for Larger Projects)

This README provides a comprehensive guide to organizing a scalable and maintainable Streamlit application.

## 📁 Project Structure

```
my_streamlit_project/
│
├── app.py                      # Main Streamlit app
├── requirements.txt            # Dependencies
├── README.md                   # Project documentation
│
├── config/                     # Configuration files (e.g., YAML, JSON)
│   └── settings.yaml
│
├── data/                       # Input datasets or static data
│   └── dataset.csv
│
├── assets/                     # Images, icons, logos, etc.
│   └── logo.png
│
├── modules/                    # Custom Python modules (functions, classes)
│   ├── __init__.py
│   └── utils.py
│
├── pages/                      # Multipage support (Streamlit ≥ 1.10)
│   ├── 1_Home.py
│   └── 2_Analytics.py
│
└── .streamlit/                 # Streamlit configuration folder
    └── config.toml
```

## 📄 File and Folder Descriptions

### `app.py`
Main entry point of your Streamlit application. This file initializes the app and handles navigation if not using multipage.

### `requirements.txt`
List of Python packages required to run the app. Generate it with:
```bash
pip freeze > requirements.txt
```

### `README.md`
Documentation for your project. Include setup instructions, usage, and project goals.

### `config/`
Contains configuration files such as `settings.yaml` or `config.json` to manage app settings, API keys, or environment variables.

### `data/`
Store input datasets, CSV files, or other static data used by your app.

### `assets/`
Images, icons, logos, or other media files used in the UI.

### `modules/`
Reusable Python modules and utility functions. Helps keep `app.py` clean and organized.

### `pages/`
Streamlit's multipage feature allows you to split your app into multiple files. Each file in this folder becomes a separate page in the sidebar.

### `.streamlit/config.toml`
Customize the appearance and behavior of your Streamlit app.

#### Example `config.toml`
```toml
[server]
headless = true
port = 8501
enableCORS = false

[theme]
base = "light"
primaryColor = "#4CAF50"
backgroundColor = "#FFFFFF"
secondaryBackgroundColor = "#F0F2F6"
textColor = "#262730"
font = "sans serif"

[browser]
gatherUsageStats = false
```

#### Description
- **`[server]`**: Controls server settings like port and CORS.
- **`[theme]`**: Customize the app's appearance with colors and fonts.
- **`[browser]`**: Manage browser-related settings like telemetry.

## 🧠 Tips
- Use virtual environments to manage dependencies.
- Keep sensitive data out of version control (e.g., use `.gitignore`).
- Modularize your code for better readability and maintenance.

## 🚀 Running the App
To start the app, run:
```bash
streamlit run app.py
```

Enjoy building with Streamlit! 🎉
