"""Batch-run the external Signal Server engine over every LoRa sample→gateway
link to generate the per-link **terrain path profiles**. Those profiles are what
``data_processing.ipynb`` later parses into the terrain/link-geometry features
(obstruction and Fresnel-zone clearance) used by the ML models.

This script does **not** produce the classical propagation-model predictions
(ECC33, Cost-Hata, Ericsson, Egli, ITM, ITWOM). Those were taken directly from
the source repository of the original measurement study (mclab-hbrs/lora-bonn,
see ``../../../NOTICE.md``): they arrive already computed in the raw measurement
records and are merely split off into ``signalserver_hash.csv`` by step 3 of
``data_preparation_pipeline.ipynb``.

NOT turnkey / NOT required to reproduce the paper. Reproducing the figures and
tables only needs the bundled ``signalserver_hash.csv`` lookup table, so you do
not need to re-run this script. It is included to document how the terrain
features were built.

All paths resolve via ``get_data_path`` relative to the repo root:
  * reads the DSM LiDAR ASC tiles from ``src/data/terrain/dsm/`` — build them
    first with ``bash src/data/preparation/lidar2s.sh dsm``;
  * reads the sample→gateway links from
    ``src/data/preparation/lora_samples_and_gateways.csv`` (pipeline step 6);
  * writes one path-profile file per link into ``src/data/preparation/sim/``
    (which ``data_processing.ipynb`` then parses).

To run it you must supply the external ``signalserver`` binary on ``PATH``
(https://github.com/Cloud-RF/Signal-Server); it is not bundled with this
repository. Invoke it from the repo root as::

    PYTHONPATH=$(pwd) uv run python src/data/preparation/lora_signal_server_parallel.py
"""
import subprocess
import multiprocessing
import os
from string import Template

import pandas as pd
import psutil

from src.config.paths import get_data_path

# DSM LiDAR ASC tiles produced by lidar2s.sh (passed to `signalserver -lid`)
DIR_DSM = str(get_data_path("src/data/terrain/dsm"))

# Output directory for the per-link path profiles (read by data_processing.ipynb)
DIR_SIM = str(get_data_path("src/data/preparation/sim"))
os.makedirs(DIR_SIM, exist_ok=True)

# Variables
F = 868
TE = 6
CL = 5
TXH = 3.5

# Define the command to run
COMMAND_TEMPLATE = Template("signalserver -lid \"$$(echo $$TILES_ONRW | sed \"s#^#$DIR_DSM/#;s#\\$$#.asc#;s# #.asc,$DIR_DSM/#g\")\" \
    -lat $LAT -lon $LON -rla $RLA -rlo $RLO -f $F -m -te $TE -cl $CL -o $DIR_SIM/$NAME\
    -txh $TXH -rxh $RXH 2>&1")

print(f"Command template: {COMMAND_TEMPLATE}")

# Read the LiDAR tile names (the DSM ASC tiles share these stems)
print(f"Reading file names...")
with open(get_data_path("src/data/terrain/lidar_laz_files_bonn.txt"), "r") as f:
    asc_files = f.readlines()
    asc_files = [asc_file.rstrip("\n") for asc_file in asc_files]
    asc_files = [asc_file.removesuffix(".laz") for asc_file in asc_files]
    print(f"Number of files: {len(asc_files)}")
    asc_files_string = " ".join(asc_files)

print(f"Reading LoRa samples and gateways data...")
data = pd.read_csv(get_data_path("src/data/preparation/lora_samples_and_gateways.csv"))
print(f"Starting to generate commands...")
commands = []
for index, row in data.iterrows():
    if index % 10000 == 0:
        print(f"Processing row {index}...")
    RXH = row['antenna_height']
    LAT = row['latitude_x']
    LON = row['longitude_x']
    RLA = row['latitude_y']
    RLO = row['longitude_y']
    NAME = row['hash']

    command = COMMAND_TEMPLATE.substitute(DIR_DSM=DIR_DSM, LAT=LAT, LON=LON, RLA=RLA, RLO=RLO, F=F, TE=TE,
                                          CL=CL, NAME=NAME, DIR_SIM=DIR_SIM, TXH=TXH, RXH=RXH)
    commands.append(command)
print(f"Generated {len(commands)} commands")
print(f"Example command: {commands[0]}")

def run_command(cmd):
    # Copy the current environment
    env = os.environ.copy()
    # Add/override the variables you need
    env["DIR_SIM"] = DIR_SIM
    env["DIR_DSM"] = DIR_DSM
    env["OUTPUT"] = "test"
    env["TILES_ONRW"] = asc_files_string

    # Now run the command with the modified environment
    time_stamp = pd.Timestamp.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"Running command! {time_stamp}")
    process = subprocess.Popen(cmd, shell=True, env=env)
    process.wait()



cpu_core_physical = psutil.cpu_count(logical=False)
print(f"Number of physical cores: {cpu_core_physical}")
print(f"Starting to run commands...")
cpu_cores_used = 30
with multiprocessing.Pool(processes=cpu_cores_used) as pool:
    pool.map(run_command, commands)

#nohup python3 lora_signal_server_parallel.py > output.log 2>&1 &
