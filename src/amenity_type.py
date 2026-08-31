import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.colors import LinearSegmentedColormap
from src.config import apply_clean_theme, PALETTES

class AmenityTypeAnalyzer:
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

    def plot_2d_density(self):
        plt.figure(figsize=(9, 6))
        
        # Build a custom continuous colormap from the config palettes
        # Starts very light, transitions through Glaze, ends on darkest Mass[cite: 1]
        custom_colors = [
            (0.95, 0.95, 0.95),             # Light Gray base for empty/low areas
            PALETTES["Glaze"]["Glaze01"],   # Mid-tone Teal
            PALETTES["Mass"]["Mass01"],     # Darker Teal
            PALETTES["Mass"]["Mass04"]      # Deepest Charcoal/Teal for high density
        ]
        brand_cmap = LinearSegmentedColormap.from_list("BrandGradient", custom_colors)

        sns.histplot(
            data=self.df,
            x='commercial_count',
            y='civic_count',
            bins=12,
            cmap=brand_cmap,
            cbar=True,
            cbar_kws={'label': 'Number of Hex Areas'}
        )
        
        plt.title("Amenity Density: Commercial vs. Civic Distribution", pad=15, fontsize=14)
        plt.xlabel("Commercial Amenities Count")
        plt.ylabel("Civic Amenities Count")
        
        self._save_plot('amenity_2d_histogram.png')
        
        plt.title("Urban Scale: Pop Density vs. Services (Weighted by Transit Demand)", pad=15, fontsize=14)
        plt.xlabel("Nighttime Population Density")
        plt.ylabel("POI Activity Index (Access to Services)")
        
        self._save_plot('urban_density_hex_bin.png')

    def run_all(self):
        """Executes all plots."""
        self.plot_2d_density()