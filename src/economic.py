import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from src.config import apply_clean_theme, PALETTES

class EconomicWorkforceAnalyzer:
    def __init__(self, filepath, output_dir):
        self.filepath = filepath
        self.output_dir = output_dir
        
        apply_clean_theme()
        self.df = self._load_data()

    def _load_data(self):
        df = pd.read_csv(self.filepath)
        # Drop rows where any of our target analysis metrics are missing
        df.dropna(subset=[
            'block_avg_commute_time', 
            'block_per_capita_income', 
            'block_employment_rate'
        ], inplace=True)
        return df

    def _save_plot(self, filename):
        output_path = os.path.join(self.output_dir, filename)
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()

    def plot_commute_vs_income(self):
        plt.figure(figsize=(10, 6))
        
        # We use employment rate as our 'spice' variable
        scatter = sns.scatterplot(
            data=self.df,
            x='block_avg_commute_time',
            y='block_per_capita_income',
            hue='block_employment_rate',
            palette='flare', # Using the continuous palette defined earlier
            alpha=0.6,
            edgecolor='white',
            linewidth=0.5
        )
        
        plt.title("Workforce Commute Times vs. Per Capita Income", pad=15, fontsize=14)
        plt.xlabel("Average Block Commute Time (Minutes)")
        plt.ylabel("Per Capita Income ($)")
        
        # Position legend carefully so it doesn't obstruct data
        sns.move_legend(scatter, "upper left", bbox_to_anchor=(1.02, 1), title="Employment Rate (%)")
        
        plt.grid(True, axis='both', linestyle='--', alpha=0.3)
        self._save_plot('commute_vs_income_scatter.png')
    
    def plot_commute_density_by_income(self):
        plt.figure(figsize=(9, 5))
        
        # Create income tiers using quantiles
        df_plot = self.df.copy()
        df_plot['income_tier'] = pd.qcut(df_plot['block_per_capita_income'], q=3, labels=['Low Income', 'Medium Income', 'High Income'])
        
        sns.kdeplot(
            data=df_plot, 
            x='block_avg_commute_time', 
            hue='income_tier', 
            fill=True, 
            alpha=0.4,
            palette=[PALETTES["Mass"]["Mass01"], PALETTES["Glaze"]["Glaze02"], PALETTES["Building"]["Office 1"]],
            linewidth=1.5
        )
        
        plt.title("Commute Time Density by Income Tier", pad=15, fontsize=14)
        plt.xlabel("Average Commute Time (Minutes)")
        plt.ylabel("Density")
        plt.gca().spines['left'].set_visible(False)
        plt.yticks([])
        
        self._save_plot('commute_density_by_income.png')

    def plot_employment_vs_population(self):
        plt.figure(figsize=(10, 6))
        
        # Bubble chart mapping 4 variables simultaneously
        scatter = sns.scatterplot(
            data=self.df, 
            x='est_population', 
            y='block_employment_rate', 
            size='block_per_capita_income', 
            hue='block_avg_commute_time', 
            sizes=(20, 300), # Scale the bubble sizes for better visibility
            palette='flare', # Maintain consistent color mapping
            alpha=0.6,
            edgecolor='white',
            linewidth=0.5
        )
        
        plt.title("Employment Rate vs. Population Density", pad=15, fontsize=14)
        plt.xlabel("Estimated Population")
        plt.ylabel("Block Employment Rate (%)")
        
        # Clean up the multi-variable legend and place it outside the plot
        sns.move_legend(scatter, "upper left", bbox_to_anchor=(1.02, 1))
        
        plt.grid(True, axis='both', linestyle='--', alpha=0.3)
        self._save_plot('employment_vs_population_bubble.png')

    def run_all(self):
        """Executes all plots."""
        self.plot_commute_vs_income()
        self.plot_commute_density_by_income()
        self.plot_employment_vs_population()