#!/bin/bash


### Informations ###

# Informations about this script
if [[ $# -eq 0 ]] ; then
    echo "Usage:      $0 <Amtlicher Gebietsschlüssel>_<Gebiet>_<Koordinatenreferenzsystem> <Höhenmodell> <Ausgabename>"
    echo
    echo "Gebiete:    Region oder Gemeinde"
    echo "    05382_Rhein-Sieg-Kreis_EPSG25832"
    echo "    05314000_Bonn_EPSG25832"
    echo "    05382004_Alfter_EPSG25832"
    echo "    05382008_Bad-Honnef_EPSG25832"
    echo "    05382012_Bornheim_EPSG25832"
    echo "    05382016_Eitorf_EPSG25832"
    echo "    05382020_Hennef-Sieg_EPSG25832"
    echo "    05382024_Koenigswinter_EPSG25832"
    echo "    05382028_Lohmar_EPSG25832"
    echo "    05382032_Meckenheim_EPSG25832"
    echo "    05382036_Much_EPSG25832"
    echo "    05382040_Neunkirchen-Seelscheid_EPSG25832"
    echo "    05382044_Niederkassel_EPSG25832"
    echo "    05382048_Rheinbach_EPSG25832"
    echo "    05382052_Ruppichteroth_EPSG25832"
    echo "    05382056_Sankt-Augustin_EPSG25832"
    echo "    05382060_Siegburg_EPSG25832"
    echo "    05382064_Swisttal_EPSG25832"
    echo "    05382068_Troisdorf_EPSG25832"
    echo "    05382072_Wachtberg_EPSG25832"
    echo "    05382076_Windeck_EPSG25832"
    echo
    echo "Höhenmodelle: Geländemodell (DTM) oder Oberflächenmodell (DSM)"
    echo "    dtm"
    echo "    dsm"
    echo
    echo "Example:    $0 dsm output"
    exit 1
fi


### Installations ###

# Install SignalServer
#wget https://github.com/lmux/Signal-Server/archive/refs/heads/master.zip
#unzip master.zip
#rm master.zip
#mv Signal-Server-master SignalServer
#cd SignalServer/src
#sed -i 's/= \.\./= \/usr\/local\/bin/' Makefile # Change install path
#sudo make install

# Install PDAL
#sudo apt-get install pdal -y

# Install GDAL
#sudo apt-get install gdal-bin -y

# Install Parallel
#sudo apt-get install parallel -y

# Install MoreUtils (for Chronic)
#sudo apt-get install moreutils -y


### Variables ###

# This script lives in src/data/preparation/; terrain data lives in src/data/terrain/.
DIR=$(dirname "$0")
TERRAIN_DIR="$DIR/../terrain"

# Directory holding the PDAL pipeline configs (pipeline_dsm.json)
DIR_S="$TERRAIN_DIR"

# LAZ point clouds downloaded by lidar_downloader.py
DIR_LIDAR="$TERRAIN_DIR/lidar"

# Tile manifest (the .laz names; same list used by lidar_downloader.py)
FILES_ONRW="$TERRAIN_DIR/lidar_laz_files_bonn.txt"

# Tile stems (drop the .laz extension)
TILES_ONRW=$(cut -d. -f1 "$FILES_ONRW")

# Type of DEM to build; only "dsm" is consumed by lora_signal_server_parallel.py
DEM=$(echo "$1" | awk '{print tolower($0)}')

# Output directory for the converted ASC tiles, e.g. src/data/terrain/dsm
DIR_OUT="$TERRAIN_DIR/$DEM"
mkdir -p "$DIR_OUT"

# Parallel jobs
JOBS=16

### Conversions ###

# Parallelize the conversion:
# Transform LAZ files (point cloud) to DEM files (ENVI raster)
# Transform DEM files to ASC files (AAIGrid, reprojected to WGS84)
# Delete temporary files
parallel -j $JOBS --bar --halt now,fail=1 \
    chronic pdal pipeline --input $DIR_S/pipeline_$DEM.json --readers.las.filename=$DIR_LIDAR/{}.laz --writers.gdal.filename=$DIR_OUT/{}.dem ';' \
    chronic gdalwarp -s_srs EPSG:25832 -t_srs EPSG:4326 -r near -if ENVI -of AAIGrid $DIR_OUT/{}.dem $DIR_OUT/{}.asc ';' \
    rm -f $DIR_OUT/{}.dem $DIR_OUT/{}.dem.aux.xml $DIR_OUT/{}.hdr $DIR_OUT/{}.asc.aux.xml $DIR_OUT/{}.prj \
    ::: $(echo $TILES_ONRW)


