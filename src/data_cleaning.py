"""
Data Cleaning Module for BRON Cycling Safety Data

This module implements a 10-step data cleaning process for the
Netherlands cycling safety data from Rijkswaterstaat BRON database.

BRON Structure:
- ongevallen.txt: Accident records (66 columns)
- partijen.txt: Party/victim records (41 columns)
- Joined on VKL_NUMMER (accident ID)

Designed to handle large files (200MB+ per year) efficiently.
"""

import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Tuple, Optional
import zipfile
import logging
from tqdm import tqdm

from config import (
    RAW_DATA_DIR, PROCESSED_DATA_DIR, REPORTS_DIR,
    NETHERLANDS_BOUNDS, COLUMN_MAPPING, SEVERITY_CODE_MAPPING,
    AGE_MIN, AGE_MAX, CHUNK_SIZE,
    ONGEVALLEN_COLUMNS, PARTIJEN_COLUMNS
)

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class DataCleaningReport:
    """Tracks and reports all data cleaning operations."""
    
    def __init__(self):
        self.initial_rows = 0
        self.initial_cols = 0
        self.steps = []
        self.final_rows = 0
        self.final_cols = 0
    
    def add_step(self, step_name: str, rows_before: int, rows_after: int, 
                 details: str, rationale: str):
        """Record a cleaning step."""
        self.steps.append({
            "step": len(self.steps) + 1,
            "name": step_name,
            "rows_before": rows_before,
            "rows_after": rows_after,
            "rows_removed": rows_before - rows_after,
            "percent_removed": ((rows_before - rows_after) / rows_before * 100) if rows_before > 0 else 0,
            "details": details,
            "rationale": rationale
        })
    
    def generate_report(self) -> str:
        """Generate a complete cleaning report."""
        report = []
        report.append("=" * 60)
        report.append("DATA CLEANING DOCUMENTATION")
        report.append("=" * 60)
        report.append(f"\nInitial Dataset: {self.initial_rows:,} rows, {self.initial_cols} columns\n")
        
        for step in self.steps:
            report.append(f"\n--- STEP {step['step']}: {step['name']} ---")
            report.append(step['details'])
            report.append(f"Rows: {step['rows_before']:,} -> {step['rows_after']:,} ({step['rows_removed']:,} removed, {step['percent_removed']:.1f}%)")
            report.append(f"Rationale: {step['rationale']}")
        
        report.append("\n" + "=" * 60)
        report.append("FINAL SUMMARY")
        report.append("=" * 60)
        report.append(f"Final Dataset: {self.final_rows:,} rows, {self.final_cols} columns")
        report.append(f"Total rows removed: {self.initial_rows - self.final_rows:,}")
        
        return "\n".join(report)


class BRONDataCleaner:
    """
    Main class for cleaning BRON cycling safety data.
    
    Handles:
    - Extraction of ZIP files with TXT data
    - Reading ongevallen.txt and partijen.txt
    - Joining tables on VKL_NUMMER
    - 10-step cleaning process
    """
    
    def __init__(self, years: List[int] = None):
        self.years = years or [2023, 2024]
        self.report = DataCleaningReport()
        self.df = None
        self.quality_issues = {}
    
    def extract_and_load_data(self) -> pd.DataFrame:
        """
        Extract ZIP files and load ongevallen + partijen data.
        """
        logger.info("=" * 50)
        logger.info("STEP 0: Extracting and Loading BRON Data")
        logger.info("=" * 50)
        
        all_data = []
        
        for zip_file in RAW_DATA_DIR.glob("*.zip"):
            logger.info(f"Processing {zip_file.name}...")
            
            with zipfile.ZipFile(zip_file, 'r') as z:
                # Find ongevallen.txt
                ongevallen_files = [f for f in z.namelist() if f.endswith('ongevallen.txt')]
                partijen_files = [f for f in z.namelist() if f.endswith('partijen.txt')]
                
                if not ongevallen_files:
                    logger.warning(f"No ongevallen.txt found in {zip_file.name}")
                    continue
                
                # Load ongevallen (accidents)
                logger.info(f"  Loading {ongevallen_files[0]}...")
                with z.open(ongevallen_files[0]) as f:
                    df_ongevallen = pd.read_csv(
                        f, 
                        sep=',', 
                        encoding='latin-1', 
                        quotechar='"',
                        low_memory=False
                    )
                logger.info(f"  Loaded {len(df_ongevallen):,} accident records")
                
                # Load partijen (parties/victims) if exists
                if partijen_files:
                    logger.info(f"  Loading {partijen_files[0]}...")
                    with z.open(partijen_files[0]) as f:
                        df_partijen = pd.read_csv(
                            f, 
                            sep=',', 
                            encoding='latin-1', 
                            quotechar='"',
                            low_memory=False
                        )
                    logger.info(f"  Loaded {len(df_partijen):,} party records")
                    
                    # Join on VKL_NUMMER
                    # Each accident can have multiple parties, we'll aggregate age info
                    party_agg = df_partijen.groupby('VKL_NUMMER').agg({
                        'LEEFTIJD': 'mean',  # Average age of parties
                        'GESLACHT': 'first',  # First party's gender
                        'PTJ_ID': 'count'  # Number of parties
                    }).rename(columns={'PTJ_ID': 'PARTY_COUNT', 'LEEFTIJD': 'AVG_AGE'})
                    
                    df_merged = df_ongevallen.merge(party_agg, on='VKL_NUMMER', how='left')
                    logger.info(f"  Merged: {len(df_merged):,} records")
                    all_data.append(df_merged)
                else:
                    all_data.append(df_ongevallen)
        
        if not all_data:
            logger.error("No data loaded!")
            return None
        
        # Combine all years
        self.df = pd.concat(all_data, ignore_index=True)
        logger.info(f"\nTotal records loaded: {len(self.df):,}")
        logger.info(f"Columns: {len(self.df.columns)}")
        
        return self.df
    
    def step1_quality_assessment(self, df: pd.DataFrame) -> pd.DataFrame:
        """STEP 1: Identify and Document Data Quality Issues"""
        logger.info("\n--- STEP 1: Data Quality Assessment ---")
        rows_before = len(df)
        
        self.report.initial_rows = len(df)
        self.report.initial_cols = len(df.columns)
        
        # Analyze missing values
        missing = df.isnull().sum()
        missing_pct = (missing / len(df) * 100).round(2)
        
        key_cols = ['JAAR_VKL', 'UUR', 'GME_NAAM', 'AP3_CODE', 'AVG_AGE']
        missing_info = "\n".join([f"  {col}: {missing.get(col, 0)} ({missing_pct.get(col, 0)}%)" 
                                   for col in key_cols if col in df.columns])
        
        details = f"Key column missing values:\n{missing_info}\nDuplicate records: {df.duplicated().sum()}"
        
        self.report.add_step(
            "Data Quality Assessment",
            rows_before, len(df),
            details,
            "Initial assessment to understand data quality"
        )
        
        return df
    
    def step2_rename_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """STEP 2: Rename columns from Dutch to English"""
        logger.info("\n--- STEP 2: Renaming Columns ---")
        rows_before = len(df)
        
        rename_map = {k: v for k, v in COLUMN_MAPPING.items() if k in df.columns}
        df = df.rename(columns=rename_map)
        
        # Also rename our custom columns
        if 'AVG_AGE' in df.columns:
            df = df.rename(columns={'AVG_AGE': 'age'})
        if 'GESLACHT' in df.columns:
            df = df.rename(columns={'GESLACHT': 'gender'})
        
        details = f"Renamed {len(rename_map)} columns to English"
        
        self.report.add_step(
            "Rename Columns",
            rows_before, len(df),
            details,
            "Standardize column names for analysis"
        )
        
        return df
    
    def step3_filter_essential_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """STEP 3: Remove rows with missing essential values"""
        logger.info("\n--- STEP 3: Filter Essential Columns ---")
        rows_before = len(df)
        
        # Essential columns (after renaming)
        essential = ['year', 'severity_code']
        existing_essential = [c for c in essential if c in df.columns]
        
        if existing_essential:
            df = df.dropna(subset=existing_essential)
        
        details = f"Essential columns checked: {existing_essential}\nRows with missing essentials removed"
        
        self.report.add_step(
            "Remove Missing Essential Values",
            rows_before, len(df),
            details,
            "Records without year/severity cannot be analyzed"
        )
        
        return df
    
    def step4_create_datetime(self, df: pd.DataFrame) -> pd.DataFrame:
        """STEP 4: Create datetime features"""
        logger.info("\n--- STEP 4: Create DateTime Features ---")
        rows_before = len(df)
        
        # Create day of week from day_code if available
        day_map = {1: 'Monday', 2: 'Tuesday', 3: 'Wednesday', 4: 'Thursday', 
                   5: 'Friday', 6: 'Saturday', 7: 'Sunday'}
        
        if 'day_code' in df.columns:
            df['day_of_week'] = pd.to_numeric(df['day_code'], errors='coerce').map(day_map)
            df['is_weekend'] = df['day_of_week'].isin(['Saturday', 'Sunday'])
        
        if 'hour' in df.columns:
            df['hour'] = pd.to_numeric(df['hour'], errors='coerce')
            df['hour_category'] = pd.cut(
                df['hour'].fillna(-1),
                bins=[-1, 6, 12, 18, 24],
                labels=['night', 'morning', 'afternoon', 'evening']
            )
            df['is_rush_hour'] = df['hour'].isin([7, 8, 9, 17, 18, 19])
        
        if 'month' in df.columns:
            df['month'] = pd.to_numeric(df['month'], errors='coerce')
            season_map = {
                12: 'winter', 1: 'winter', 2: 'winter',
                3: 'spring', 4: 'spring', 5: 'spring',
                6: 'summer', 7: 'summer', 8: 'summer',
                9: 'fall', 10: 'fall', 11: 'fall'
            }
            df['season'] = df['month'].map(season_map)
        
        details = f"Created: day_of_week, is_weekend, hour_category, is_rush_hour, season"
        
        self.report.add_step(
            "Create DateTime Features",
            rows_before, len(df),
            details,
            "Temporal features enable time-based analysis"
        )
        
        return df
    
    def step5_standardize_severity(self, df: pd.DataFrame) -> pd.DataFrame:
        """STEP 5: Standardize severity categories"""
        logger.info("\n--- STEP 5: Standardize Severity ---")
        rows_before = len(df)
        
        if 'severity_code' in df.columns:
            df['severity_clean'] = df['severity_code'].str.upper().str.strip()
            df['severity_clean'] = df['severity_clean'].map(SEVERITY_CODE_MAPPING)
            
            # Count distribution
            dist = df['severity_clean'].value_counts()
            
            # Numeric encoding
            severity_numeric_map = {'minor': 1, 'serious': 2, 'fatal': 3, 'property_only': 0}
            df['severity_numeric'] = df['severity_clean'].map(severity_numeric_map)
            
            unmapped = df['severity_clean'].isna().sum()
            details = f"Severity distribution:\n{dist.to_string()}\nUnmapped values: {unmapped}"
        else:
            details = "No severity_code column found"
        
        self.report.add_step(
            "Standardize Severity Categories",
            rows_before, len(df),
            details,
            "Consistent severity labels for analysis"
        )
        
        return df
    
    def step6_handle_age(self, df: pd.DataFrame) -> pd.DataFrame:
        """STEP 6: Handle age data"""
        logger.info("\n--- STEP 6: Handle Age Data ---")
        rows_before = len(df)
        
        if 'age' in df.columns:
            df['age'] = pd.to_numeric(df['age'], errors='coerce')
            
            # Validate range
            invalid_ages = ((df['age'] < AGE_MIN) | (df['age'] > AGE_MAX)).sum()
            df.loc[(df['age'] < AGE_MIN) | (df['age'] > AGE_MAX), 'age'] = np.nan
            
            # Age groups
            df['age_group'] = pd.cut(
                df['age'],
                bins=[0, 18, 30, 45, 60, 75, 120],
                labels=['child', 'young_adult', 'adult', 'middle_age', 'senior', 'elderly']
            )
            
            stats = df['age'].describe()
            details = f"Age statistics:\n{stats.to_string()}\nInvalid ages set to NaN: {invalid_ages}"
        else:
            details = "No age column found"
        
        self.report.add_step(
            "Handle Age Data",
            rows_before, len(df),
            details,
            "Validate age range and create age groups"
        )
        
        return df
    
    def step7_clean_location(self, df: pd.DataFrame) -> pd.DataFrame:
        """STEP 7: Clean location data"""
        logger.info("\n--- STEP 7: Clean Location Data ---")
        rows_before = len(df)
        
        if 'municipality' in df.columns:
            df['municipality'] = df['municipality'].str.strip().str.title()
            unique_municipalities = df['municipality'].nunique()
            details = f"Unique municipalities: {unique_municipalities}"
        else:
            details = "No municipality column found"
        
        if 'province' in df.columns:
            df['province'] = df['province'].str.strip().str.title()
        
        self.report.add_step(
            "Clean Location Data",
            rows_before, len(df),
            details,
            "Standardize location names"
        )
        
        return df
    
    def step8_remove_duplicates(self, df: pd.DataFrame) -> pd.DataFrame:
        """STEP 8: Remove duplicate records"""
        logger.info("\n--- STEP 8: Remove Duplicates ---")
        rows_before = len(df)
        
        if 'accident_id' in df.columns:
            dup_count = df.duplicated(subset=['accident_id'], keep='first').sum()
            df = df.drop_duplicates(subset=['accident_id'], keep='first')
            details = f"Duplicates removed: {dup_count}"
        else:
            dup_count = df.duplicated(keep='first').sum()
            df = df.drop_duplicates(keep='first')
            details = f"Full row duplicates removed: {dup_count}"
        
        self.report.add_step(
            "Remove Duplicates",
            rows_before, len(df),
            details,
            "Remove duplicate accident records"
        )
        
        return df
    
    def step9_feature_engineering(self, df: pd.DataFrame) -> pd.DataFrame:
        """STEP 9: Additional feature engineering"""
        logger.info("\n--- STEP 9: Feature Engineering ---")
        rows_before = len(df)
        
        features_created = []
        
        # Risk level from severity
        if 'severity_numeric' in df.columns:
            df['risk_level'] = df['severity_clean'].map({
                'property_only': 'none',
                'minor': 'low',
                'serious': 'medium',
                'fatal': 'high'
            })
            features_created.append('risk_level')
        
        # Day type feature
        if 'is_weekend' in df.columns:
            df['day_type'] = df['is_weekend'].map({True: 'weekend', False: 'weekday'})
            features_created.append('day_type')
        
        # Has fatality flag
        if 'num_fatalities' in df.columns:
            df['has_fatality'] = pd.to_numeric(df['num_fatalities'], errors='coerce') > 0
            features_created.append('has_fatality')
        
        details = f"Features created: {features_created}\nTotal columns: {len(df.columns)}"
        
        self.report.add_step(
            "Feature Engineering",
            rows_before, len(df),
            details,
            "Create derived features for advanced analysis"
        )
        
        return df
    
    def step10_final_validation(self, df: pd.DataFrame) -> pd.DataFrame:
        """STEP 10: Final data quality validation"""
        logger.info("\n--- STEP 10: Final Validation ---")
        rows_before = len(df)
        
        checks = []
        
        if 'year' in df.columns:
            valid_years = df['year'].between(2000, 2030).all()
            checks.append(f"Valid years: {'✅' if valid_years else '❌'}")
        
        if 'severity_clean' in df.columns:
            valid_severity = df['severity_clean'].dropna().isin(['minor', 'serious', 'fatal', 'property_only']).all()
            checks.append(f"Valid severity: {'✅' if valid_severity else '❌'}")
        
        if 'hour' in df.columns:
            valid_hours = df['hour'].dropna().between(0, 23).all()
            checks.append(f"Valid hours: {'✅' if valid_hours else '❌'}")
        
        self.report.final_rows = len(df)
        self.report.final_cols = len(df.columns)
        
        details = f"Validation checks:\n" + "\n".join(checks)
        details += f"\n\nFinal dataset: {len(df):,} rows, {len(df.columns)} columns"
        
        self.report.add_step(
            "Final Validation",
            rows_before, len(df),
            details,
            "Ensure data quality before analysis"
        )
        
        return df
    
    def clean_all(self, save_output: bool = True) -> Tuple[pd.DataFrame, str]:
        """Execute all 10 cleaning steps."""
        logger.info("=" * 60)
        logger.info("BRON DATA CLEANING PIPELINE")
        logger.info("=" * 60)
        
        # Load data
        self.df = self.extract_and_load_data()
        
        if self.df is None or len(self.df) == 0:
            logger.error("No data loaded!")
            return None, None
        
        # Run 10 steps
        self.df = self.step1_quality_assessment(self.df)
        self.df = self.step2_rename_columns(self.df)
        self.df = self.step3_filter_essential_columns(self.df)
        self.df = self.step4_create_datetime(self.df)
        self.df = self.step5_standardize_severity(self.df)
        self.df = self.step6_handle_age(self.df)
        self.df = self.step7_clean_location(self.df)
        self.df = self.step8_remove_duplicates(self.df)
        self.df = self.step9_feature_engineering(self.df)
        self.df = self.step10_final_validation(self.df)
        
        # Generate report
        report = self.report.generate_report()
        
        if save_output:
            # Ensure directories exist
            PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
            REPORTS_DIR.mkdir(parents=True, exist_ok=True)
            
            # Save cleaned data
            output_path = PROCESSED_DATA_DIR / "accidents_cleaned.csv"
            self.df.to_csv(output_path, index=False)
            logger.info(f"\n✅ Cleaned data saved to {output_path}")
            
            # Save report
            report_path = REPORTS_DIR / "data_cleaning_report.txt"
            with open(report_path, 'w', encoding='utf-8') as f:
                f.write(report)
            logger.info(f"✅ Cleaning report saved to {report_path}")
        
        logger.info("\n" + "=" * 60)
        logger.info(f"CLEANING COMPLETE: {len(self.df):,} records ready for analysis")
        logger.info("=" * 60)
        
        return self.df, report


def main():
    """Run the cleaning pipeline."""
    cleaner = BRONDataCleaner(years=[2023, 2024])
    df, report = cleaner.clean_all()
    
    if df is not None:
        print("\n" + "=" * 50)
        print("CLEANING SUMMARY")
        print("=" * 50)
        print(f"Final dataset shape: {df.shape}")
        print(f"\nSeverity distribution:")
        if 'severity_clean' in df.columns:
            print(df['severity_clean'].value_counts())
        print(f"\nSample columns: {list(df.columns)[:15]}")


if __name__ == "__main__":
    main()
