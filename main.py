import os
from src.demographics import DemographicsAnalyzer
from src.housing import HousingAnalyzer
from src.transit import TransitAnalyzer
from src.traffic import TrafficAnalyzer
from src.economic import EconomicWorkforceAnalyzer
from src.amenity_type import AmenityTypeAnalyzer
from src.amenity_density import AmenityDensityAnalyzer
from src.walkability import WalkabilityAnalyzer
from src.environment import EnvironmentAnalyzer

def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    raw_data_dir = os.path.join(base_dir, 'data', 'raw')
    fig_output_dir = os.path.join(base_dir, 'outputs', 'figures')
    
    os.makedirs(fig_output_dir, exist_ok=True)
    
    # 1. Run Demographics
    demographics_file = os.path.join(raw_data_dir, 'DEMOGRAPHICS SPREADSHEET.csv')
    if os.path.exists(demographics_file):
        print("--- Running Demographics Analysis ---")
        DemographicsAnalyzer(demographics_file, fig_output_dir).run_all()
    else:
        print(f"Error: Could not find Demographics data at {demographics_file}")
        
    # 2. Run Housing Infrastructure
    housing_file = os.path.join(raw_data_dir, 'HOUSING INFRASTRUCTURE SPREADSHEET.csv')
    if os.path.exists(housing_file):
        print("--- Running Housing Analysis ---")
        HousingAnalyzer(housing_file, fig_output_dir).run_all()
    else:
        print(f"Error: Could not find Housing data at {housing_file}")

    # 3. Run Transit
    transit_file = os.path.join(raw_data_dir, 'TRANSIT DATA SPREADSHEET.csv')
    if os.path.exists(transit_file):
        print("--- Running Transit Analysis ---")
        TransitAnalyzer(transit_file, fig_output_dir).run_all()
    else:
        print(f"Error: Could not find Transit data at {transit_file}")

    # 4. Run Traffic
    traffic_file = os.path.join(raw_data_dir, 'TRAFFIC CAPACITY SPREADSHEET.csv')
    if os.path.exists(traffic_file):
        print("--- Running Traffic Analysis ---")
        TrafficAnalyzer(traffic_file, fig_output_dir).run_all()
    else:
        print(f"Error: Could not find Traffic data at {traffic_file}")

    # 5. Run Economic Workforce
    econ_file = os.path.join(raw_data_dir, 'ECONOMIC WORKFORCE SPREADSHEET.csv')
    if os.path.exists(econ_file):
        print("--- Running Economic Analysis ---")
        EconomicWorkforceAnalyzer(econ_file, fig_output_dir).run_all()
    else:
        print(f"Error: Could not find Economic data at {econ_file}")

    # 6. Run Amenity Type
    amenity_file = os.path.join(raw_data_dir, 'AMENITY DENSITY AREAS SPREADSHEET.csv')
    if os.path.exists(amenity_file):
        print("--- Running Amenity Analysis ---")
        AmenityTypeAnalyzer(amenity_file, fig_output_dir).run_all()
    else:
        print(f"Error: Could not find Amenity data at {amenity_file}")

    # 7. Run Amenity Density 
    amenity_density_file = os.path.join(raw_data_dir, 'HEX BINS SPREADSHEET.csv')
    if os.path.exists(amenity_density_file):
        print("--- Running Amenity Density Analysis ---")
        AmenityDensityAnalyzer(amenity_density_file, fig_output_dir).run_all()
    else:
        print(f"Error: Could not find Hex Bin data at {amenity_density_file}")
    
    # 8. Run Walkability
    walk_file = os.path.join(raw_data_dir, 'WALKABILITY AREAS SPREADSHEET.csv')
    if os.path.exists(walk_file):
        print("--- Running Walkability Analysis ---")
        WalkabilityAnalyzer(walk_file, fig_output_dir).run_all()
    else:
        print(f"Error: Could not find Walkability data at {walk_file}")

    # 9. Run Environment Analysis
    env_file = os.path.join(raw_data_dir, 'ENVIRONMENT SPREADSHEET.csv')
    if os.path.exists(env_file):
        print("--- Running Environment Analysis ---")
        EnvironmentAnalyzer(env_file, fig_output_dir).run_all()
    else:
        print(f"Error: Could not find Environment data at {env_file}")

if __name__ == "__main__":
    main()