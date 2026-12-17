"""Run the main study from the project root."""

from src._infra.input_provenance import verify_downloads
from src.clean_data import clean_facilities
from src.build_database import build_database
from src.main_analysis import run_analysis


if __name__ == "__main__":
    verify_downloads()
    clean_facilities()
    build_database()
    run_analysis()
