"""
Main entry point for Cycling Safety Analysis

Runs the complete analysis pipeline:
1. Data Cleaning
2. Statistical Analysis
3. Anomaly Detection
4. Visualization Generation
5. Dashboard Data Export
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from data_cleaning import BRONDataCleaner
from analysis import StatisticalAnalyzer
from anomaly_detection import AnomalyDetectionEngine
from visualization import generate_all_visualizations
from config import PROCESSED_DATA_DIR, DATA_EXPORT_DIR

import pandas as pd
import json


def run_pipeline(skip_cleaning: bool = False):
    """
    Run the complete analysis pipeline.
    
    Args:
        skip_cleaning: Skip cleaning if data already cleaned
    """
    print("=" * 60)
    print("CYCLING SAFETY ANALYSIS - NETHERLANDS")
    print("Professional Data Science Project")
    print("=" * 60)
    
    # Step 1: Data Cleaning
    if not skip_cleaning:
        print("\n[1/5] DATA CLEANING")
        print("-" * 40)
        cleaner = BRONDataCleaner(years=[2023, 2024])
        df, report = cleaner.clean_all()
        
        if df is None:
            print("ERROR: No data to process. Please add BRON data to data/raw/")
            return
    else:
        print("\n[1/5] Loading previously cleaned data...")
        data_path = PROCESSED_DATA_DIR / "accidents_cleaned.csv"
        if not data_path.exists():
            print(f"ERROR: Cleaned data not found at {data_path}")
            print("Please run without skip_cleaning=True first.")
            return
        df = pd.read_csv(data_path)
    
    print(f"Dataset: {len(df):,} records, {len(df.columns)} columns")
    
    # Step 2: Statistical Analysis
    print("\n[2/5] STATISTICAL ANALYSIS")
    print("-" * 40)
    analyzer = StatisticalAnalyzer(df)
    analysis_results = analyzer.run_full_analysis()
    
    # Step 3: Anomaly Detection
    print("\n[3/5] ANOMALY DETECTION")
    print("-" * 40)
    engine = AnomalyDetectionEngine(df)
    anomaly_results = engine.run_full_detection()
    
    # Step 4: Visualization
    print("\n[4/5] GENERATING VISUALIZATIONS")
    print("-" * 40)
    viz_results = generate_all_visualizations(df)
    
    # Step 5: Export Dashboard Data
    print("\n[5/5] EXPORTING DASHBOARD DATA")
    print("-" * 40)
    export_dashboard_data(df, analysis_results, anomaly_results)
    
    # Summary
    print("\n" + "=" * 60)
    print("PIPELINE COMPLETE!")
    print("=" * 60)
    print(f"[OK] Cleaned data: data/processed/accidents_cleaned.csv")
    print(f"[OK] Analysis reports: output/reports/")
    print(f"[OK] Matplotlib plots: {len(viz_results['matplotlib'])} generated")
    print(f"[OK] Seaborn plots: {len(viz_results['seaborn'])} generated")
    print(f"[OK] Dashboard data: output/data_export/")
    print("\nNext steps:")
    print("1. Review plots in output/plots/")
    print("2. Start React dashboard: cd dashboard && npm run dev")


def export_dashboard_data(df: pd.DataFrame, analysis: dict, anomalies: dict):
    """Export data in JSON format for React dashboard."""
    
    dashboard_data = {
        "summary": {
            "total_accidents": len(df),
            "date_range": {
                "start": str(df['date'].min()) if 'date' in df.columns else "N/A",
                "end": str(df['date'].max()) if 'date' in df.columns else "N/A"
            }
        },
        "severity_distribution": {},
        "hourly_pattern": {},
        "daily_pattern": {},
        "monthly_pattern": {},
        "top_locations": [],
        "age_statistics": {},
        "anomalies": []
    }
    
    # Severity distribution
    if 'severity_clean' in df.columns:
        severity_counts = df['severity_clean'].value_counts()
        dashboard_data["severity_distribution"] = {
            "labels": severity_counts.index.tolist(),
            "values": severity_counts.values.tolist(),
            "total": int(severity_counts.sum())
        }
    
    # Hourly pattern
    if 'hour' in df.columns:
        hourly = df.groupby('hour').size()
        dashboard_data["hourly_pattern"] = {
            "hours": hourly.index.tolist(),
            "counts": hourly.values.tolist()
        }
    
    # Daily pattern
    if 'day_of_week' in df.columns:
        day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        daily = df['day_of_week'].value_counts()
        daily = daily.reindex([d for d in day_order if d in daily.index])
        dashboard_data["daily_pattern"] = {
            "days": daily.index.tolist(),
            "counts": daily.values.tolist()
        }
    
    # Monthly pattern
    if 'month' in df.columns:
        monthly = df.groupby('month').size()
        month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 
                       'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        dashboard_data["monthly_pattern"] = {
            "months": [month_names[m-1] for m in monthly.index if m <= 12],
            "counts": monthly.values.tolist()
        }
    
    # Top locations
    location_col = None
    for col in ['location', 'municipality', 'province', 'GEMEENTENA']:
        if col in df.columns:
            location_col = col
            break
    
    if location_col:
        top_locations = df[location_col].value_counts().head(15)
        dashboard_data["top_locations"] = [
            {"name": str(loc), "count": int(count)}
            for loc, count in top_locations.items()
        ]
    
    # Age statistics
    if 'age' in df.columns:
        ages = df['age'].dropna()
        if len(ages) > 0:
            dashboard_data["age_statistics"] = {
                "mean": round(ages.mean(), 1) if not pd.isna(ages.mean()) else 0,
                "median": round(ages.median(), 1) if not pd.isna(ages.median()) else 0,
                "std": round(ages.std(), 1) if not pd.isna(ages.std()) else 0,
                "min": int(ages.min()) if not pd.isna(ages.min()) else 0,
                "max": int(ages.max()) if not pd.isna(ages.max()) else 0,
                "q1": round(ages.quantile(0.25), 1) if not pd.isna(ages.quantile(0.25)) else 0,
                "q3": round(ages.quantile(0.75), 1) if not pd.isna(ages.quantile(0.75)) else 0
            }
        else:
            dashboard_data["age_statistics"] = {"error": "No valid age data"}
    
    # Key anomalies
    if "hotspots" in anomalies and "statistical_hotspots" in anomalies["hotspots"]:
        hotspots = anomalies["hotspots"]["statistical_hotspots"].get("hotspots", [])
        for hs in hotspots[:5]:
            dashboard_data["anomalies"].append({
                "type": "hotspot",
                "location": hs.get("location", "Unknown"),
                "count": hs.get("accident_count", 0),
                "risk_multiplier": hs.get("risk_multiplier", 1)
            })
    
    # Save
    output_path = DATA_EXPORT_DIR / "dashboard_data.json"
    with open(output_path, 'w') as f:
        json.dump(dashboard_data, f, indent=2, default=str)
    
    print(f"Dashboard data exported to {output_path}")


if __name__ == "__main__":
    # Check for skip flag
    skip = "--skip-cleaning" in sys.argv
    run_pipeline(skip_cleaning=skip)
