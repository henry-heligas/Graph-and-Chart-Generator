import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.colors import LinearSegmentedColormap
from src.config import apply_clean_theme, PALETTES

class EnvironmentAnalyzer:
    def __init__(self, filepath, output_dir):
        self.filepath = filepath
        self.output_dir = output_dir
        
        apply_clean_theme()
        self.df = self._load_data()

    def _load_data(self):
        df = pd.read_csv(self.filepath)
        # Drop any missing values in critical columns
        df.dropna(subset=['temp_f', 'albedo_score'], inplace=True)
        return df

    def _save_plot(self, filename):
        output_path = os.path.join(self.output_dir, filename)
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()

    def plot_urban_heat_island(self):
        """
        Plots Albedo vs. Surface Temperature in a pure hexbin to highlight the Urban Heat Island effect.
        """
        plt.figure(figsize=(10, 8))
        ax = plt.gca()
        
        # Remove massive extreme outliers to preserve the grid fidelity
        cutoff_temp = self.df['temp_f'].quantile(0.99)
        cutoff_albedo = self.df['albedo_score'].quantile(0.99)
        df_plot = self.df[(self.df['temp_f'] < cutoff_temp) & (self.df['albedo_score'] < cutoff_albedo)].copy()

        # Build a gradient from Cool (High Albedo) to Warm (Low Albedo)
        heat_colors = [
            PALETTES["Building"]["Office 1"], # Light Blue (Cooler)
            PALETTES["Glaze"]["Glaze01"],     # Teal
            PALETTES["Mass"]["Mass01"],       # Dark Teal
            '#E58A7B'                         # Warm Coral (Hotter)
        ]
        heat_cmap = LinearSegmentedColormap.from_list("HeatGradient", heat_colors)

        # Standalone Hexbin plot (No marginal histograms)
        hb = ax.hexbin(
            df_plot['albedo_score'], 
            df_plot['temp_f'], 
            gridsize=45, 
            cmap=heat_cmap, 
            mincnt=1 # Ensures empty areas remain blank rather than rendering at the bottom of the colormap
        )
        
        # Add a custom colorbar
        cb = plt.colorbar(hb, ax=ax)
        cb.set_label('Frequency (Number of Data Points)', rotation=270, labelpad=15)
        
        # Overlay a regression line to definitively show the cooling effect of higher albedo
        sns.regplot(
            data=df_plot, 
            x='albedo_score', 
            y='temp_f', 
            scatter=False, 
            ax=ax, 
            color='#3B4252', 
            line_kws={'linestyle': '--', 'linewidth': 2},
            label='Cooling Trend (Regression)'
        )

        # Styling
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        plt.title("The Urban Heat Island: Surface Temperature vs. Albedo", pad=15, fontsize=14)
        plt.xlabel("Albedo Score (Surface Reflectivity)")
        plt.ylabel("Surface Temperature (°F)")
        plt.legend(frameon=False, loc='upper right')
        
        self._save_plot('urban_heat_island_pure_hexbin.png')

    def run_all(self):
        """Executes all plots."""
        self.plot_urban_heat_island()