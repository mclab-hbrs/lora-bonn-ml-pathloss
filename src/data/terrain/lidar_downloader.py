"""
Download LiDAR LAZ files listed in a text file.

- Skips files that are already downloaded.
- Uses a single requests.Session for all downloads.
- Displays a progress bar for the download process.
"""
import os
import logging
from pathlib import Path

import requests
from tqdm import tqdm

from src.config.paths import get_data_path

# Setup logging
logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

# Path to save the files
FILE_STORAGE_PATH = get_data_path("src/data/terrain/lidar")
# Make sure the directory exists
os.makedirs(FILE_STORAGE_PATH, exist_ok=True)


FILE_NAME_DIRECTORY_PATH = get_data_path("src/data/terrain")
# Make sure the directory exists
os.makedirs(FILE_NAME_DIRECTORY_PATH, exist_ok=True)

# File URL to download
URL = "https://www.opengeodata.nrw.de/produkte/geobasis/hm/3dm_l_las/3dm_l_las/"

# File that contains all the names of lidar files of the federal city of bonn
LIDAR_LAZ_FILE_NAMES = "lidar_laz_files_bonn.txt"

with open(FILE_NAME_DIRECTORY_PATH / LIDAR_LAZ_FILE_NAMES, "r", encoding="utf-8") as file:
    extracted_file_names = [file_name.strip() for file_name in file.readlines()]

file_names = set(extracted_file_names)

logging.info("Preparing to download %d files", len(file_names))

session = requests.Session()

for file_name in tqdm(sorted(file_names), desc="Downloading LAZ files", unit="file"):
    dest_path = FILE_STORAGE_PATH / file_name
    if dest_path.exists():
        logging.info("Skipping existing file: %s", file_name)
        continue

    file_url = URL + file_name
    try:
        response = session.get(file_url, timeout=10)
        response.raise_for_status()
    except requests.RequestException as e:
        logging.error("Failed to download %s: %s", file_name, e)
        continue

    try:
        with dest_path.open("wb") as f_out:
            f_out.write(response.content)
        logging.info("Saved %s to %s", file_name, dest_path)
    except OSError as e:
        logging.error("Failed to save %s: %s", file_name, e)

session.close()
logging.info("Download process completed.")
