"""
Statistical Analysis Module for Cycling Safety Data

Implements:
- Level 1: Basic Aggregations (counts, means, distributions)
- Level 2: Advanced Statistics (quartiles, correlations, variance)
- Level 3: Statistical Significance Testing
"""

import pandas as pd
import numpy as np
from scipy import stats
from typing import Dict, List, Tuple, Any
import json
from pathlib import Path

from config import REPORTS_DIR, DATA_EXPORT_DIR


class BasicStatistics:
    """Level 1: Basic aggregation statistics."""
    
    def __init__(self, df: pd.DataFrame):
        self.df = df
        self.results = {}
    
    def calculate_counts(self) -> Dict:
        """Calculate total and count statistics."""
        counts = {
            "total_accidents": len(self.df),
        }
        
        if 'severity_clean' in self.df.columns:
            severity_counts = self.df['severity_clean'].value_counts().to_dict()
            counts.update({
                "total_fatal": severity_counts.get('fatal', 0),
                "total_serious": severity_counts.get('serious', 0),
                "total_minor": severity_counts.get('minor', 0)
            })
            counts["fatality_rate"] = round(counts["total_fatal"] / counts["total_accidents"] * 100, 2)
            counts["serious_injury_rate"] = round((counts["total_fatal"] + counts["total_serious"]) / counts["total_accidents"] * 100, 2)
        
        self.results["counts"] = counts
        return counts
    
    def calculate_central_tendency(self) -> Dict:
        """Calculate mean, median, mode."""
        tendency = {}
        
        if 'age' in self.df.columns:
            ages = self.df['age'].dropna()
            if len(ages) > 0:
                tendency["mean_age"] = round(ages.mean(), 1)
                tendency["median_age"] = round(ages.median(), 1)
                age_mode = ages.mode()
                tendency["mode_age"] = int(age_mode.iloc[0]) if len(age_mode) > 0 else None
        
        if 'hour' in self.df.columns:
            hours = self.df['hour'].dropna()
            if len(hours) > 0:
                tendency["mean_hour"] = round(hours.mean(), 1)
                hour_mode = hours.mode()
                tendency["most_common_hour"] = int(hour_mode.iloc[0]) if len(hour_mode) > 0 else None
        
        self.results["central_tendency"] = tendency
        return tendency
    
    def calculate_dispersion(self) -> Dict:
        """Calculate max, min, range, std."""
        dispersion = {}
        
        if 'age' in self.df.columns:
            ages = self.df['age'].dropna()
            if len(ages) > 0:
                dispersion["age_min"] = int(ages.min())
                dispersion["age_max"] = int(ages.max())
                dispersion["age_range"] = dispersion["age_max"] - dispersion["age_min"]
                dispersion["age_std"] = round(ages.std(), 2)
        
        self.results["dispersion"] = dispersion
        return dispersion
    
    def calculate_distributions(self) -> Dict:
        """Calculate distribution summaries."""
        distributions = {}
        
        # Hourly distribution
        if 'hour' in self.df.columns:
            hour_data = self.df['hour'].dropna()
            if len(hour_data) > 0:
                hourly = hour_data.value_counts().to_dict()
                distributions["hourly"] = hourly
                if hourly:
                    distributions["peak_hour"] = max(hourly, key=hourly.get)
                    distributions["lowest_hour"] = min(hourly, key=hourly.get)
        
        # Daily distribution
        if 'day_of_week' in self.df.columns:
            day_data = self.df['day_of_week'].dropna()
            if len(day_data) > 0:
                daily = day_data.value_counts().to_dict()
                distributions["daily"] = daily
                if daily:
                    distributions["peak_day"] = max(daily, key=daily.get)
                    distributions["lowest_day"] = min(daily, key=daily.get)
        
        # Monthly distribution
        if 'month' in self.df.columns:
            month_data = self.df['month'].dropna()
            if len(month_data) > 0:
                monthly = month_data.value_counts().to_dict()
                distributions["monthly"] = monthly
                if monthly:
                    distributions["peak_month"] = max(monthly, key=monthly.get)
                    distributions["lowest_month"] = min(monthly, key=monthly.get)
        
        # Weather distribution
        if 'weather_clean' in self.df.columns:
            distributions["weather"] = self.df['weather_clean'].value_counts().to_dict()
        
        self.results["distributions"] = distributions
        return distributions
    
    def run_all(self) -> Dict:
        """Run all basic statistics."""
        self.calculate_counts()
        self.calculate_central_tendency()
        self.calculate_dispersion()
        self.calculate_distributions()
        return self.results


class AdvancedStatistics:
    """Level 2: Advanced statistical analysis with quartiles."""
    
    def __init__(self, df: pd.DataFrame):
        self.df = df
        self.results = {}
    
    def calculate_quartiles(self, column: str = 'age', groupby: str = None) -> Dict:
        """
        Calculate quartile analysis (Q0-Q4, IQR, outliers).
        
        Args:
            column: Column to analyze
            groupby: Optional grouping column
        """
        quartiles = {}
        
        if groupby and groupby in self.df.columns:
            groups = self.df[groupby].unique()
            for group in groups:
                subset = self.df[self.df[groupby] == group][column].dropna()
                if len(subset) > 0:
                    q0, q1, q2, q3, q4 = subset.quantile([0, 0.25, 0.5, 0.75, 1])
                    iqr = q3 - q1
                    lower_bound = q1 - 1.5 * iqr
                    upper_bound = q3 + 1.5 * iqr
                    outliers = subset[(subset < lower_bound) | (subset > upper_bound)]
                    
                    quartiles[str(group)] = {
                        "Q0_min": round(q0, 1),
                        "Q1_25th": round(q1, 1),
                        "Q2_median": round(q2, 1),
                        "Q3_75th": round(q3, 1),
                        "Q4_max": round(q4, 1),
                        "IQR": round(iqr, 1),
                        "lower_outlier_bound": round(lower_bound, 1),
                        "upper_outlier_bound": round(upper_bound, 1),
                        "outlier_count": len(outliers),
                        "count": len(subset)
                    }
        else:
            subset = self.df[column].dropna()
            q0, q1, q2, q3, q4 = subset.quantile([0, 0.25, 0.5, 0.75, 1])
            iqr = q3 - q1
            lower_bound = q1 - 1.5 * iqr
            upper_bound = q3 + 1.5 * iqr
            outliers = subset[(subset < lower_bound) | (subset > upper_bound)]
            
            quartiles["overall"] = {
                "Q0_min": round(q0, 1),
                "Q1_25th": round(q1, 1),
                "Q2_median": round(q2, 1),
                "Q3_75th": round(q3, 1),
                "Q4_max": round(q4, 1),
                "IQR": round(iqr, 1),
                "lower_outlier_bound": round(lower_bound, 1),
                "upper_outlier_bound": round(upper_bound, 1),
                "outlier_count": len(outliers),
                "count": len(subset)
            }
        
        self.results["quartiles"] = quartiles
        return quartiles
    
    def calculate_correlations(self) -> Dict:
        """Calculate correlation matrix for numeric columns."""
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns.tolist()
        
        # Focus on relevant columns
        relevant_cols = ['age', 'hour', 'severity_numeric', 'month', 'is_rush_hour']
        cols_to_use = [c for c in relevant_cols if c in numeric_cols]
        
        if len(cols_to_use) >= 2:
            corr_matrix = self.df[cols_to_use].corr()
            correlations = {
                "matrix": corr_matrix.round(3).to_dict(),
                "columns": cols_to_use
            }
            
            # Find significant correlations
            significant = []
            for i, col1 in enumerate(cols_to_use):
                for col2 in cols_to_use[i+1:]:
                    r = corr_matrix.loc[col1, col2]
                    if abs(r) > 0.1:
                        significant.append({
                            "var1": col1,
                            "var2": col2,
                            "correlation": round(r, 3),
                            "strength": "strong" if abs(r) > 0.5 else "moderate" if abs(r) > 0.3 else "weak"
                        })
            
            correlations["significant_pairs"] = significant
        else:
            correlations = {"error": "Not enough numeric columns for correlation"}
        
        self.results["correlations"] = correlations
        return correlations
    
    def calculate_variance_by_group(self, value_col: str = 'age', group_col: str = 'severity_clean') -> Dict:
        """Calculate variance and std dev by group."""
        variance = {}
        
        if value_col in self.df.columns and group_col in self.df.columns:
            grouped = self.df.groupby(group_col)[value_col].agg(['mean', 'std', 'var', 'count'])
            variance = grouped.round(2).to_dict('index')
        
        self.results["variance_by_group"] = variance
        return variance
    
    def calculate_distribution_shape(self, column: str = 'age') -> Dict:
        """Calculate skewness and kurtosis."""
        if column in self.df.columns:
            data = self.df[column].dropna()
            shape = {
                "skewness": round(stats.skew(data), 3),
                "kurtosis": round(stats.kurtosis(data), 3),
                "interpretation": {
                    "skewness": "right-skewed" if stats.skew(data) > 0.5 else "left-skewed" if stats.skew(data) < -0.5 else "symmetric",
                    "kurtosis": "heavy-tailed" if stats.kurtosis(data) > 0.5 else "light-tailed" if stats.kurtosis(data) < -0.5 else "normal-tailed"
                }
            }
        else:
            shape = {"error": f"Column {column} not found"}
        
        self.results["distribution_shape"] = shape
        return shape
    
    def run_all(self) -> Dict:
        """Run all advanced statistics."""
        self.calculate_quartiles('age', 'severity_clean')
        self.calculate_correlations()
        self.calculate_variance_by_group()
        self.calculate_distribution_shape()
        return self.results


class StatisticalTesting:
    """Level 3: Statistical significance testing."""
    
    def __init__(self, df: pd.DataFrame):
        self.df = df
        self.results = {}
    
    def ttest_age_by_severity(self) -> Dict:
        """T-test comparing ages between severity levels."""
        if 'age' not in self.df.columns or 'severity_clean' not in self.df.columns:
            return {"error": "Required columns not found"}
        
        results = {}
        
        # Minor vs Serious
        minor = self.df[self.df['severity_clean'] == 'minor']['age'].dropna()
        serious = self.df[self.df['severity_clean'] == 'serious']['age'].dropna()
        fatal = self.df[self.df['severity_clean'] == 'fatal']['age'].dropna()
        
        if len(minor) > 0 and len(serious) > 0:
            t_stat, p_val = stats.ttest_ind(minor, serious)
            results["minor_vs_serious"] = {
                "t_statistic": round(t_stat, 3),
                "p_value": round(p_val, 6),
                "significant": p_val < 0.05,
                "interpretation": f"{'Significant' if p_val < 0.05 else 'No significant'} difference in age between minor and serious injuries"
            }
        
        if len(serious) > 0 and len(fatal) > 0:
            t_stat, p_val = stats.ttest_ind(serious, fatal)
            results["serious_vs_fatal"] = {
                "t_statistic": round(t_stat, 3),
                "p_value": round(p_val, 6),
                "significant": p_val < 0.05,
                "interpretation": f"{'Significant' if p_val < 0.05 else 'No significant'} difference in age between serious and fatal injuries"
            }
        
        self.results["ttest_age_severity"] = results
        return results
    
    def chi_square_weather_severity(self) -> Dict:
        """Chi-square test for weather vs severity relationship."""
        if 'weather_clean' not in self.df.columns or 'severity_clean' not in self.df.columns:
            # If no weather column, try with day_type or is_rush_hour
            if 'is_rush_hour' in self.df.columns:
                return self.chi_square_rushhour_severity()
            return {"error": "Required columns not found"}
        
        contingency = pd.crosstab(self.df['weather_clean'], self.df['severity_clean'])
        chi2, p_val, dof, expected = stats.chi2_contingency(contingency)
        
        result = {
            "chi2_statistic": round(chi2, 3),
            "p_value": round(p_val, 6),
            "degrees_of_freedom": dof,
            "significant": p_val < 0.05,
            "interpretation": f"{'Significant' if p_val < 0.05 else 'No significant'} relationship between weather and severity"
        }
        
        self.results["chi_square_weather_severity"] = result
        return result
    
    def chi_square_rushhour_severity(self) -> Dict:
        """Chi-square test for rush hour vs severity relationship."""
        if 'is_rush_hour' not in self.df.columns or 'severity_clean' not in self.df.columns:
            return {"error": "Required columns not found"}
        
        contingency = pd.crosstab(self.df['is_rush_hour'], self.df['severity_clean'])
        chi2, p_val, dof, expected = stats.chi2_contingency(contingency)
        
        result = {
            "chi2_statistic": round(chi2, 3),
            "p_value": round(p_val, 6),
            "degrees_of_freedom": dof,
            "significant": p_val < 0.05,
            "interpretation": f"{'Significant' if p_val < 0.05 else 'No significant'} relationship between rush hour and severity"
        }
        
        self.results["chi_square_rushhour_severity"] = result
        return result
    
    def anova_age_by_location(self, top_n: int = 10) -> Dict:
        """ANOVA test for age differences across top locations."""
        if 'age' not in self.df.columns:
            return {"error": "Age column not found"}
        
        # Find a location column
        location_col = None
        for col in ['location', 'municipality', 'province', 'GEMEENTENA']:
            if col in self.df.columns:
                location_col = col
                break
        
        if location_col is None:
            return {"error": "No location column found"}
        
        # Get top N locations
        top_locations = self.df[location_col].value_counts().head(top_n).index.tolist()
        subset = self.df[self.df[location_col].isin(top_locations)]
        
        # Prepare groups
        groups = [subset[subset[location_col] == loc]['age'].dropna() for loc in top_locations]
        groups = [g for g in groups if len(g) > 0]
        
        if len(groups) >= 2:
            f_stat, p_val = stats.f_oneway(*groups)
            result = {
                "f_statistic": round(f_stat, 3),
                "p_value": round(p_val, 6),
                "groups_compared": len(groups),
                "significant": p_val < 0.05,
                "interpretation": f"{'Significant' if p_val < 0.05 else 'No significant'} difference in age across top {len(groups)} locations"
            }
        else:
            result = {"error": "Not enough groups for ANOVA"}
        
        self.results["anova_age_location"] = result
        return result
    
    def run_all(self) -> Dict:
        """Run all statistical tests."""
        self.ttest_age_by_severity()
        self.chi_square_weather_severity()
        self.anova_age_by_location()
        return self.results


class StatisticalAnalyzer:
    """
    Main analysis class combining all levels.
    """
    
    def __init__(self, df: pd.DataFrame):
        self.df = df
        self.basic = BasicStatistics(df)
        self.advanced = AdvancedStatistics(df)
        self.testing = StatisticalTesting(df)
        self.all_results = {}
    
    def run_full_analysis(self, save_output: bool = True) -> Dict:
        """Run complete statistical analysis."""
        print("Running basic statistics...")
        self.all_results["basic"] = self.basic.run_all()
        
        print("Running advanced statistics...")
        self.all_results["advanced"] = self.advanced.run_all()
        
        print("Running statistical tests...")
        self.all_results["testing"] = self.testing.run_all()
        
        if save_output:
            # Save to JSON for dashboard
            output_path = DATA_EXPORT_DIR / "analysis_results.json"
            with open(output_path, 'w') as f:
                json.dump(self.all_results, f, indent=2, default=str)
            print(f"Results saved to {output_path}")
            
            # Save text report
            self.generate_text_report()
        
        return self.all_results
    
    def generate_text_report(self):
        """Generate human-readable analysis report."""
        report = []
        report.append("=" * 60)
        report.append("STATISTICAL ANALYSIS REPORT")
        report.append("Cycling Safety Analysis - Netherlands")
        report.append("=" * 60)
        report.append("")
        
        # Basic stats
        if "basic" in self.all_results:
            report.append("BASIC STATISTICS")
            report.append("-" * 40)
            basic = self.all_results["basic"]
            
            if "counts" in basic:
                report.append("\nAccident Counts:")
                for key, val in basic["counts"].items():
                    report.append(f"  {key}: {val}")
            
            if "central_tendency" in basic:
                report.append("\nCentral Tendency:")
                for key, val in basic["central_tendency"].items():
                    report.append(f"  {key}: {val}")
        
        # Advanced stats
        if "advanced" in self.all_results:
            report.append("\n" + "=" * 60)
            report.append("ADVANCED STATISTICS")
            report.append("-" * 40)
            advanced = self.all_results["advanced"]
            
            if "quartiles" in advanced:
                report.append("\nQuartile Analysis (Age by Severity):")
                for group, vals in advanced["quartiles"].items():
                    report.append(f"\n  {group}:")
                    report.append(f"    Min (Q0): {vals.get('Q0_min', 'N/A')}")
                    report.append(f"    Q1 (25%): {vals.get('Q1_25th', 'N/A')}")
                    report.append(f"    Median (Q2): {vals.get('Q2_median', 'N/A')}")
                    report.append(f"    Q3 (75%): {vals.get('Q3_75th', 'N/A')}")
                    report.append(f"    Max (Q4): {vals.get('Q4_max', 'N/A')}")
                    report.append(f"    IQR: {vals.get('IQR', 'N/A')}")
                    report.append(f"    Outliers: {vals.get('outlier_count', 'N/A')}")
        
        # Statistical tests
        if "testing" in self.all_results:
            report.append("\n" + "=" * 60)
            report.append("STATISTICAL SIGNIFICANCE TESTS")
            report.append("-" * 40)
            testing = self.all_results["testing"]
            
            for test_name, result in testing.items():
                if isinstance(result, dict) and "interpretation" in result:
                    report.append(f"\n{test_name}:")
                    report.append(f"  p-value: {result.get('p_value', 'N/A')}")
                    report.append(f"  Significant: {result.get('significant', 'N/A')}")
                    report.append(f"  {result.get('interpretation', '')}")
        
        # Save report
        report_path = REPORTS_DIR / "statistical_summary.txt"
        with open(report_path, 'w') as f:
            f.write('\n'.join(report))
        print(f"Text report saved to {report_path}")


def main():
    """Run analysis on cleaned data."""
    from config import PROCESSED_DATA_DIR
    
    # Load cleaned data
    data_path = PROCESSED_DATA_DIR / "accidents_cleaned.csv"
    
    if not data_path.exists():
        print(f"Cleaned data not found at {data_path}")
        print("Please run data_cleaning.py first.")
        return
    
    df = pd.read_csv(data_path)
    print(f"Loaded {len(df):,} records")
    
    # Run analysis
    analyzer = StatisticalAnalyzer(df)
    results = analyzer.run_full_analysis()
    
    print("\n" + "=" * 60)
    print("Analysis complete!")


if __name__ == "__main__":
    main()
