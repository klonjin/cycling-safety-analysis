"""
Configuration constants for Cycling Safety Analysis
"""
from pathlib import Path

# Project Paths
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
EXTERNAL_DATA_DIR = DATA_DIR / "external"
OUTPUT_DIR = PROJECT_ROOT / "output"
PLOTS_DIR = OUTPUT_DIR / "plots"
MATPLOTLIB_PLOTS_DIR = PLOTS_DIR / "matplotlib"
SEABORN_PLOTS_DIR = PLOTS_DIR / "seaborn"
REPORTS_DIR = OUTPUT_DIR / "reports"
DATA_EXPORT_DIR = OUTPUT_DIR / "data_export"

# Netherlands Geographic Bounds (for coordinate validation)
NETHERLANDS_BOUNDS = {
    "lat_min": 50.75,
    "lat_max": 53.70,
    "lng_min": 3.37,
    "lng_max": 7.09
}

# Severity Mapping (standardize to English categories)
SEVERITY_MAPPING = {
    # Dutch terms
    "dood": "fatal",
    "doden": "fatal",
    "dodelijk": "fatal",
    "zwaar gewond": "serious",
    "ernstig gewond": "serious",
    "licht gewond": "minor",
    "lichtgewond": "minor",
    "uitsluitend materiële schade": "property_only",
    "ums": "property_only",
    # English terms
    "fatal": "fatal",
    "death": "fatal",
    "fatality": "fatal",
    "serious": "serious",
    "severe": "serious",
    "minor": "minor",
    "slight": "minor",
    "light": "minor",
    "property damage only": "property_only",
    "property": "property_only"
}

# Weather Mapping
WEATHER_MAPPING = {
    # Dutch terms
    "droog": "dry",
    "regen": "rainy",
    "nat": "rainy",
    "mist": "foggy",
    "sneeuw": "snowy",
    "hagel": "severe_weather",
    "onbekend": "unknown",
    # English terms
    "dry": "dry",
    "sunny": "sunny",
    "clear": "sunny",
    "rainy": "rainy",
    "rain": "rainy",
    "wet": "rainy",
    "foggy": "foggy",
    "fog": "foggy",
    "snowy": "snowy",
    "snow": "snowy",
    "cloudy": "cloudy",
    "overcast": "cloudy",
    "windy": "windy"
}

# Age Validation
AGE_MIN = 0
AGE_MAX = 120

# Analysis Configuration
CHUNK_SIZE = 50000  # For reading large CSV files in chunks
TOP_LOCATIONS_COUNT = 15  # For hotspot analysis
Z_SCORE_THRESHOLD = 3  # For outlier detection

# Time Categories
HOUR_CATEGORIES = {
    "night": (0, 6),
    "morning": (6, 12),
    "afternoon": (12, 18),
    "evening": (18, 24)
}

# BRON Data Column Mapping (Dutch to English)
# Based on actual BRON data structure inspection
COLUMN_MAPPING = {
    # Ongevallen (Accidents) table columns
    "VKL_NUMMER": "accident_id",
    "REGNUMMER": "registration_number",
    "DATUM_VKL": "date",
    "DAG_CODE": "day_code",
    "MND_NUMMER": "month",
    "JAAR_VKL": "year",
    "TIJDSTIP": "time",
    "UUR": "hour",
    "DDL_ID": "day_part_id",
    "AP3_CODE": "severity_code",  # UMS = property only, DOD = fatal, etc.
    "AP4_CODE": "severity_detail",
    "AP5_CODE": "severity_detail2",
    "ANTL_DOD": "num_fatalities",  # Number of deaths
    "ANTL_GZH": "num_hospitalized",  # Hospitalized
    "ANTL_SEH": "num_emergency",  # Emergency room
    "ANTL_PTJ": "num_parties",  # Number of parties involved
    "GME_ID": "municipality_id",
    "GME_NAAM": "municipality",
    "PVE_CODE": "province_code",
    "PVE_NAAM": "province",
    "BEBKOM": "built_up_area",  # Built-up area indicator
    "MAXSNELHD": "speed_limit",
    "WVG_ID": "road_surface_id",
    "WVG_AN": "road_surface",
    "LGD_ID": "lighting_id",
    "WSE_ID": "road_situation_id",
    "WSE_AN": "road_situation",
    "WDK_ID": "road_cover_id",
    "DAGTYPE": "day_type",
    "WEEKNR": "week_number",
    
    # Partijen (Parties/Victims) table columns
    "PTJ_ID": "party_id",
    "LEEFTIJD": "age",
    "GEBJAAR": "birth_year",
    "GESLACHT": "gender",
    "OTE_ID": "transport_type_id",
    "OTE_AN": "transport_type",
    "LKE_ID": "age_category_id",
}

# Severity code mapping (AP3_CODE values)
SEVERITY_CODE_MAPPING = {
    "DOD": "fatal",       # Dood = Death
    "ZH": "serious",      # Ziekenhuis = Hospital  
    "SEH": "serious",     # Spoedeisende hulp = Emergency
    "LET": "minor",       # Letsel = Injury
    "UMS": "property_only",  # Uitsluitend materiële schade = Property damage only
}

# Columns required for analysis (after mapping)
REQUIRED_COLUMNS = [
    "year", "month", "hour",
    "municipality", "province",
    "severity_code"
]

# Columns to load from ongevallen.txt
ONGEVALLEN_COLUMNS = [
    "VKL_NUMMER", "JAAR_VKL", "MND_NUMMER", "UUR", "DAG_CODE",
    "AP3_CODE", "ANTL_DOD", "ANTL_GZH", "ANTL_SEH",
    "GME_NAAM", "PVE_NAAM", "BEBKOM", "MAXSNELHD",
    "LGD_ID", "WSE_ID", "DAGTYPE", "WEEKNR"
]

# Columns to load from partijen.txt
PARTIJEN_COLUMNS = [
    "PTJ_ID", "VKL_NUMMER", "LEEFTIJD", "GESLACHT", "OTE_ID"
]

