import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from src.config import apply_clean_theme, PALETTES

class HousingAnalyzer:
    def __init__(self, filepath, output_dir):
        self.filepath = filepath
        self.output_dir = output_dir
        
        apply_clean_theme()
        self.df = self._load_and_clean_data()

    def _load_and_clean_data(self):
        df = pd.read_csv(self.filepath)
        # Clean potential census missing values (-666666666)
        for col in df.select_dtypes(include=np.number).columns:
            df[col] = df[col].apply(lambda x: np.nan if x < -1000 else x)
            
        # Feature Engineering: Calculate Vacancy Rate
        df['vacancy_rate'] = df['local_vacant_units_est'] / df['local_housing_units_est']
        return df

    def _save_plot(self, filename):
        output_path = os.path.join(self.output_dir, filename)
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()

    def plot_building_classes(self):
        plt.figure(figsize=(10, 5))
        top_classes = self.df['building_class'].value_counts().nlargest(6)
        
        sns.barplot(
            x=top_classes.values, 
            y=top_classes.index, 
            color=PALETTES["Mass"]["Mass01"]
        )
        
        plt.title("Top Building Infrastructure Types", pad=15, fontsize=14)
        plt.xlabel("Total Count")
        plt.ylabel("")
        self._save_plot('building_classes_bar.png')

    def plot_vacancy_scatter(self):
        plt.figure(figsize=(10, 6))
        
        # Add 'spice': Color-code by Income (Hue) and use a built-in continuous palette
        scatter = sns.scatterplot(
            data=self.df, 
            x='local_property_value_est', 
            y='vacancy_rate', 
            hue='local_hh_income_est',
            palette='flare',  # A clean, modern continuous color map
            alpha=0.7,
            edgecolor=None
        )
        
        # Calculate medians for structural reference lines
        med_val = self.df['local_property_value_est'].median()
        med_vac = self.df['vacancy_rate'].median()
        
        # Draw intersecting lines to create quadrants
        plt.axvline(med_val, color='#AAAAAA', linestyle=':', linewidth=1.5, label=f'Median Value (${med_val:,.0f})')
        plt.axhline(med_vac, color='#AAAAAA', linestyle='-.', linewidth=1.5, label=f'Median Vacancy ({med_vac:.1%})')
        
        plt.title("Vacancy Rate vs. Property Value (Colored by Income)", pad=15, fontsize=14)
        plt.xlabel("Estimated Property Value ($)")
        plt.ylabel("Vacancy Rate")
        
        # Clean up the legend and move it outside the plot so it doesn't cover data
        sns.move_legend(scatter, "upper left", bbox_to_anchor=(1.02, 1), title="Household Income ($)")
        
        plt.grid(True, axis='both', linestyle='--', alpha=0.3)
        self._save_plot('vacancy_vs_property_value.png')

    def plot_income_distribution(self):
        plt.figure(figsize=(9, 5))
        sns.kdeplot(
            self.df['local_hh_income_est'].dropna(), 
            fill=True, 
            color=PALETTES["Building"]["Office 1"], 
            alpha=0.6,
            linewidth=0
        )
        plt.title("Distribution of Local Household Income", pad=15, fontsize=14)
        plt.xlabel("Median Household Income ($)")
        plt.ylabel("Density")
        
        # Disable y-axis ticks as density numbers are often unintuitive for laymen
        plt.yticks([])
        plt.gca().spines['left'].set_visible(False)
        self._save_plot('income_distribution_kde.png')

    def run_all(self):
        """Executes all plots."""
        self.plot_building_classes()
        self.plot_vacancy_scatter()
        self.plot_income_distribution()