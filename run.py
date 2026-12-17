"""Run the main study from the project root."""

from src.utils import OUTPUT, check_inputs, save_metadata
from src.clean_data import clean_facilities
from src.build_database import build_database
from src.main_analysis import run_analysis


if __name__ == "__main__":
    hashes = check_inputs()
    OUTPUT.mkdir(exist_ok=True)
    clean_facilities()
    build_database()
    run_analysis(hashes)
    save_metadata(hashes)
    print("Results saved in outputs/")
