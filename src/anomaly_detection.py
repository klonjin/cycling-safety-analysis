"""
Anomaly Detection Module for Cycling Safety Data

Implements 7 advanced anomaly detection methods:
1. Z-Score Statistical Outliers
2. Location-Based Hotspot Detection
3. Temporal Anomaly Analysis
4. Severity Anomaly Clustering
5. Risk Profile Identification
6. Trend and Change Point Analysis
7. Mahalanobis Distance Multivariate Outliers
"""

import pandas as pd
import numpy as np
from scipy import stats
from scipy.spatial.distance import mahalanobis
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.cluster import DBSCAN
from typing import Dict, List, Tuple, Any
import json
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

from config import (
    REPORTS_DIR, DATA_EXPORT_DIR, Z_SCORE_THRESHOLD, TOP_LOCATIONS_COUNT
)


class ZScoreAnomalyDetector:
    """
    Method 1: Statistical Outliers using Z-Score
    Identifies records with characteristics far from the mean.
    """
    
    def __init__(self, df: pd.DataFrame, threshold: float = Z_SCORE_THRESHOLD):
        self.df = df
        self.threshold = threshold
        self.anomalies = {}
    
    def detect_age_outliers(self) -> Dict:
        """Find victims with unusual ages."""
        if 'age' not in self.df.columns:
            return {"error": "Age column not found"}
        
        ages = self.df['age'].dropna()
        z_scores = np.abs(stats.zscore(ages))
        
        outlier_mask = z_scores > self.threshold
        outliers = self.df.loc[ages.index[outlier_mask]]
        
        result = {
            "total_outliers": len(outliers),
            "threshold": self.threshold,
            "outlier_ages": outliers['age'].describe().to_dict() if len(outliers) > 0 else {},
            "examples": outliers[['age', 'severity_clean']].head(10).to_dict('records') if 'severity_clean' in outliers.columns else []
        }
        
        self.anomalies["age_outliers"] = result
        return result
    
    def detect_hourly_outliers(self) -> Dict:
        """Find hours with unusually high/low accident counts."""
        if 'hour' not in self.df.columns:
            return {"error": "Hour column not found"}
        
        hourly_counts = self.df.groupby('hour').size()
        z_scores = stats.zscore(hourly_counts)
        
        anomalous_hours = []
        for hour, z in zip(hourly_counts.index, z_scores):
            if abs(z) > self.threshold:
                anomalous_hours.append({
                    "hour": int(hour),
                    "accident_count": int(hourly_counts[hour]),
                    "z_score": round(z, 2),
                    "type": "high" if z > 0 else "low"
                })
        
        result = {
            "anomalous_hours": anomalous_hours,
            "mean_hourly_accidents": round(hourly_counts.mean(), 1),
            "std_hourly_accidents": round(hourly_counts.std(), 1)
        }
        
        self.anomalies["hourly_outliers"] = result
        return result
    
    def detect_severity_rate_outliers(self) -> Dict:
        """Find locations with unusual severity rates."""
        if 'severity_clean' not in self.df.columns:
            return {"error": "Severity column not found"}
        
        # Find location column
        location_col = None
        for col in ['location', 'municipality', 'province', 'GEMEENTENA']:
            if col in self.df.columns:
                location_col = col
                break
        
        if location_col is None:
            return {"error": "No location column found"}
        
        # Calculate fatality rate by location
        location_stats = self.df.groupby(location_col).agg({
            'severity_clean': lambda x: (x == 'fatal').mean() * 100
        }).rename(columns={'severity_clean': 'fatality_rate'})
        
        location_stats['count'] = self.df.groupby(location_col).size()
        
        # Only consider locations with significant sample size
        location_stats = location_stats[location_stats['count'] >= 10]
        
        if len(location_stats) > 0:
            z_scores = stats.zscore(location_stats['fatality_rate'])
            
            anomalous_locations = []
            for (loc, row), z in zip(location_stats.iterrows(), z_scores):
                if abs(z) > 2:  # Slightly lower threshold for severity
                    anomalous_locations.append({
                        "location": str(loc),
                        "fatality_rate": round(row['fatality_rate'], 2),
                        "accident_count": int(row['count']),
                        "z_score": round(z, 2),
                        "risk_level": "critical" if z > 3 else "high" if z > 2 else "elevated"
                    })
            
            result = {
                "anomalous_locations": sorted(anomalous_locations, key=lambda x: x['z_score'], reverse=True),
                "mean_fatality_rate": round(location_stats['fatality_rate'].mean(), 2),
                "overall_fatality_rate": round((self.df['severity_clean'] == 'fatal').mean() * 100, 2)
            }
        else:
            result = {"error": "Not enough data for location analysis"}
        
        self.anomalies["severity_rate_outliers"] = result
        return result
    
    def run_all(self) -> Dict:
        """Run all Z-score based detections."""
        self.detect_age_outliers()
        self.detect_hourly_outliers()
        self.detect_severity_rate_outliers()
        return self.anomalies


class LocationHotspotDetector:
    """
    Method 2: Location-Based Hotspot Anomalies
    Identifies geographic clusters of accidents.
    """
    
    def __init__(self, df: pd.DataFrame, top_n: int = TOP_LOCATIONS_COUNT):
        self.df = df
        self.top_n = top_n
        self.hotspots = {}
    
    def detect_statistical_hotspots(self) -> Dict:
        """Find locations with > mean + 2*std accidents."""
        # Find location column
        location_col = None
        for col in ['location', 'municipality', 'province', 'GEMEENTENA']:
            if col in self.df.columns:
                location_col = col
                break
        
        if location_col is None:
            return {"error": "No location column found"}
        
        location_counts = self.df.groupby(location_col).size()
        mean_count = location_counts.mean()
        std_count = location_counts.std()
        threshold = mean_count + 2 * std_count
        
        hotspots = location_counts[location_counts > threshold].sort_values(ascending=False)
        
        hotspot_details = []
        for loc, count in hotspots.items():
            subset = self.df[self.df[location_col] == loc]
            
            detail = {
                "location": str(loc),
                "accident_count": int(count),
                "percentile": round(stats.percentileofscore(location_counts, count), 1),
                "risk_multiplier": round(count / mean_count, 1)
            }
            
            # Add severity breakdown if available
            if 'severity_clean' in subset.columns:
                severity_dist = subset['severity_clean'].value_counts(normalize=True) * 100
                detail["severity_distribution"] = severity_dist.round(1).to_dict()
                detail["fatality_rate"] = round(severity_dist.get('fatal', 0), 2)
            
            # Add peak hours if available
            if 'hour' in subset.columns:
                peak_hours = subset['hour'].value_counts().head(3).index.tolist()
                detail["peak_hours"] = [int(h) for h in peak_hours]
            
            hotspot_details.append(detail)
        
        result = {
            "threshold": round(threshold, 1),
            "mean_accidents": round(mean_count, 1),
            "std_accidents": round(std_count, 1),
            "hotspot_count": len(hotspots),
            "hotspots": hotspot_details[:self.top_n]
        }
        
        self.hotspots["statistical_hotspots"] = result
        return result
    
    def detect_coordinate_clusters(self) -> Dict:
        """Use DBSCAN to find geographic clusters."""
        if 'latitude' not in self.df.columns or 'longitude' not in self.df.columns:
            return {"info": "No coordinate data available for clustering"}
        
        coords = self.df[['latitude', 'longitude']].dropna()
        
        if len(coords) < 100:
            return {"info": "Insufficient coordinate data for clustering"}
        
        # Normalize coordinates
        scaler = StandardScaler()
        coords_scaled = scaler.fit_transform(coords)
        
        # DBSCAN clustering
        clustering = DBSCAN(eps=0.3, min_samples=10).fit(coords_scaled)
        
        # Analyze clusters
        labels = clustering.labels_
        n_clusters = len(set(labels)) - (1 if -1 in labels else 0)
        
        cluster_info = []
        for label in range(n_clusters):
            mask = labels == label
            cluster_coords = coords[mask]
            
            cluster_info.append({
                "cluster_id": int(label),
                "accident_count": int(mask.sum()),
                "center_lat": round(cluster_coords['latitude'].mean(), 4),
                "center_lng": round(cluster_coords['longitude'].mean(), 4)
            })
        
        result = {
            "n_clusters": n_clusters,
            "noise_points": int((labels == -1).sum()),
            "clusters": sorted(cluster_info, key=lambda x: x['accident_count'], reverse=True)[:10]
        }
        
        self.hotspots["coordinate_clusters"] = result
        return result
    
    def run_all(self) -> Dict:
        """Run all hotspot detection methods."""
        self.detect_statistical_hotspots()
        self.detect_coordinate_clusters()
        return self.hotspots


class TemporalAnomalyDetector:
    """
    Method 3: Temporal Anomaly Analysis
    Identifies unusual time patterns.
    """
    
    def __init__(self, df: pd.DataFrame):
        self.df = df
        self.anomalies = {}
    
    def detect_peak_patterns(self) -> Dict:
        """Identify peak accident times."""
        peaks = {}
        
        # Hourly peaks
        if 'hour' in self.df.columns:
            hourly = self.df['hour'].dropna().value_counts().sort_index()
            if len(hourly) > 0:
                mean_h = hourly.mean()
                peaks["hourly"] = {
                    "peak_hours": hourly.nlargest(3).to_dict(),
                    "low_hours": hourly.nsmallest(3).to_dict(),
                    "morning_rush": int(hourly.loc[hourly.index.isin([7, 8, 9])].sum()) if any(hourly.index.isin([7, 8, 9])) else 0,
                    "evening_rush": int(hourly.loc[hourly.index.isin([17, 18, 19])].sum()) if any(hourly.index.isin([17, 18, 19])) else 0,
                    "commute_percentage": 0  # Will calculate below
                }
                morning = hourly.loc[hourly.index.isin([7, 8, 9])].sum() if any(hourly.index.isin([7, 8, 9])) else 0
                evening = hourly.loc[hourly.index.isin([17, 18, 19])].sum() if any(hourly.index.isin([17, 18, 19])) else 0
                total = hourly.sum()
                if total > 0:
                    peaks["hourly"]["commute_percentage"] = round((morning + evening) / total * 100, 1)
        
        # Daily peaks
        if 'day_of_week' in self.df.columns:
            daily = self.df['day_of_week'].dropna().value_counts()
            if len(daily) > 0:
                # Reorder days
                day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
                daily = daily.reindex([d for d in day_order if d in daily.index])
                
                if len(daily) > 0:
                    peaks["daily"] = {
                        "distribution": daily.to_dict(),
                        "peak_day": daily.idxmax(),
                        "low_day": daily.idxmin(),
                        "weekday_avg": round(daily.head(5).mean() if len(daily) >= 5 else daily.mean(), 1),
                        "weekend_avg": round(daily.tail(2).mean() if len(daily) >= 7 else daily.mean(), 1)
                    }
        
        # Monthly peaks
        if 'month' in self.df.columns:
            monthly = self.df['month'].dropna().value_counts().sort_index()
            if len(monthly) > 0:
                peaks["monthly"] = {
                    "distribution": monthly.to_dict(),
                    "peak_month": int(monthly.idxmax()),
                    "low_month": int(monthly.idxmin()),
                    "seasonal_variation": round(monthly.std() / monthly.mean() * 100, 1) if monthly.mean() > 0 else 0
                }
        
        self.anomalies["peak_patterns"] = peaks
        return peaks
    
    def detect_weather_impact(self) -> Dict:
        """Analyze weather correlation with accidents."""
        # Try to find weather or similar column
        weather_col = None
        for col in ['weather_clean', 'weather', 'WEGSITUATI', 'road_situation']:
            if col in self.df.columns:
                weather_col = col
                break
        
        if weather_col is None:
            # Use weekend/rush hour as proxy
            if 'is_rush_hour' in self.df.columns and 'severity_clean' in self.df.columns:
                rush_hour_severity = self.df.groupby('is_rush_hour')['severity_clean'].value_counts(normalize=True).unstack()
                
                result = {
                    "proxy_analysis": "Using rush hour as risk factor",
                    "rush_hour_impact": {
                        "rush_hour_serious_fatal_rate": round((rush_hour_severity.loc[True, ['serious', 'fatal']].sum() if True in rush_hour_severity.index else 0) * 100, 1),
                        "non_rush_serious_fatal_rate": round((rush_hour_severity.loc[False, ['serious', 'fatal']].sum() if False in rush_hour_severity.index else 0) * 100, 1)
                    }
                }
            else:
                result = {"info": "No weather or proxy data available"}
        else:
            weather_dist = self.df[weather_col].value_counts()
            
            if 'severity_clean' in self.df.columns:
                weather_severity = self.df.groupby(weather_col)['severity_clean'].value_counts(normalize=True).unstack()
                weather_severity = weather_severity.fillna(0) * 100
                
                result = {
                    "weather_distribution": weather_dist.to_dict(),
                    "severity_by_weather": weather_severity.round(1).to_dict()
                }
            else:
                result = {
                    "weather_distribution": weather_dist.to_dict()
                }
        
        self.anomalies["weather_impact"] = result
        return result
    
    def run_all(self) -> Dict:
        """Run all temporal anomaly detection."""
        self.detect_peak_patterns()
        self.detect_weather_impact()
        return self.anomalies


class SeverityAnomalyDetector:
    """
    Method 4: Severity Anomaly Clustering
    Identifies locations/times with disproportionately severe outcomes.
    """
    
    def __init__(self, df: pd.DataFrame):
        self.df = df
        self.anomalies = {}
    
    def detect_severity_clusters(self) -> Dict:
        """Find locations with unusual severity patterns."""
        if 'severity_clean' not in self.df.columns:
            return {"error": "Severity column not found"}
        
        # Find location column
        location_col = None
        for col in ['location', 'municipality', 'province', 'GEMEENTENA']:
            if col in self.df.columns:
                location_col = col
                break
        
        if location_col is None:
            return {"error": "No location column found"}
        
        # Calculate expected vs actual fatality
        expected_fatality_rate = (self.df['severity_clean'] == 'fatal').mean()
        
        location_severity = self.df.groupby(location_col).agg({
            'severity_clean': [
                ('total', 'count'),
                ('fatal_count', lambda x: (x == 'fatal').sum()),
                ('serious_count', lambda x: (x == 'serious').sum())
            ]
        })
        location_severity.columns = ['total', 'fatal_count', 'serious_count']
        
        # Filter for significant sample sizes
        location_severity = location_severity[location_severity['total'] >= 10]
        
        location_severity['fatality_rate'] = location_severity['fatal_count'] / location_severity['total'] * 100
        location_severity['expected_fatal'] = location_severity['total'] * expected_fatality_rate
        location_severity['excess_fatalities'] = location_severity['fatal_count'] - location_severity['expected_fatal']
        location_severity['risk_ratio'] = location_severity['fatality_rate'] / (expected_fatality_rate * 100)
        
        # Find anomalous locations (risk ratio > 2)
        anomalous = location_severity[location_severity['risk_ratio'] > 2].sort_values('risk_ratio', ascending=False)
        
        result = {
            "expected_fatality_rate": round(expected_fatality_rate * 100, 2),
            "anomalous_location_count": len(anomalous),
            "critical_locations": [
                {
                    "location": str(idx),
                    "total_accidents": int(row['total']),
                    "fatal_count": int(row['fatal_count']),
                    "fatality_rate": round(row['fatality_rate'], 2),
                    "risk_ratio": round(row['risk_ratio'], 1),
                    "excess_fatalities": round(row['excess_fatalities'], 1)
                }
                for idx, row in anomalous.head(10).iterrows()
            ]
        }
        
        self.anomalies["severity_clusters"] = result
        return result
    
    def run_all(self) -> Dict:
        """Run severity anomaly detection."""
        self.detect_severity_clusters()
        return self.anomalies


class RiskProfileDetector:
    """
    Method 5: Risk Profile Identification
    Identifies high-risk demographic and temporal combinations.
    """
    
    def __init__(self, df: pd.DataFrame):
        self.df = df
        self.profiles = {}
    
    def identify_risk_profiles(self) -> Dict:
        """Create risk profiles based on multiple factors."""
        if 'severity_clean' not in self.df.columns:
            return {"error": "Severity column not found"}
        
        # Create severity score
        severity_map = {'minor': 0, 'serious': 1, 'fatal': 2, 'property_only': 0}
        self.df['severity_score'] = self.df['severity_clean'].map(severity_map)
        
        profiles = []
        
        # Age groups
        if 'age' in self.df.columns:
            age_bins = [0, 18, 30, 45, 60, 75, 120]
            age_labels = ['0-17', '18-29', '30-44', '45-59', '60-74', '75+']
            self.df['age_bin'] = pd.cut(self.df['age'], bins=age_bins, labels=age_labels)
            
            for age_group in age_labels:
                subset = self.df[self.df['age_bin'] == age_group]
                if len(subset) >= 10:
                    serious_fatal_rate = ((subset['severity_clean'] == 'serious') | 
                                         (subset['severity_clean'] == 'fatal')).mean() * 100
                    profiles.append({
                        "type": "age_group",
                        "category": age_group,
                        "count": len(subset),
                        "serious_fatal_rate": round(serious_fatal_rate, 1),
                        "risk_level": "high" if serious_fatal_rate > 30 else "medium" if serious_fatal_rate > 15 else "low"
                    })
        
        # Time profiles
        if 'hour_category' in self.df.columns:
            for time_cat in self.df['hour_category'].unique():
                if pd.isna(time_cat):
                    continue
                subset = self.df[self.df['hour_category'] == time_cat]
                if len(subset) >= 10:
                    serious_fatal_rate = ((subset['severity_clean'] == 'serious') | 
                                         (subset['severity_clean'] == 'fatal')).mean() * 100
                    profiles.append({
                        "type": "time_category",
                        "category": str(time_cat),
                        "count": len(subset),
                        "serious_fatal_rate": round(serious_fatal_rate, 1),
                        "risk_level": "high" if serious_fatal_rate > 30 else "medium" if serious_fatal_rate > 15 else "low"
                    })
        
        # Combined high-risk profile
        if 'age' in self.df.columns and 'is_rush_hour' in self.df.columns:
            high_risk = self.df[(self.df['age'] >= 55) & (self.df['is_rush_hour'] == True)]
            if len(high_risk) >= 10:
                serious_fatal_rate = ((high_risk['severity_clean'] == 'serious') | 
                                     (high_risk['severity_clean'] == 'fatal')).mean() * 100
                profiles.append({
                    "type": "combined_high_risk",
                    "category": "Age 55+ during rush hour",
                    "count": len(high_risk),
                    "serious_fatal_rate": round(serious_fatal_rate, 1),
                    "risk_level": "critical" if serious_fatal_rate > 40 else "high"
                })
        
        result = {
            "profiles": sorted(profiles, key=lambda x: x['serious_fatal_rate'], reverse=True),
            "highest_risk_category": profiles[0] if profiles else None
        }
        
        self.profiles["risk_profiles"] = result
        return result
    
    def run_all(self) -> Dict:
        """Run risk profile identification."""
        self.identify_risk_profiles()
        return self.profiles


class TrendAnalyzer:
    """
    Method 6: Trend and Change Point Analysis
    Detects where accident patterns change significantly.
    """
    
    def __init__(self, df: pd.DataFrame):
        self.df = df
        self.trends = {}
    
    def analyze_monthly_trends(self) -> Dict:
        """Detect monthly trend changes."""
        if 'month' not in self.df.columns:
            return {"error": "Month column not found"}
        
        monthly = self.df.groupby('month').size()
        
        # Calculate month-over-month changes
        changes = monthly.pct_change() * 100
        
        # Identify significant changes (>15%)
        significant_changes = []
        for month, change in changes.items():
            if abs(change) > 15:
                significant_changes.append({
                    "month": int(month),
                    "change_percent": round(change, 1),
                    "direction": "increase" if change > 0 else "decrease"
                })
        
        result = {
            "monthly_counts": monthly.to_dict(),
            "monthly_changes": changes.round(1).to_dict(),
            "significant_changes": significant_changes,
            "trend_direction": "increasing" if monthly.iloc[-3:].mean() > monthly.iloc[:3].mean() else "decreasing"
        }
        
        self.trends["monthly_trends"] = result
        return result
    
    def detect_seasonality(self) -> Dict:
        """Detect seasonal patterns."""
        result = {"info": "No seasonal data available"}
        
        if 'season' in self.df.columns:
            season_data = self.df['season'].dropna()
            if len(season_data) > 0:
                seasonal = season_data.value_counts()
                if len(seasonal) > 0:
                    seasonal_normalized = (seasonal / seasonal.sum() * 100).round(1)
                    result = {
                        "seasonal_distribution": seasonal.to_dict(),
                        "seasonal_percentage": seasonal_normalized.to_dict(),
                        "peak_season": seasonal.idxmax(),
                        "low_season": seasonal.idxmin()
                    }
        elif 'month' in self.df.columns:
            # Derive seasons from months
            month_data = self.df['month'].dropna()
            if len(month_data) > 0:
                season_map = {
                    12: 'winter', 1: 'winter', 2: 'winter',
                    3: 'spring', 4: 'spring', 5: 'spring',
                    6: 'summer', 7: 'summer', 8: 'summer',
                    9: 'fall', 10: 'fall', 11: 'fall'
                }
                derived_seasons = month_data.map(season_map).dropna()
                if len(derived_seasons) > 0:
                    seasonal = derived_seasons.value_counts()
                    if len(seasonal) > 0:
                        result = {
                            "seasonal_distribution": seasonal.to_dict(),
                            "peak_season": seasonal.idxmax(),
                            "low_season": seasonal.idxmin()
                        }
        
        self.trends["seasonality"] = result
        return result
    
    def run_all(self) -> Dict:
        """Run all trend analysis."""
        self.analyze_monthly_trends()
        self.detect_seasonality()
        return self.trends


class MahalanobisDetector:
    """
    Method 7: Mahalanobis Distance Multivariate Outliers
    Finds unusual combinations of characteristics.
    """
    
    def __init__(self, df: pd.DataFrame):
        self.df = df
        self.outliers = {}
    
    def detect_multivariate_outliers(self) -> Dict:
        """Find records with unusual feature combinations."""
        # Select numeric features
        feature_cols = []
        for col in ['age', 'hour', 'severity_numeric', 'month']:
            if col in self.df.columns:
                feature_cols.append(col)
        
        if len(feature_cols) < 2:
            return {"error": "Not enough numeric features for multivariate analysis"}
        
        # Prepare data
        features = self.df[feature_cols].dropna()
        
        if len(features) < 100:
            return {"error": "Insufficient data for Mahalanobis analysis"}
        
        # Calculate Mahalanobis distance
        try:
            mean = features.mean()
            cov = features.cov()
            cov_inv = np.linalg.inv(cov)
            
            distances = []
            for idx, row in features.iterrows():
                d = mahalanobis(row, mean, cov_inv)
                distances.append((idx, d))
            
            # Chi-square threshold for outliers (p < 0.001)
            threshold = stats.chi2.ppf(0.999, df=len(feature_cols))
            
            outlier_indices = [idx for idx, d in distances if d > threshold]
            outlier_records = self.df.loc[outlier_indices]
            
            result = {
                "features_used": feature_cols,
                "threshold": round(threshold, 2),
                "outlier_count": len(outlier_indices),
                "outlier_percentage": round(len(outlier_indices) / len(features) * 100, 2),
                "sample_outliers": outlier_records[feature_cols].head(10).to_dict('records')
            }
        except Exception as e:
            result = {"error": f"Calculation error: {str(e)}"}
        
        self.outliers["mahalanobis_outliers"] = result
        return result
    
    def run_all(self) -> Dict:
        """Run Mahalanobis detection."""
        self.detect_multivariate_outliers()
        return self.outliers


class AnomalyDetectionEngine:
    """
    Main class combining all 7 anomaly detection methods.
    """
    
    def __init__(self, df: pd.DataFrame):
        self.df = df
        self.detectors = {
            "zscore": ZScoreAnomalyDetector(df),
            "hotspots": LocationHotspotDetector(df),
            "temporal": TemporalAnomalyDetector(df),
            "severity": SeverityAnomalyDetector(df),
            "risk_profiles": RiskProfileDetector(df),
            "trends": TrendAnalyzer(df),
            "mahalanobis": MahalanobisDetector(df)
        }
        self.all_results = {}
    
    def run_full_detection(self, save_output: bool = True) -> Dict:
        """Run all 7 anomaly detection methods."""
        print("=" * 60)
        print("ANOMALY DETECTION ENGINE")
        print("=" * 60)
        
        for name, detector in self.detectors.items():
            print(f"\nRunning {name} detection...")
            self.all_results[name] = detector.run_all()
        
        if save_output:
            # Save to JSON
            output_path = DATA_EXPORT_DIR / "anomaly_detection_results.json"
            with open(output_path, 'w') as f:
                json.dump(self.all_results, f, indent=2, default=str)
            print(f"\nResults saved to {output_path}")
            
            # Generate text report
            self.generate_report()
        
        return self.all_results
    
    def generate_report(self):
        """Generate anomaly detection report."""
        report = []
        report.append("=" * 60)
        report.append("ANOMALY DETECTION REPORT")
        report.append("Cycling Safety Analysis - Netherlands")
        report.append("=" * 60)
        
        # Executive Summary
        report.append("\nEXECUTIVE SUMMARY")
        report.append("-" * 40)
        
        # Count key findings
        findings_count = 0
        
        if "zscore" in self.all_results:
            zscore = self.all_results["zscore"]
            if "age_outliers" in zscore:
                findings_count += zscore["age_outliers"].get("total_outliers", 0)
            if "severity_rate_outliers" in zscore:
                findings_count += len(zscore["severity_rate_outliers"].get("anomalous_locations", []))
        
        if "hotspots" in self.all_results:
            hotspots = self.all_results["hotspots"]
            if "statistical_hotspots" in hotspots:
                findings_count += hotspots["statistical_hotspots"].get("hotspot_count", 0)
        
        report.append(f"Total anomalies detected: {findings_count}")
        report.append("")
        
        # Method-by-method findings
        for method, results in self.all_results.items():
            report.append(f"\n{method.upper().replace('_', ' ')}")
            report.append("-" * 40)
            report.append(json.dumps(results, indent=2, default=str)[:500] + "...")
        
        # Save report
        report_path = REPORTS_DIR / "anomaly_detection_report.txt"
        with open(report_path, 'w') as f:
            f.write('\n'.join(report))
        print(f"Report saved to {report_path}")
    
    def get_summary(self) -> Dict:
        """Get a summary of key findings."""
        summary = {
            "total_records_analyzed": len(self.df),
            "detection_methods_used": list(self.detectors.keys()),
            "key_findings": []
        }
        
        # Extract key findings from each detector
        if "hotspots" in self.all_results:
            hotspots = self.all_results["hotspots"].get("statistical_hotspots", {})
            if hotspots.get("hotspots"):
                summary["key_findings"].append({
                    "type": "Geographic Hotspots",
                    "count": hotspots.get("hotspot_count", 0),
                    "top_location": hotspots["hotspots"][0]["location"] if hotspots["hotspots"] else None
                })
        
        if "severity" in self.all_results:
            severity = self.all_results["severity"].get("severity_clusters", {})
            if severity.get("critical_locations"):
                summary["key_findings"].append({
                    "type": "High Severity Locations",
                    "count": severity.get("anomalous_location_count", 0),
                    "highest_risk_location": severity["critical_locations"][0]["location"]
                })
        
        if "risk_profiles" in self.all_results:
            profiles = self.all_results["risk_profiles"].get("risk_profiles", {})
            if profiles.get("highest_risk_category"):
                summary["key_findings"].append({
                    "type": "High Risk Profile",
                    "category": profiles["highest_risk_category"]["category"],
                    "risk_rate": profiles["highest_risk_category"]["serious_fatal_rate"]
                })
        
        return summary


def main():
    """Run anomaly detection on cleaned data."""
    from config import PROCESSED_DATA_DIR
    
    # Load cleaned data
    data_path = PROCESSED_DATA_DIR / "accidents_cleaned.csv"
    
    if not data_path.exists():
        print(f"Cleaned data not found at {data_path}")
        print("Please run data_cleaning.py first.")
        return
    
    df = pd.read_csv(data_path)
    print(f"Loaded {len(df):,} records")
    
    # Run anomaly detection
    engine = AnomalyDetectionEngine(df)
    results = engine.run_full_detection()
    
    # Print summary
    print("\n" + "=" * 60)
    print("DETECTION COMPLETE")
    print("=" * 60)
    summary = engine.get_summary()
    print(json.dumps(summary, indent=2, default=str))


if __name__ == "__main__":
    main()
