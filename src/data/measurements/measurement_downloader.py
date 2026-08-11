"""
Module for downloading sample measurement files from specified URLs.

This script downloads the sample, gateway, and Signal Server prediction CSVs from
the LoRa-Bonn GitHub repository and saves them to a specified directory. The
directory is created if it does not exist. `signalserver.csv` holds the classical
propagation-model predictions (ECC33, Cost-Hata, Ericsson, Egli, ITM, ITWOM) that
the preparation pipeline merges in at step 2.
"""
import os
import requests

from src.config.paths import get_data_path

# Path to save the files
FILE_STORAGE_PATH = get_data_path("src/data/measurements/samples")

# Make sure the directory exists
os.makedirs(FILE_STORAGE_PATH, exist_ok=True)

# File URLs to download
URLS = [
    "https://raw.githubusercontent.com/mclab-hbrs/lora-bonn/"
    "refs/heads/main/survey/samples.csv",
    "https://raw.githubusercontent.com/mclab-hbrs/lora-bonn/"
    "refs/heads/main/survey/gateways.csv",
    "https://raw.githubusercontent.com/mclab-hbrs/lora-bonn/"
    "refs/heads/main/survey/signalserver.csv"
]

print(f"Start downloading {len(URLS)} files")
for url in URLS:
    print(f"Downloading file from {url}")
    # Download the file
    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status()
    except requests.exceptions.RequestException as e:
        print(f"Error downloading file: {e}")
        continue

    # Save the file
    file_name = url.rsplit("/", maxsplit=1)[-1]
    print(file_name)
    combined_file_storage_path = FILE_STORAGE_PATH + "/" + file_name
    with open(combined_file_storage_path, 'wb') as file:
        file.write(response.content)
    print(f"File saved as {combined_file_storage_path}")
print("Download finished")
