# Cycling Safety Analysis - Netherlands

Analysis of cycling accidents in the Netherlands using BRON government data.

## What This Project Does

- Analyzes 260,000+ traffic accidents from 2023-2024
- Identifies dangerous locations and time patterns
- Detects anomalies using statistical methods
- Visualizes data with charts and interactive maps

## Data Source

**BRON Database** - Official Dutch government traffic accident records  
Download: https://downloads.rijkswaterstraatdata.nl/bron/

## Prerequisites

- Python 3.9 or higher
- Node.js 18 or higher (for dashboard)
- pip (Python package manager)
- npm (Node package manager)

## Installation & Setup

### Step 1: Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/cycling-safety-analysis.git
cd cycling-safety-analysis
```

### Step 2: Install Python dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Download BRON data
1. Go to https://downloads.rijkswaterstraatdata.nl/bron/
2. Download ZIP files for years 2023 and 2024
3. Place the ZIP files in `data/raw/` folder

### Step 4: Run the analysis pipeline
```bash
python src/main.py
```

This will:
- Extract and clean the data
- Run statistical analysis
- Generate visualizations
- Export dashboard data

### Step 5: Start the dashboard (optional)
```bash
cd dashboard
npm install
npm run dev
```
Open http://localhost:5173 in your browser.

---

# Data Cleaning Process

The raw BRON data required extensive cleaning. Here's how I processed it:

## Step 1: Initial Quality Check

First, I examined the data to understand what issues existed:
- Missing values in location, age, severity columns
- Some duplicate records
- Coordinates outside Netherlands
- Invalid age values (negative, >120)

## Step 2: Column Renaming

Renamed Dutch columns to English for easier analysis:
- JAAR → year
- MAAND → month  
- GEMEENTENA → municipality
- LEEFTIJD → age
- AFLOOP → severity

## Step 3: Handling Missing Values

Removed rows where critical fields (date, location, severity) were missing. Kept rows with missing non-critical fields like weather.

## Step 4: Date Standardization

Created proper datetime objects from year/month/day components. Added derived features like day_of_week and is_weekend.

## Step 5: Geographic Validation

Filtered out records with coordinates outside Netherlands bounds:
- Latitude: 50.75 - 53.70
- Longitude: 3.37 - 7.09

## Step 6: Severity Standardization

Mapped various Dutch severity labels to consistent English categories:
- DOD/dood → fatal
- ZH → serious  
- LET → minor
- UMS → property_only

## Step 7: Age Cleaning

Removed impossible ages (negative, >120). Kept ages 0-120 as valid since infants in bike seats and elderly cyclists exist.

## Step 8: Duplicate Removal

Found and removed duplicate records based on date, location, and severity combination.

## Step 9: Feature Engineering

Created useful derived columns:
- hour_category (morning/afternoon/evening/night)
- is_rush_hour (7-9am, 5-7pm)
- age_group (child/adult/senior/elderly)
- season (spring/summer/fall/winter)

## Step 10: Final Validation

Ran checks to confirm:
- No nulls in critical columns
- All coordinates within bounds
- All severities are valid categories
- All ages within 0-120 range

**Result:** 260,385 clean records ready for analysis.

---

# Analysis Methods

## Statistical Analysis
- Basic counts and distributions
- Quartile analysis for age by severity
- Correlation analysis
- T-tests and chi-square tests for significance

## Anomaly Detection
Used 7 methods to find unusual patterns:
1. Z-score outliers
2. Location hotspots
3. Temporal anomalies
4. Severity clustering
5. Risk profiles
6. Trend analysis
7. Mahalanobis distance

---

# Visualizations

## Static Plots (Matplotlib + Seaborn)
- Severity distribution pie chart
- Monthly trends
- Age distribution by severity (boxplot)
- Correlation matrix
- Location bar charts

## Interactive Dashboard (React)
- Overview metrics
- Hourly/weekly patterns
- Geographic map with province data
- Anomaly explorer

---

# Key Findings

| Finding | Value |
|---------|-------|
| Total accidents | 260,385 |
| Fatal accidents | 1,120 (0.43%) |
| Most accidents | Zuid-Holland (64,949) |
| Peak day | Friday |

---

# Project Structure

```
├── src/                 # Python analysis code
├── dashboard/           # React frontend
├── data/processed/      # Cleaned data
└── output/plots/        # Generated visualizations
```

## Running

```bash
# Full pipeline
python src/main.py

# Skip cleaning (use existing data)
python src/main.py --skip-cleaning

# Dashboard
cd dashboard && npm run dev
```

---

Data source: Rijkswaterstaat BRON Database (Open Data)
