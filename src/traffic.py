import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from src.config import apply_clean_theme, PALETTES

class TrafficAnalyzer:
    def __init__(self, filepath, output_dir):
        self.filepath = filepath
        self.output_dir = output_dir
        
        apply_clean_theme()
        self.df = self._load_data()

    def _load_data(self):
        df = pd.read_csv(self.filepath)
        # Group minor link roads into their main categories to keep the chart clean
        main_classes = ['primary', 'secondary', 'tertiary', 'residential']
        df = df[df['road_class'].isin(main_classes)].copy()
        return df

    def _save_plot(self, filename):
        output_path = os.path.join(self.output_dir, filename)
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()

    def plot_capacity_by_class(self):
        plt.figure(figsize=(10, 6))
        
        # Format directionality for a better legend
        self.df['Directionality'] = self.df['is_oneway'].map({True: 'One-Way', False: 'Two-Way'})
        
        # Capitalize road class for aesthetics
        self.df['Road Class'] = self.df['road_class'].str.capitalize()
        order = ['Primary', 'Secondary', 'Tertiary', 'Residential']

        sns.barplot(
            data=self.df, 
            x='Road Class', 
            y='capacity_oneway_weighted', 
            hue='Directionality',
            order=order,
            palette=[PALETTES["Mass"]["Mass01"], PALETTES["Glaze"]["Glaze02"]],
            errorbar=None # Clean look without error bars
        )
        
        plt.title("Average Daily Traffic Capacity by Road Class", pad=15, fontsize=14)
        plt.xlabel("")
        plt.ylabel("Weighted Daily Capacity (Vehicles)")
        
        # Clean legend
        plt.legend(title="Traffic Flow", frameon=False)
        
        # Add subtle horizontal grid
        plt.grid(True, axis='y', linestyle='--', alpha=0.3)
        
        self._save_plot('traffic_capacity_bar.png')

    def run_all(self):
        self.plot_capacity_by_class()