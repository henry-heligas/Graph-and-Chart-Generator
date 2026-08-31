import matplotlib.pyplot as plt

# Color palettes parsed from the provided RGB values[cite: 1]
PALETTES = {
    "Mass": {
        "Mass01": (41/255, 90/255, 98/255), "Mass02": (25/255, 95/255, 102/255),
        "Mass03": (0/255, 60/255, 64/255), "Mass04": (0/255, 33/255, 35/255),
        "Mass05": (36/255, 38/255, 41/255), "Mass06": (91/255, 35/255, 37/255)
    },
    "Glaze": {
        "Glaze01": (85/255, 155/255, 168/255), "Glaze02": (73/255, 157/255, 169/255),
        "Glaze03": (46/255, 164/255, 177/255), "Glaze04": (0/255, 103/255, 110/255),
        "Glaze05": (0/255, 58/255, 60/255), "Glaze06": (50/255, 66/255, 71/255)
    },
    "Building": {
        "Office 1": (152/255, 196/255, 230/255), "Resid 1": (242/255, 234/255, 140/255),
        "Retail": (245/255, 163/255, 163/255), "Hotel 1": (242/255, 191/255, 140/255),
        "Ballroom": (201/255, 186/255, 247/255), "Structure": (140/255, 140/255, 140/255)
    },
    "Elements": {
        "Wall": (120/255, 120/255, 120/255), "Building": (180/255, 120/255, 120/255),
        "Sky": (6/255, 230/255, 230/255), "Floor": (80/255, 50/255, 50/255),
        "Tree": (4/255, 200/255, 3/255), "Grass": (4/255, 250/255, 7/255)
    }
}

def apply_clean_theme():
    """Applies a clean, lightweight dynamic aesthetic to all matplotlib charts."""
    # Typography
    plt.rcParams['font.family'] = 'sans-serif'
    plt.rcParams['font.sans-serif'] = ['Helvetica Neue', 'Roboto', 'Open Sans', 'Arial']
    plt.rcParams['font.weight'] = 'light'
    plt.rcParams['axes.labelweight'] = 'light'
    plt.rcParams['axes.titleweight'] = 'normal'
    
    # Super light text and subtle labels
    plt.rcParams['text.color'] = '#444444'
    plt.rcParams['axes.labelcolor'] = '#666666'
    plt.rcParams['xtick.color'] = '#888888'
    plt.rcParams['ytick.color'] = '#888888'
    
    # Clean structural lines
    plt.rcParams['axes.spines.top'] = False
    plt.rcParams['axes.spines.right'] = False
    plt.rcParams['axes.spines.left'] = False
    plt.rcParams['axes.edgecolor'] = '#E0E0E0'
    
    # Lightweight Grid
    plt.rcParams['axes.grid'] = False
    plt.rcParams['grid.color'] = '#F0F0F0'
    plt.rcParams['grid.linestyle'] = '-'
    plt.rcParams['grid.alpha'] = 0.8