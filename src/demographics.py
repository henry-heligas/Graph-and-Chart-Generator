import os
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from math import pi
from src.config import apply_clean_theme, PALETTES

class DemographicsAnalyzer:
    def __init__(self, filepath, output_dir):
        self.filepath = filepath
        self.output_dir = output_dir
        
        apply_clean_theme()
        self.df = self._load_and_clean_data()

    def _load_and_clean_data(self):
        df = pd.read_csv(self.filepath)
        for col in df.columns:
            if df[col].dtype in ['int64', 'float64']:
                df[col] = df[col].apply(lambda x: np.nan if x < -1000 else x)
        return df

    def _save_plot(self, filename):
        output_path = os.path.join(self.output_dir, filename)
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()

    def plot_language_diversity(self):
        eng = self.df['lang_english_only_est'].sum()
        non_eng = self.df['lang_non_english_est'].sum()
        span = self.df['lang_spanish_est'].sum()
        indo = self.df['lang_indo_european_est'].sum()
        asian = self.df['lang_asian_pacific_est'].sum()
        other = self.df['lang_other_est'].sum()

        fig, axes = plt.subplots(1, 2, figsize=(14, 6))
        
        c1 = [PALETTES["Mass"]["Mass01"], PALETTES["Glaze"]["Glaze02"]]
        axes[0].pie([eng, non_eng], labels=['English Only', 'Non-English'], autopct='%1.1f%%', colors=c1, startangle=140)
        axes[0].set_title("Languages Spoken at Home")
        
        c2 = [PALETTES["Mass"]["Mass02"], PALETTES["Glaze"]["Glaze01"], PALETTES["Building"]["Office 1"], PALETTES["Elements"]["Building"]]
        axes[1].pie([span, indo, asian, other], labels=['Spanish', 'Indo-European', 'Asian/Pacific', 'Other'], autopct='%1.1f%%', colors=c2, startangle=140)
        axes[1].set_title("Non-English Language Breakdown")
        
        plt.suptitle("Language Diversity in Dataset", fontsize=16)
        self._save_plot('language_diversity.png')

    def plot_economic_radar(self):
        features = [
            'median_hh_income_est', 'per_capita_income_est', 
            'median_home_value_est', 'employed_pop_est',
            'total_population_est', 'median_age_est'
        ]
        labels = [
            'Median HH Income', 'Per Capita Income', 
            'Median Home Value', 'Employed Pop', 
            'Total Pop', 'Median Age'
        ]
        
        df_norm = self.df.dropna(subset=features).copy()
        for f in features:
            min_val, max_val = df_norm[f].min(), df_norm[f].max()
            if max_val > min_val:
                df_norm[f] = (df_norm[f] - min_val) / (max_val - min_val)
            else:
                df_norm[f] = 0

        median_income_norm = df_norm['median_hh_income_est'].median()
        df_high = df_norm[df_norm['median_hh_income_est'] >= median_income_norm]
        df_low = df_norm[df_norm['median_hh_income_est'] < median_income_norm]

        num_vars = len(labels)
        angles = [n / float(num_vars) * 2 * pi for n in range(num_vars)]
        angles += angles[:1] 

        fig, axes = plt.subplots(1, 2, figsize=(15, 7), subplot_kw=dict(polar=True))
        
        # Increase the horizontal spacing between the two radar subplots
        fig.subplots_adjust(wspace=0.4)
        
        c_high = PALETTES["Glaze"]["Glaze01"]
        c_low = PALETTES["Mass"]["Mass06"]
        
        for _, row in df_high.iterrows():
            values = row[features].tolist()
            values += values[:1]
            axes[0].plot(angles, values, linewidth=1.0, linestyle='solid', color=c_high, alpha=0.4)
            axes[0].fill(angles, values, color=c_high, alpha=0.03)

        for _, row in df_low.iterrows():
            values = row[features].tolist()
            values += values[:1]
            axes[1].plot(angles, values, linewidth=1.0, linestyle='solid', color=c_low, alpha=0.4)
            axes[1].fill(angles, values, color=c_low, alpha=0.03)

        for ax in axes:
            ax.set_xticks(angles[:-1])
            ax.set_xticklabels(labels, size=9)
            # Push the categorical labels further outward from the circular grid
            ax.tick_params(axis='x', pad=25) 
            ax.set_yticklabels([])

        axes[0].set_title("Above Median Income Tracts", pad=20, weight='normal')
        axes[1].set_title("Below Median Income Tracts", pad=20, weight='normal')
        
        plt.suptitle("Economic & Demographic Radar (All Tracts)", fontsize=16, y=1.05)
        self._save_plot('economic_radar.png')

    def run_all(self):
        """Executes the updated plotting suite."""
        self.plot_language_diversity()
        self.plot_economic_radar()