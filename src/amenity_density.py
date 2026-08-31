import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from math import pi
from matplotlib.colors import LinearSegmentedColormap
from src.config import apply_clean_theme, PALETTES

class AmenityDensityAnalyzer:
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

    def plot_hex_density(self):
        plt.figure(figsize=(10, 7))
        custom_colors = [(0.95, 0.95, 0.95), PALETTES["Glaze"]["Glaze01"], PALETTES["Mass"]["Mass01"], PALETTES["Mass"]["Mass04"]]
        brand_cmap = LinearSegmentedColormap.from_list("BrandGradient", custom_colors)

        sns.histplot(data=self.df, x='total_nighttime_pop', y='total_poi_activity_index', weights='avg_transit_reliance', bins=15, cmap=brand_cmap, cbar=True, cbar_kws={'label': 'Weighted Transit Reliance (Induced Demand)'})
        
        plt.title("Urban Scale: Pop Density vs. Services (Weighted by Transit Demand)", pad=15, fontsize=14)
        plt.xlabel("Nighttime Population Density")
        plt.ylabel("POI Activity Index (Access to Services)")
        self._save_plot('urban_density_hex_bin.png')

    def plot_population_pulse(self):
        plt.figure(figsize=(10, 8))
        cutoff_pop = self.df['total_nighttime_pop'].quantile(0.98)
        cutoff_work = self.df['total_daytime_workers'].quantile(0.98)
        df_clean = self.df[(self.df['total_nighttime_pop'] < cutoff_pop) & (self.df['total_daytime_workers'] < cutoff_work)].copy()

        df_clean['jobs_housing_ratio'] = np.where(df_clean['total_nighttime_pop'] == 0, np.inf, df_clean['total_daytime_workers'] / df_clean['total_nighttime_pop'])

        conditions = [df_clean['jobs_housing_ratio'] > 2, df_clean['jobs_housing_ratio'] < 0.5]
        choices = ['Commercial Hub', 'Bedroom Community']
        df_clean['zone_type'] = np.select(conditions, choices, default='Mixed Use')

        scatter = sns.scatterplot(data=df_clean, x='total_nighttime_pop', y='total_daytime_workers', hue='zone_type', palette=[PALETTES["Building"]["Office 1"], PALETTES["Mass"]["Mass01"], PALETTES["Glaze"]["Glaze02"]], alpha=0.8, edgecolor='w')
        
        max_v = min(df_clean['total_nighttime_pop'].max(), df_clean['total_daytime_workers'].max())
        plt.plot([0, max_v], [0, max_v], color='#888888', linestyle='--', zorder=0, label='1:1 Ratio')
        
        mean_pop, med_pop = df_clean['total_nighttime_pop'].mean(), df_clean['total_nighttime_pop'].median()
        mean_work, med_work = df_clean['total_daytime_workers'].mean(), df_clean['total_daytime_workers'].median()
        
        plt.axvline(mean_pop, color='#415A62', linestyle='-', alpha=0.4, label=f'Mean Pop ({mean_pop:,.0f})')
        plt.axvline(med_pop, color='#415A62', linestyle='--', alpha=0.4, label=f'Median Pop ({med_pop:,.0f})')
        plt.axhline(mean_work, color='#859BA8', linestyle='-', alpha=0.4, label=f'Mean Workers ({mean_work:,.0f})')
        plt.axhline(med_work, color='#859BA8', linestyle='--', alpha=0.4, label=f'Median Workers ({med_work:,.0f})')
        
        plt.title("The Urban Pulse: Jobs-Housing Ratio by Zone", pad=15, fontsize=14)
        plt.xlabel("Nighttime Population Density")
        plt.ylabel("Daytime Employment Density")
        plt.grid(True, axis='both', linestyle='--', alpha=0.3)
        plt.legend(frameon=False, title="Neighborhood Typology", loc='upper left', bbox_to_anchor=(1.02, 1))
        
        self._save_plot('urban_pulse_scatter.png')

    def plot_diversity_economics(self):
        plt.figure(figsize=(10, 8))
        custom_colors = [(0.95, 0.95, 0.95), PALETTES["Glaze"]["Glaze01"], PALETTES["Mass"]["Mass01"], PALETTES["Mass"]["Mass04"]]
        brand_cmap = LinearSegmentedColormap.from_list("BrandCool", custom_colors)

        sns.histplot(data=self.df, x='avg_property_value', y='avg_diversity_index', bins=100, cmap=brand_cmap, cbar=True, cbar_kws={'label': 'Number of Hex Areas'}, pmax=0.95, thresh=0)
        
        mean_prop, med_prop = self.df['avg_property_value'].mean(), self.df['avg_property_value'].median()
        mean_div, med_div = self.df['avg_diversity_index'].mean(), self.df['avg_diversity_index'].median()

        plt.axvline(mean_prop, color='#FF5A5F', linestyle='-', alpha=0.6, label=f'Mean Value (${mean_prop:,.0f})')
        plt.axvline(med_prop, color='#FF5A5F', linestyle='--', alpha=0.6, label=f'Median Value (${med_prop:,.0f})')
        plt.axhline(mean_div, color='#3B4252', linestyle='-', alpha=0.6, label=f'Mean Diversity ({mean_div:.2f})')
        plt.axhline(med_div, color='#3B4252', linestyle='--', alpha=0.6, label=f'Median Diversity ({med_div:.2f})')

        plt.title("Socioeconomic Fault Lines: Property Value vs. Diversity", pad=15, fontsize=14)
        plt.xlabel("Average Property Value ($)")
        plt.ylabel("Diversity Index")
        plt.legend(frameon=False, loc="upper right")
        plt.gca().spines['left'].set_visible(False)
        self._save_plot('diversity_vs_property_value.png')

    def plot_transit_deserts(self):
        plt.figure(figsize=(10, 8))
        cutoff_work = self.df['total_daytime_workers'].quantile(0.98)
        df_plot = self.df[self.df['total_daytime_workers'] < cutoff_work].copy()
        
        warm_colors = [(0.95, 0.95, 0.95), (0.90, 0.60, 0.40), (0.80, 0.30, 0.30), (0.40, 0.10, 0.10)]
        warm_cmap = LinearSegmentedColormap.from_list("BrandWarm", warm_colors)

        sns.histplot(data=df_plot, x='total_daytime_workers', y='avg_transit_reliance', bins=100, cmap=warm_cmap, cbar=True, cbar_kws={'label': 'Number of Hex Areas'}, pmax=0.95, thresh=0)
        
        mean_work, med_work = df_plot['total_daytime_workers'].mean(), df_plot['total_daytime_workers'].median()
        mean_trans, med_trans = df_plot['avg_transit_reliance'].mean(), df_plot['avg_transit_reliance'].median()

        plt.axvline(mean_work, color='#415A62', linestyle='-', alpha=0.6, label=f'Mean Workers ({mean_work:,.0f})')
        plt.axvline(med_work, color='#415A62', linestyle='--', alpha=0.6, label=f'Median Workers ({med_work:,.0f})')
        plt.axhline(mean_trans, color='#859BA8', linestyle='-', alpha=0.6, label=f'Mean Reliance ({mean_trans:.2f})')
        plt.axhline(med_trans, color='#859BA8', linestyle='--', alpha=0.6, label=f'Median Reliance ({med_trans:.2f})')

        plt.title("The Transit Desert Check: Employment Density vs. Transit Reliance", pad=15, fontsize=14)
        plt.xlabel("Daytime Employment Density (Workers per Hex)")
        plt.ylabel("Average Transit Reliance")
        plt.legend(frameon=False, loc="upper right")
        plt.gca().spines['left'].set_visible(False)
        self._save_plot('transit_vs_employment_density.png')

    def plot_workforce_demographics(self):
        df_plot = self.df.copy()
        income_cols = ['total_workers_low_income', 'total_workers_med_income', 'total_workers_high_income']
        df_plot['dominant_income_col'] = df_plot[income_cols].idxmax(axis=1)
        income_map = {'total_workers_low_income': 'Low Income', 'total_workers_med_income': 'Medium Income', 'total_workers_high_income': 'High Income'}
        df_plot['Dominant Income'] = df_plot['dominant_income_col'].map(income_map)
        
        age_cols = ['total_workers_under_30', 'total_workers_30_to_54', 'total_workers_55_plus']
        melted_df = df_plot.melt(id_vars=['hex_id', 'Dominant Income', 'avg_property_value'], value_vars=age_cols, var_name='Age Bracket', value_name='Worker Count')
        age_map = {'total_workers_under_30': '< 30 Years', 'total_workers_30_to_54': '30 - 54 Years', 'total_workers_55_plus': '55+ Years'}
        melted_df['Age Bracket'] = melted_df['Age Bracket'].map(age_map)
        
        melted_df = melted_df[(melted_df['Worker Count'] > 0) & (melted_df['avg_property_value'].notna())].copy()
        y_mapping = {'55+ Years': 0, '30 - 54 Years': 1, '< 30 Years': 2}
        jitter = np.random.uniform(-0.15, 0.15, size=len(melted_df))
        melted_df['y_numeric'] = melted_df['Age Bracket'].map(y_mapping).astype(float) + jitter
        
        plt.figure(figsize=(11, 6))
        scatter = sns.scatterplot(data=melted_df, x='avg_property_value', y='y_numeric', hue='Dominant Income', size='Worker Count', sizes=(20, 400), palette='flare', alpha=0.6, edgecolor='white', linewidth=0.5)
        
        plt.yticks([0, 1, 2], ['55+ Years', '30 - 54 Years', '< 30 Years'])
        plt.title("Workforce Age & Income vs. Property Values", pad=15, fontsize=14)
        plt.xlabel("Average Property Value ($)")
        plt.ylabel("Worker Age Bracket")
        sns.move_legend(scatter, "upper left", bbox_to_anchor=(1.02, 1))
        plt.grid(True, axis='both', linestyle='--', alpha=0.3)
        plt.gca().spines['left'].set_visible(False)
        self._save_plot('workforce_demographics_bubble.png')

    def plot_urban_synthesis_radar(self):
        df_radar = self.df.copy()
        median_transit = df_radar['avg_transit_reliance'].median()
        df_radar['Neighborhood_Type'] = df_radar['avg_transit_reliance'].apply(
            lambda x: 'Transit-Connected' if x >= median_transit else 'Car-Dependent'
        )

        synthesis = df_radar.groupby('Neighborhood_Type').agg({
            'avg_employment_rate': 'mean',
            'avg_property_value': 'mean',
            'avg_diversity_index': 'mean',
            'total_poi_activity_index': 'mean',
            'hex_vacancy_rate_pct': 'mean'
        }).reset_index()

        synthesis['Occupancy_Rate'] = 100 - synthesis['hex_vacancy_rate_pct']
        categories = ['avg_employment_rate', 'avg_property_value', 'avg_diversity_index', 'total_poi_activity_index', 'Occupancy_Rate']
        labels = ['Employment\nRate', 'Property\nValue', 'Diversity\nIndex', 'POI\nActivity', 'Housing\nOccupancy']

        for cat in categories:
            max_val, min_val = synthesis[cat].max(), synthesis[cat].min()
            synthesis[cat] = (synthesis[cat] - (min_val * 0.8)) / (max_val - (min_val * 0.8))

        N = len(categories)
        angles = [n / float(N) * 2 * pi for n in range(N)]
        angles += angles[:1]

        plt.figure(figsize=(8, 8))
        ax = plt.subplot(111, polar=True)
        ax.set_theta_offset(pi / 2)
        ax.set_theta_direction(-1)
        plt.xticks(angles[:-1], labels, size=11, color='#444444')
        ax.set_yticklabels([])
        ax.spines['polar'].set_visible(False)

        values_car = synthesis[synthesis['Neighborhood_Type'] == 'Car-Dependent'][categories].values.flatten().tolist()
        values_car += values_car[:1]
        ax.plot(angles, values_car, linewidth=2, linestyle='solid', color='#E58A7B', label='Car-Dependent Sprawl')
        ax.fill(angles, values_car, color='#E58A7B', alpha=0.2)

        values_transit = synthesis[synthesis['Neighborhood_Type'] == 'Transit-Connected'][categories].values.flatten().tolist()
        values_transit += values_transit[:1]
        ax.plot(angles, values_transit, linewidth=2, linestyle='solid', color='#295A62', label='Transit-Connected Core')
        ax.fill(angles, values_transit, color='#295A62', alpha=0.2)

        plt.legend(loc='upper right', bbox_to_anchor=(1.2, 1.1), frameon=False)
        plt.title("The Cascading Dividend of Connected Density", size=15, y=1.1)

        self._save_plot('urban_synthesis_radar.png')

    def run_all(self):
        """Executes all plots."""
        self.plot_hex_density()
        self.plot_population_pulse()
        self.plot_diversity_economics()
        self.plot_transit_deserts()
        self.plot_workforce_demographics()
        self.plot_urban_synthesis_radar()