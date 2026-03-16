import urllib.parse

# SQL Server connection
ODBC_CONNECTION_STRING = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=localhost;"
    "DATABASE=nlkart_db;"
    "Trusted_Connection=yes"
)

# SQLAlchemy connection string
params = urllib.parse.quote_plus(ODBC_CONNECTION_STRING)
SQLALCHEMY_DATABASE_URI = f"mssql+pyodbc:///?odbc_connect={params}"

# Flask settings
SECRET_KEY = "nlkart-demo-secret-key-2026"
DEBUG = True

# CORS
CORS_ORIGINS = ["http://localhost:5174"]
