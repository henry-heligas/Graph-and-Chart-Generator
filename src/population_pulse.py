import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.colors import LinearSegmentedColormap, LogNorm
from src.config import apply_clean_theme, PALETTES

class PopulationPulseAnalyzer:
    def __init__(self, filepath, output_dir):
        self.filepath = filepath
        self.output_dir = output_dir
        
        apply_clean_theme()
        self.df = self._load_data()

    def _load_data(self):
        df = pd.read_csv(self.filepath)
        # Cap extreme outliers (e.g., a single mega-office block) to preserve grid fidelity
        cutoff_pop = df['total_nighttime_pop'].quantile(0.98)
        cutoff_work = df['total_daytime_workers'].quantile(0.98)
        return df[(df['total_nighttime_pop'] < cutoff_pop) & (df['total_daytime_workers'] < cutoff_work)]

    def _save_plot(self, filename):
        output_path = os.path.join(self.output_dir, filename)
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()

    def plot_population_pulse(self):
        plt.figure(figsize=(10, 8))
        
        custom_colors = [
            (0.95, 0.95, 0.95),             
            PALETTES["Glaze"]["Glaze01"],   
            PALETTES["Mass"]["Mass01"],     
            PALETTES["Mass"]["Mass04"]      
        ]
        brand_cmap = LinearSegmentedColormap.from_list("BrandGradient", custom_colors)

        # High-res 2D Histogram with Logarithmic Color Scale
        sns.histplot(
            data=self.df,
            x='total_nighttime_pop',
            y='total_daytime_workers',
            bins=150, 
            cmap=brand_cmap,
            cbar=True,
            cbar_kws={'label': 'Hex Bin Count (Log Scale)'},
            norm=LogNorm() # Forces logarithmic scaling so middle-densities aren't washed out
        )
        
        # Overlay KDE Contours to trace the "hard trend line" 
        sns.kdeplot(
            data=self.df,
            x='total_nighttime_pop',
            y='total_daytime_workers',
            levels=6,
            color=PALETTES["Mass"]["Mass04"],
            linewidths=1.2,
            alpha=0.6
        )
        
        # Draw a 1:1 Reference Line for perfect "Mixed-Use" balance
        max_val = min(self.df['total_nighttime_pop'].max(), self.df['total_daytime_workers'].max())
        plt.plot([0, max_val], [0, max_val], color=PALETTES["Building"]["Office 1"], linestyle='--', linewidth=1.5, label='1:1 Mixed-Use Balance')

        plt.title("The Urban Pulse: Nighttime (Residential) vs. Daytime (Workers)", pad=15, fontsize=14)
        plt.xlabel("Nighttime Population Density")
        plt.ylabel("Daytime Employment Density")
        plt.legend(frameon=False)
        
        self._save_plot('urban_pulse_2d_hist.png')

    def run_all(self):
        """Executes all plots."""
        self.plot_population_pulse()