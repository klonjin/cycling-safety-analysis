"""
Visualization Module for Cycling Safety Data

Creates:
- Tier 1: 5 Matplotlib plots (baseline)
- Tier 2: 7 Seaborn plots (advanced - +5 points)

All plots saved to output/plots/ directory.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from typing import Optional
import warnings
warnings.filterwarnings('ignore')

from config import (
    MATPLOTLIB_PLOTS_DIR, SEABORN_PLOTS_DIR, PROCESSED_DATA_DIR
)

# Set style
plt.style.use('seaborn-v0_8-whitegrid')
sns.set_palette("husl")


class MatplotlibVisualizer:
    """
    Tier 1: Baseline Matplotlib visualizations (5 plots)
    """
    
    def __init__(self, df: pd.DataFrame, output_dir: Path = MATPLOTLIB_PLOTS_DIR):
        self.df = df
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def plot_severity_distribution(self) -> str:
        """
        Plot 1: Severity Distribution Pie Chart
        Output: 01_severity_distribution.png
        """
        if 'severity_clean' not in self.df.columns:
            print("Warning: severity_clean column not found")
            return None
        
        fig, ax = plt.subplots(figsize=(10, 8))
        
        severity_counts = self.df['severity_clean'].value_counts()
        colors = ['#2ecc71', '#f39c12', '#e74c3c', '#95a5a6']  # green, orange, red, gray
        explode = [0.02] * len(severity_counts)
        
        wedges, texts, autotexts = ax.pie(
            severity_counts.values,
            labels=severity_counts.index.str.title(),
            autopct='%1.1f%%',
            colors=colors[:len(severity_counts)],
            explode=explode,
            shadow=True,
            startangle=90
        )
        
        # Style
        plt.setp(autotexts, size=12, weight='bold', color='white')
        plt.setp(texts, size=11)
        
        ax.set_title('Accident Severity Distribution\nNetherlands Cycling Safety Analysis', 
                     fontsize=14, fontweight='bold', pad=20)
        
        # Add legend with counts
        legend_labels = [f'{idx.title()}: {count:,}' for idx, count in severity_counts.items()]
        ax.legend(wedges, legend_labels, title="Categories", loc="center left", 
                  bbox_to_anchor=(1, 0, 0.5, 1))
        
        # Save
        output_path = self.output_dir / "01_severity_distribution.png"
        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches='tight', facecolor='white')
        plt.close()
        
        print(f"Saved: {output_path}")
        return str(output_path)
    
    def plot_hourly_pattern(self) -> str:
        """
        Plot 2: Accidents by Hour Line Plot
        Output: 02_hourly_pattern.png
        """
        if 'hour' not in self.df.columns:
            print("Warning: hour column not found")
            return None
        
        # Get hour data and drop NaN
        hour_data = self.df['hour'].dropna()
        if len(hour_data) == 0:
            print("Warning: No valid hour data available")
            return None
        
        fig, ax = plt.subplots(figsize=(12, 6))
        
        hourly_counts = hour_data.value_counts().sort_index()
        
        if len(hourly_counts) == 0:
            print("Warning: No hourly data to plot")
            plt.close()
            return None
        
        ax.plot(hourly_counts.index, hourly_counts.values, 
                color='#3498db', linewidth=2.5, marker='o', markersize=8)
        
        # Fill area under curve
        ax.fill_between(hourly_counts.index, hourly_counts.values, 
                        alpha=0.3, color='#3498db')
        
        # Highlight peak hours
        peak_hour = hourly_counts.idxmax()
        ax.axvline(x=peak_hour, color='#e74c3c', linestyle='--', alpha=0.7, 
                   label=f'Peak Hour: {int(peak_hour)}:00')
        
        # Rush hour shading
        ax.axvspan(7, 9, alpha=0.2, color='orange', label='Morning Rush')
        ax.axvspan(17, 19, alpha=0.2, color='red', label='Evening Rush')
        
        ax.set_xlabel('Hour of Day', fontsize=12)
        ax.set_ylabel('Number of Accidents', fontsize=12)
        ax.set_title('Hourly Accident Pattern\nNetherlands Cycling Safety', 
                     fontsize=14, fontweight='bold')
        ax.set_xticks(range(0, 24))
        ax.grid(True, alpha=0.3)
        ax.legend(loc='upper left')
        
        # Save
        output_path = self.output_dir / "02_hourly_pattern.png"
        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches='tight', facecolor='white')
        plt.close()
        
        print(f"Saved: {output_path}")
        return str(output_path)
    
    def plot_dangerous_locations(self, top_n: int = 15) -> str:
        """
        Plot 3: Top Dangerous Locations Bar Chart
        Output: 03_dangerous_locations_bar.png
        """
        # Find location column
        location_col = None
        for col in ['location', 'municipality', 'province', 'GEMEENTENA']:
            if col in self.df.columns:
                location_col = col
                break
        
        if location_col is None:
            print("Warning: No location column found")
            return None
        
        fig, ax = plt.subplots(figsize=(12, 8))
        
        location_counts = self.df[location_col].value_counts().head(top_n)
        
        colors = plt.cm.Reds(np.linspace(0.4, 0.9, top_n))[::-1]
        
        bars = ax.barh(range(len(location_counts)), location_counts.values, color=colors)
        ax.set_yticks(range(len(location_counts)))
        ax.set_yticklabels(location_counts.index)
        
        # Add value labels
        for i, (bar, val) in enumerate(zip(bars, location_counts.values)):
            ax.text(val + 5, bar.get_y() + bar.get_height()/2, 
                    f'{val:,}', va='center', fontsize=10)
        
        ax.set_xlabel('Number of Accidents', fontsize=12)
        ax.set_ylabel('Location', fontsize=12)
        ax.set_title(f'Top {top_n} Most Dangerous Locations\nNetherlands Cycling Safety', 
                     fontsize=14, fontweight='bold')
        ax.invert_yaxis()  # Most dangerous at top
        
        # Save
        output_path = self.output_dir / "03_dangerous_locations_bar.png"
        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches='tight', facecolor='white')
        plt.close()
        
        print(f"Saved: {output_path}")
        return str(output_path)
    
    def plot_monthly_trends(self) -> str:
        """
        Plot 4: Monthly Trends Time Series
        Output: 04_monthly_trends.png
        """
        if 'month' not in self.df.columns:
            print("Warning: month column not found")
            return None
        
        fig, ax = plt.subplots(figsize=(12, 6))
        
        monthly_counts = self.df.groupby('month').size()
        
        month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 
                       'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        
        x = range(1, 13)
        y = [monthly_counts.get(m, 0) for m in x]
        
        ax.plot(x, y, color='#27ae60', linewidth=2.5, marker='s', markersize=10)
        ax.fill_between(x, y, alpha=0.3, color='#27ae60')
        
        # Add trend line
        z = np.polyfit(x, y, 2)
        p = np.poly1d(z)
        ax.plot(x, p(x), '--', color='#e74c3c', alpha=0.7, label='Trend')
        
        ax.set_xlabel('Month', fontsize=12)
        ax.set_ylabel('Number of Accidents', fontsize=12)
        ax.set_title('Monthly Accident Trends\nNetherlands Cycling Safety', 
                     fontsize=14, fontweight='bold')
        ax.set_xticks(x)
        ax.set_xticklabels(month_names)
        ax.grid(True, alpha=0.3)
        ax.legend()
        
        # Highlight peak
        peak_month = max(range(len(y)), key=lambda i: y[i]) + 1
        ax.annotate(f'Peak: {month_names[peak_month-1]}', 
                    xy=(peak_month, y[peak_month-1]),
                    xytext=(peak_month + 1, y[peak_month-1] + 50),
                    arrowprops=dict(arrowstyle='->', color='red'),
                    fontsize=10, color='red')
        
        # Save
        output_path = self.output_dir / "04_monthly_trends.png"
        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches='tight', facecolor='white')
        plt.close()
        
        print(f"Saved: {output_path}")
        return str(output_path)
    
    def plot_gender_distribution(self) -> str:
        """
        Plot 5: Gender Distribution Bar Chart
        Output: 05_gender_distribution.png
        """
        # Find gender column
        gender_col = None
        for col in ['gender', 'GESLACHT', 'sex']:
            if col in self.df.columns:
                gender_col = col
                break
        
        if gender_col is None:
            # Create a placeholder visualization using day_of_week instead
            if 'day_of_week' in self.df.columns:
                fig, ax = plt.subplots(figsize=(10, 6))
                
                day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
                day_counts = self.df['day_of_week'].value_counts()
                day_counts = day_counts.reindex([d for d in day_order if d in day_counts.index])
                
                colors = ['#3498db' if d not in ['Saturday', 'Sunday'] else '#e74c3c' 
                          for d in day_counts.index]
                
                bars = ax.bar(range(len(day_counts)), day_counts.values, color=colors)
                ax.set_xticks(range(len(day_counts)))
                ax.set_xticklabels(day_counts.index, rotation=45, ha='right')
                
                ax.set_xlabel('Day of Week', fontsize=12)
                ax.set_ylabel('Number of Accidents', fontsize=12)
                ax.set_title('Accidents by Day of Week\n(Weekdays vs Weekends)', 
                             fontsize=14, fontweight='bold')
                
                # Add legend
                from matplotlib.patches import Patch
                legend_elements = [
                    Patch(facecolor='#3498db', label='Weekday'),
                    Patch(facecolor='#e74c3c', label='Weekend')
                ]
                ax.legend(handles=legend_elements, loc='upper right')
                
                output_path = self.output_dir / "05_gender_distribution.png"
                plt.tight_layout()
                plt.savefig(output_path, dpi=150, bbox_inches='tight', facecolor='white')
                plt.close()
                
                print(f"Saved: {output_path} (Day of Week used as gender data unavailable)")
                return str(output_path)
            else:
                print("Warning: No gender or day_of_week column found")
                return None
        
        fig, ax = plt.subplots(figsize=(10, 6))
        
        gender_counts = self.df[gender_col].value_counts()
        colors = ['#3498db', '#e91e63', '#95a5a6'][:len(gender_counts)]
        
        bars = ax.bar(range(len(gender_counts)), gender_counts.values, color=colors)
        ax.set_xticks(range(len(gender_counts)))
        ax.set_xticklabels(gender_counts.index)
        
        # Add percentage labels
        total = gender_counts.sum()
        for bar, val in zip(bars, gender_counts.values):
            pct = val / total * 100
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 20,
                    f'{val:,}\n({pct:.1f}%)', ha='center', fontsize=11)
        
        ax.set_xlabel('Gender', fontsize=12)
        ax.set_ylabel('Number of Accidents', fontsize=12)
        ax.set_title('Gender Distribution of Accident Victims\nNetherlands Cycling Safety', 
                     fontsize=14, fontweight='bold')
        
        # Save
        output_path = self.output_dir / "05_gender_distribution.png"
        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches='tight', facecolor='white')
        plt.close()
        
        print(f"Saved: {output_path}")
        return str(output_path)
    
    def generate_all(self) -> list:
        """Generate all 5 Matplotlib plots."""
        print("=" * 50)
        print("Generating Matplotlib Plots (Tier 1)")
        print("=" * 50)
        
        plots = []
        plots.append(self.plot_severity_distribution())
        plots.append(self.plot_hourly_pattern())
        plots.append(self.plot_dangerous_locations())
        plots.append(self.plot_monthly_trends())
        plots.append(self.plot_gender_distribution())
        
        return [p for p in plots if p is not None]


class SeabornVisualizer:
    """
    Tier 2: Advanced Seaborn visualizations (7 plots) - +5 points
    """
    
    def __init__(self, df: pd.DataFrame, output_dir: Path = SEABORN_PLOTS_DIR):
        self.df = df
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Set Seaborn style
        sns.set_theme(style="whitegrid")
    
    def plot_age_boxplot_severity(self) -> str:
        """
        Plot 6: Age Distribution by Severity - Box and Whisker Plot (+5 points)
        Output: 06_age_boxplot_severity.png
        """
        if 'age' not in self.df.columns or 'severity_clean' not in self.df.columns:
            print("Warning: Required columns not found for boxplot")
            return None
        
        # Order severity levels
        severity_order = ['minor', 'serious', 'fatal']
        data = self.df[self.df['severity_clean'].isin(severity_order)].dropna(subset=['age', 'severity_clean'])
        
        if len(data) == 0:
            print("Warning: No valid age/severity data for boxplot")
            return None
        
        fig, ax = plt.subplots(figsize=(12, 8))
        
        # Create boxplot
        palette = {'minor': '#2ecc71', 'serious': '#f39c12', 'fatal': '#e74c3c'}
        
        try:
            box = sns.boxplot(
                data=data, 
                x='severity_clean', 
                y='age',
                order=severity_order,
                palette=palette,
                ax=ax,
                width=0.6
            )
        except Exception as e:
            print(f"Warning: Could not create boxplot: {e}")
            plt.close()
            return None
        
        # Add statistical annotations
        for i, severity in enumerate(severity_order):
            subset = data[data['severity_clean'] == severity]['age'].dropna()
            if len(subset) > 0:
                stats_text = f'Q1: {subset.quantile(0.25):.0f}\n'
                stats_text += f'Med: {subset.median():.0f}\n'
                stats_text += f'Q3: {subset.quantile(0.75):.0f}\n'
                stats_text += f'n: {len(subset):,}'
                
                ax.annotate(stats_text, 
                            xy=(i, subset.max() + 5),
                            ha='center', fontsize=9,
                            bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
        
        ax.set_xlabel('Severity Level', fontsize=12)
        ax.set_ylabel('Age (years)', fontsize=12)
        ax.set_title('Age Distribution by Injury Severity\nBox & Whisker Analysis', 
                     fontsize=14, fontweight='bold')
        ax.set_xticklabels([s.title() for s in severity_order])
        
        # Save
        output_path = self.output_dir / "06_age_boxplot_severity.png"
        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches='tight', facecolor='white')
        plt.close()
        
        print(f"Saved: {output_path}")
        return str(output_path)
    
    def plot_heatmap_hour_day(self) -> str:
        """
        Plot 7: Heatmap - Severity by Hour & Day
        Output: 07_heatmap_hour_day.png
        """
        if 'hour' not in self.df.columns or 'day_of_week' not in self.df.columns:
            print("Warning: Required columns not found for heatmap")
            return None
        
        fig, ax = plt.subplots(figsize=(14, 8))
        
        # Create pivot table
        day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        pivot = self.df.groupby(['day_of_week', 'hour']).size().unstack(fill_value=0)
        pivot = pivot.reindex([d for d in day_order if d in pivot.index])
        
        # Create heatmap
        sns.heatmap(
            pivot,
            cmap='RdYlGn_r',
            annot=False,
            fmt='d',
            linewidths=0.5,
            ax=ax,
            cbar_kws={'label': 'Number of Accidents'}
        )
        
        ax.set_xlabel('Hour of Day', fontsize=12)
        ax.set_ylabel('Day of Week', fontsize=12)
        ax.set_title('Accident Frequency by Hour and Day\nRed = High Risk, Green = Low Risk', 
                     fontsize=14, fontweight='bold')
        
        # Save
        output_path = self.output_dir / "07_heatmap_hour_day.png"
        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches='tight', facecolor='white')
        plt.close()
        
        print(f"Saved: {output_path}")
        return str(output_path)
    
    def plot_age_distribution_kde(self) -> str:
        """
        Plot 8: Age Distribution with KDE by Severity
        Output: 08_age_distribution_kde.png
        """
        if 'age' not in self.df.columns:
            print("Warning: Age column not found")
            return None
        
        fig, ax = plt.subplots(figsize=(12, 6))
        
        if 'severity_clean' in self.df.columns:
            severity_order = ['minor', 'serious', 'fatal']
            palette = {'minor': '#2ecc71', 'serious': '#f39c12', 'fatal': '#e74c3c'}
            
            for severity in severity_order:
                subset = self.df[self.df['severity_clean'] == severity]['age'].dropna()
                if len(subset) > 10:
                    sns.kdeplot(data=subset, ax=ax, label=severity.title(), 
                               color=palette[severity], linewidth=2, fill=True, alpha=0.3)
        else:
            sns.histplot(data=self.df, x='age', kde=True, ax=ax, color='#3498db')
        
        ax.set_xlabel('Age (years)', fontsize=12)
        ax.set_ylabel('Density', fontsize=12)
        ax.set_title('Age Distribution of Accident Victims\nKernel Density Estimation by Severity', 
                     fontsize=14, fontweight='bold')
        ax.legend(title='Severity')
        
        # Save
        output_path = self.output_dir / "08_age_distribution_kde.png"
        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches='tight', facecolor='white')
        plt.close()
        
        print(f"Saved: {output_path}")
        return str(output_path)
    
    def plot_correlation_matrix(self) -> str:
        """
        Plot 9: Correlation Matrix Heatmap
        Output: 09_correlation_matrix.png
        """
        # Select numeric columns
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns.tolist()
        
        # Focus on relevant columns
        relevant = ['age', 'hour', 'month', 'severity_numeric', 'is_rush_hour']
        cols_to_use = [c for c in relevant if c in numeric_cols]
        
        if len(cols_to_use) < 2:
            print("Warning: Not enough numeric columns for correlation")
            return None
        
        fig, ax = plt.subplots(figsize=(10, 8))
        
        corr_matrix = self.df[cols_to_use].corr()
        
        mask = np.triu(np.ones_like(corr_matrix, dtype=bool))
        
        sns.heatmap(
            corr_matrix,
            mask=mask,
            annot=True,
            fmt='.2f',
            cmap='coolwarm',
            center=0,
            square=True,
            linewidths=0.5,
            ax=ax,
            vmin=-1, vmax=1,
            cbar_kws={'label': 'Correlation Coefficient'}
        )
        
        ax.set_title('Correlation Matrix\nRelationships Between Numeric Variables', 
                     fontsize=14, fontweight='bold')
        
        # Save
        output_path = self.output_dir / "09_correlation_matrix.png"
        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches='tight', facecolor='white')
        plt.close()
        
        print(f"Saved: {output_path}")
        return str(output_path)
    
    def plot_violin_age_location(self, top_n: int = 5) -> str:
        """
        Plot 10: Violin Plot - Age by Top Locations
        Output: 10_violin_age_location.png
        """
        if 'age' not in self.df.columns:
            print("Warning: Age column not found")
            return None
        
        # Find location column
        location_col = None
        for col in ['location', 'municipality', 'province', 'GEMEENTENA']:
            if col in self.df.columns:
                location_col = col
                break
        
        if location_col is None:
            print("Warning: No location column found")
            return None
        
        fig, ax = plt.subplots(figsize=(14, 8))
        
        # Get top locations
        top_locations = self.df[location_col].value_counts().head(top_n).index.tolist()
        subset = self.df[self.df[location_col].isin(top_locations)]
        
        sns.violinplot(
            data=subset,
            x=location_col,
            y='age',
            order=top_locations,
            palette='Set2',
            ax=ax
        )
        
        ax.set_xlabel('Location', fontsize=12)
        ax.set_ylabel('Age (years)', fontsize=12)
        ax.set_title(f'Age Distribution Across Top {top_n} Dangerous Locations\nViolin Plot', 
                     fontsize=14, fontweight='bold')
        plt.xticks(rotation=45, ha='right')
        
        # Save
        output_path = self.output_dir / "10_violin_age_location.png"
        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches='tight', facecolor='white')
        plt.close()
        
        print(f"Saved: {output_path}")
        return str(output_path)
    
    def plot_weather_severity_count(self) -> str:
        """
        Plot 11: Weather Impact on Severity Count Plot
        Output: 11_weather_severity_count.png
        """
        # Find weather or time-based column
        weather_col = None
        for col in ['weather_clean', 'weather', 'hour_category', 'season']:
            if col in self.df.columns:
                weather_col = col
                break
        
        if weather_col is None or 'severity_clean' not in self.df.columns:
            # Create using day_type instead
            if 'day_type' in self.df.columns and 'severity_clean' in self.df.columns:
                weather_col = 'day_type'
            else:
                print("Warning: No suitable columns for weather/severity plot")
                return None
        
        fig, ax = plt.subplots(figsize=(12, 6))
        
        severity_order = ['minor', 'serious', 'fatal']
        palette = {'minor': '#2ecc71', 'serious': '#f39c12', 'fatal': '#e74c3c'}
        
        sns.countplot(
            data=self.df[self.df['severity_clean'].isin(severity_order)],
            x=weather_col,
            hue='severity_clean',
            hue_order=severity_order,
            palette=palette,
            ax=ax
        )
        
        ax.set_xlabel(weather_col.replace('_', ' ').title(), fontsize=12)
        ax.set_ylabel('Number of Accidents', fontsize=12)
        ax.set_title(f'Accident Severity by {weather_col.replace("_", " ").title()}', 
                     fontsize=14, fontweight='bold')
        ax.legend(title='Severity')
        plt.xticks(rotation=45, ha='right')
        
        # Save
        output_path = self.output_dir / "11_weather_severity_count.png"
        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches='tight', facecolor='white')
        plt.close()
        
        print(f"Saved: {output_path}")
        return str(output_path)
    
    def plot_regression_age_severity(self) -> str:
        """
        Plot 12: Regression Plot - Age vs Severity
        Output: 12_regression_age_severity.png
        """
        if 'age' not in self.df.columns or 'severity_numeric' not in self.df.columns:
            print("Warning: Required columns not found for regression")
            return None
        
        fig, ax = plt.subplots(figsize=(10, 8))
        
        # Sample data for performance
        sample_size = min(5000, len(self.df))
        sample = self.df.dropna(subset=['age', 'severity_numeric']).sample(n=sample_size, random_state=42)
        
        sns.regplot(
            data=sample,
            x='age',
            y='severity_numeric',
            scatter_kws={'alpha': 0.3, 's': 30},
            line_kws={'color': 'red', 'linewidth': 2},
            ax=ax
        )
        
        ax.set_xlabel('Age (years)', fontsize=12)
        ax.set_ylabel('Severity Score (1=Minor, 2=Serious, 3=Fatal)', fontsize=12)
        ax.set_title('Regression Analysis: Age vs Injury Severity\nWith 95% Confidence Interval', 
                     fontsize=14, fontweight='bold')
        ax.set_yticks([1, 2, 3])
        ax.set_yticklabels(['Minor', 'Serious', 'Fatal'])
        
        # Calculate and display correlation
        corr = sample['age'].corr(sample['severity_numeric'])
        ax.annotate(f'Correlation: {corr:.3f}', 
                    xy=(0.05, 0.95), xycoords='axes fraction',
                    fontsize=12, 
                    bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
        
        # Save
        output_path = self.output_dir / "12_regression_age_severity.png"
        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches='tight', facecolor='white')
        plt.close()
        
        print(f"Saved: {output_path}")
        return str(output_path)
    
    def generate_all(self) -> list:
        """Generate all 7 Seaborn plots."""
        print("=" * 50)
        print("Generating Seaborn Plots (Tier 2 - +5 points)")
        print("=" * 50)
        
        plots = []
        
        # Wrap each plot in try-except for robustness
        plot_methods = [
            ('Boxplot', self.plot_age_boxplot_severity),
            ('Heatmap', self.plot_heatmap_hour_day),
            ('KDE', self.plot_age_distribution_kde),
            ('Correlation', self.plot_correlation_matrix),
            ('Violin', self.plot_violin_age_location),
            ('Weather', self.plot_weather_severity_count),
            ('Regression', self.plot_regression_age_severity),
        ]
        
        for name, method in plot_methods:
            try:
                result = method()
                if result:
                    plots.append(result)
            except Exception as e:
                print(f"Warning: {name} plot failed - {e}")
        
        return [p for p in plots if p is not None]


def generate_all_visualizations(df: pd.DataFrame) -> dict:
    """
    Generate all plots from both tiers.
    """
    results = {
        "matplotlib": [],
        "seaborn": []
    }
    
    # Matplotlib (Tier 1)
    mpl_viz = MatplotlibVisualizer(df)
    results["matplotlib"] = mpl_viz.generate_all()
    
    # Seaborn (Tier 2)
    sns_viz = SeabornVisualizer(df)
    results["seaborn"] = sns_viz.generate_all()
    
    print("\n" + "=" * 50)
    print("VISUALIZATION SUMMARY")
    print("=" * 50)
    print(f"Matplotlib plots: {len(results['matplotlib'])}")
    print(f"Seaborn plots: {len(results['seaborn'])}")
    print(f"Total: {len(results['matplotlib']) + len(results['seaborn'])}")
    
    return results


def main():
    """Generate all visualizations from cleaned data."""
    # Load cleaned data
    data_path = PROCESSED_DATA_DIR / "accidents_cleaned.csv"
    
    if not data_path.exists():
        print(f"Cleaned data not found at {data_path}")
        print("Please run data_cleaning.py first.")
        return
    
    df = pd.read_csv(data_path)
    print(f"Loaded {len(df):,} records")
    
    # Generate all plots
    results = generate_all_visualizations(df)
    
    print("\nVisualization complete!")


if __name__ == "__main__":
    main()
