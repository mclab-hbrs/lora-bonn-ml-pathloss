"""
Download DTM TIFF files listed in text files.

- Uses a persistent requests.Session for efficiency.
- Skips files already present on disk.
- Displays progress via tqdm.
- Logs all operations.
"""
import os
import logging
from pathlib import Path

import requests
from tqdm import tqdm

from src.config.paths import get_data_path

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    )

# Path to save the files
FILE_STORAGE_PATH = get_data_path("src/data/terrain/dtm/raw")
# Make sure the directory exists
os.makedirs(FILE_STORAGE_PATH, exist_ok=True)

FILE_NAME_DIRECTORY_PATH = get_data_path("src/data/terrain")

# File URL to download
URL = "https://www.opengeodata.nrw.de/produkte/geobasis/hm/dgm1_tiff/dgm1_tiff/"
DTM_LAZ_FILE_NAMES = "dtm_tif_files_bonn.txt"

# Load file names
with open(FILE_NAME_DIRECTORY_PATH / DTM_LAZ_FILE_NAMES, "r", encoding="utf-8") as file:
    extracted_file_names = [file_name.strip() for file_name in file.readlines()]
file_names = set(extracted_file_names)

logging.info("Start downloading %d files", len(file_names))

session = requests.Session()

for fname in tqdm(sorted(file_names), desc="Downloading TIFFs", unit="file"):
    dest = FILE_STORAGE_PATH / fname
    if dest.exists():
        logging.info("Skipping existing file: %s", fname)
        continue

    url = URL + fname
    logging.info("Requesting %s", url)
    try:
        resp = session.get(url, timeout=10)
        resp.raise_for_status()
    except requests.RequestException as e:
        logging.error("Error downloading %s: %s", fname, e)
        continue

    try:
        with dest.open("wb") as out:
            out.write(resp.content)
        logging.info("Saved %s", dest)
    except OSError as e:
        logging.error("Failed to save %s: %s", dest, e)

session.close()
logging.info("Download process completed.")
