import os
import pandas as pd
import matplotlib.pyplot as plt
from src.config import apply_clean_theme, PALETTES

class TransitAnalyzer:
    def __init__(self, filepath, output_dir):
        self.filepath = filepath
        self.output_dir = output_dir
        
        apply_clean_theme()
        self.df = self._load_data()

    def _load_data(self):
        return pd.read_csv(self.filepath)

    def _save_plot(self, filename):
        output_path = os.path.join(self.output_dir, filename)
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()

    def plot_route_frequency(self):
        fig, ax = plt.subplots(figsize=(10, 8))
        
        # Aggregate by route and select the top 15 by total volume
        top_routes = self.df.groupby('route_long_name')[['weekday_trips', 'weekend_trips', 'total_weekly_trips']].sum()
        top_routes = top_routes.nlargest(15, 'total_weekly_trips').sort_values('total_weekly_trips', ascending=True)
        
        # Stacked bar chart mapping Weekday vs Weekend trips
        colors = [PALETTES["Mass"]["Mass01"], PALETTES["Glaze"]["Glaze01"]]
        
        top_routes.plot(
            kind='barh', 
            y=['weekday_trips', 'weekend_trips'], 
            stacked=True, 
            color=colors,
            ax=ax,
            width=0.75,
            edgecolor='none'
        )
        
        plt.title("Transit Frequency & Throughput by Route (Top 15)", pad=20, fontsize=14)
        plt.xlabel("Total Trips per Week")
        plt.ylabel("")
        
        # Clean up the legend
        handles, _ = ax.get_legend_handles_labels()
        plt.legend(handles, ['Weekday Trips', 'Weekend Trips'], loc='lower right', frameon=False)
        
        # Apply a subtle vertical grid for scannability
        plt.grid(True, axis='x', linestyle='--', alpha=0.3)
        plt.gca().spines['left'].set_visible(False)
        
        self._save_plot('transit_frequency_bar.png')

    def run_all(self):
        """Executes all plots."""
        self.plot_route_frequency()