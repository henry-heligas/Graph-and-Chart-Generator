import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import matplotlib.patches as mpatches
import numpy as np
import math
from matplotlib.colors import LinearSegmentedColormap
from src.config import apply_clean_theme, PALETTES

class WalkabilityAnalyzer:
    def __init__(self, filepath, output_dir):
        self.filepath = filepath
        self.output_dir = output_dir
        
        apply_clean_theme()
        self.df = self._load_and_engineer_data()

    def _load_and_engineer_data(self):
        df = pd.read_csv(self.filepath)
        df['total_amenities'] = (df['grocery_count'] + df['park_count'] + df['dining_count'] + df['medical_count'])
        df['amenities_per_10k'] = (df['grocery_per_10k'] + df['park_per_10k'] + df['dining_per_10k'] + df['medical_per_10k'])
        
        cutoff_pop = df['active_pop'].quantile(0.98)
        return df[df['active_pop'] < cutoff_pop].copy()

    def _save_plot(self, filename):
        output_path = os.path.join(self.output_dir, filename)
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()

    def plot_density_vs_total_amenities(self):
        plt.figure(figsize=(10, 8))
        custom_colors = [(0.95, 0.95, 0.95), PALETTES["Glaze"]["Glaze01"], PALETTES["Mass"]["Mass01"], PALETTES["Mass"]["Mass04"]]
        brand_cmap = LinearSegmentedColormap.from_list("BrandCool", custom_colors)

        sns.histplot(data=self.df, x='active_pop', y='total_amenities', bins=70, cmap=brand_cmap, cbar=True, cbar_kws={'label': 'Number of Hex Areas'}, pmax=0.95, thresh=0)
        sns.kdeplot(data=self.df, x='active_pop', y='total_amenities', levels=5, color=PALETTES["Building"]["Office 1"], linewidths=1.5, alpha=0.7)

        plt.title("Walkability Baseline: Active Population vs. Total Local Amenities", pad=15, fontsize=14)
        plt.xlabel("Active Population (Daytime + Nighttime)")
        plt.ylabel("Total Amenity Count (Grocery, Dining, Parks, Medical)")
        plt.gca().spines['left'].set_visible(False)
        self._save_plot('walkability_density_vs_raw_amenities.png')

    def plot_walkability_paradox(self):
        plt.figure(figsize=(10, 8))
        warm_colors = [(0.95, 0.95, 0.95), (0.90, 0.60, 0.40), (0.80, 0.30, 0.30), (0.40, 0.10, 0.10)]
        warm_cmap = LinearSegmentedColormap.from_list("BrandWarm", warm_colors)

        sns.histplot(data=self.df, x='active_pop', y='amenities_per_10k', bins=70, cmap=warm_cmap, cbar=True, cbar_kws={'label': 'Number of Hex Areas'}, pmax=0.95, thresh=0)
        
        mean_pop = self.df['active_pop'].mean()
        med_pop = self.df['active_pop'].median()
        mean_per_10k = self.df['amenities_per_10k'].mean()

        plt.axvline(mean_pop, color='#415A62', linestyle='-', alpha=0.6, label=f'Mean Pop ({mean_pop:,.0f})')
        plt.axvline(med_pop, color='#415A62', linestyle='--', alpha=0.6, label=f'Median Pop ({med_pop:,.0f})')
        plt.axhline(mean_per_10k, color='#859BA8', linestyle='-', alpha=0.6, label=f'Mean Amenities per 10k')

        plt.title("The Walkability Paradox: How High Density Stretches Local Services", pad=15, fontsize=14)
        plt.xlabel("Active Population (Daytime + Nighttime)")
        plt.ylabel("Amenities per 10k People (Walkability Proxy)")
        plt.legend(frameon=False, loc="upper right")
        plt.gca().spines['left'].set_visible(False)
        self._save_plot('walkability_paradox_per_capita.png')

    def plot_amenity_waffles(self):
        df_plot = self.df.copy()
        df_plot['pop_tier'] = pd.qcut(df_plot['active_pop'], q=3, labels=['Low Density', 'Medium Density', 'High Density'])
        
        amenity_cols = ['grocery_count', 'park_count', 'dining_count', 'medical_count']
        agg_df = df_plot.groupby('pop_tier')[amenity_cols].sum()
        
        colors = {'grocery_count': PALETTES["Mass"]["Mass01"], 'park_count': PALETTES["Glaze"]["Glaze01"], 'dining_count': PALETTES["Building"]["Office 1"], 'medical_count': '#E58A7B'}
        labels = {'grocery_count': 'Grocery', 'park_count': 'Parks', 'dining_count': 'Dining', 'medical_count': 'Medical'}
        
        total_max = agg_df.sum(axis=1).max()
        divisor = max(1, int(total_max / 150)) 
        max_rows = math.ceil((total_max / divisor) / 10)
        
        fig, axes = plt.subplots(1, 3, figsize=(15, max_rows * 0.4))
        for i, (tier, row) in enumerate(agg_df.iterrows()):
            total = row.sum()
            if total == 0:
                continue
            
            counts = (row / divisor).round().astype(int)
            ax = axes[i]
            ax.set_aspect('equal')
            ax.set_xlim(0, 10)
            ax.set_ylim(0, max_rows)
            ax.axis('off')
            ax.set_title(f"{tier}\n({int(total):,} Total Amenities)", pad=15, fontsize=14, weight='normal')
            
            x, y = 0, 0
            for amenity, count in counts.items():
                for _ in range(count):
                    rect = mpatches.Rectangle((x + 0.05, y + 0.05), 0.9, 0.9, color=colors[amenity])
                    ax.add_patch(rect)
                    x += 1
                    if x >= 10:
                        x = 0
                        y += 1

        legend_handles = [mpatches.Patch(color=colors[k], label=labels[k]) for k in amenity_cols]
        fig.legend(handles=legend_handles, loc='lower center', ncol=4, bbox_to_anchor=(0.5, -0.05), frameon=False, fontsize=12)
        fig.text(0.5, 0.02, f"Scale: 1 Square = {divisor} Amenities", ha='center', fontsize=11, color='#666666')
        
        plt.subplots_adjust(bottom=0.15)
        self._save_plot('walkability_proportional_waffles.png')

    def plot_urban_island_lorenz(self):
        df_sorted = self.df.sort_values(by='total_amenities', ascending=False).reset_index(drop=True)
        df_sorted['hex_pct'] = ((df_sorted.index + 1) / len(df_sorted)) * 100
        df_sorted['cumulative_amenity_pct'] = (df_sorted['total_amenities'].cumsum() / df_sorted['total_amenities'].sum()) * 100

        plt.figure(figsize=(11, 6))
        ax = plt.gca()

        ax.plot(df_sorted['hex_pct'], df_sorted['cumulative_amenity_pct'], color=PALETTES["Mass"]["Mass04"], linewidth=3)
        ax.fill_between(df_sorted['hex_pct'], df_sorted['cumulative_amenity_pct'], color=PALETTES["Glaze"]["Glaze01"], alpha=0.3)
        ax.plot([0, 100], [0, 100], color='#888888', linestyle='--', label='Uniform Sprawl (Equal Distribution)')

        top_15_pct_val = df_sorted[df_sorted['hex_pct'] <= 15]['cumulative_amenity_pct'].max()
        ax.axvline(15, color='#E58A7B', linestyle='-', alpha=0.8, linewidth=2)
        ax.scatter([15], [top_15_pct_val], color='#E58A7B', s=100, zorder=5)
        ax.axvspan(0, 15, color='#E58A7B', alpha=0.1, label='15-Minute Urban Core (Top 15% of Area)')

        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.set_xlim(0, 100)
        ax.set_ylim(0, 100)

        plt.title("The Urban Island Effect: Regional Amenity Concentration", pad=15, fontsize=14)
        # Glyph swapped here to '->'
        plt.xlabel("Regional Footprint (% of Total Area, Core -> Edge)")
        plt.ylabel("Cumulative Share of Services & Amenities (%)")
        plt.legend(loc='lower right', frameon=False)

        self._save_plot('urban_island_lorenz.png')

    def run_all(self):
        self.plot_density_vs_total_amenities()
        self.plot_walkability_paradox()
        self.plot_amenity_waffles()
        self.plot_urban_island_lorenz()