from osgeo import gdal
import os
import subprocess

os.chdir(os.path.split(os.path.abspath(__file__))[0])
cwd = os.path.join(os.getcwd(), "info")
gdal.UseExceptions()

def dms_dd(coords): ## transforms coordinates to decimal degrees from dms, as output from gdal
    nw = coords.split(",")
    for i in range(len(nw)):
        d = nw[i].split("d")[0].strip()
        m = nw[i].split("d")[1].split("'")[0].strip()
        s = nw[i].split("d")[1].split("'")[1].split('"')[0].strip()
        nw[i]=round(float(d)+(float(m)/60)+(float(s)/3600), 6)
    return nw

def bobo(info):
    bb = []
    for corner in ["Upper Left  (  ", "Lower Right (  "]:
        search = info[info.find(corner) + len(corner):].split(")")[1]
        bb.append(dms_dd(search[2:]))
    return bb

def centroid(info):
    center = info[info.find("Origin = (") + len("Origin = ("):].split(")")[0]
    return center

def get_hcs(info):
    hcs = info[info.find("PROJCRS[") + len("PROJCRS["):].split('"')[1]
    if hcs == "NAD83(2011) / UTM zone 6N":
        return "NAD_1983_UTM_Zone_6N"
    elif hcs == "NAD83(2011) / UTM zone 5N":
        return "NAD_1983_UTM_Zone_5N"
    print("This file is in ", hcs, " and I am about to break your script over it.")
    return hcs

def get_res(info):
    res = info[info.find("Pixel Size = (") + len("Pixel Size = ("):].split(',')[0]
    return round(float(res), 3) ##

def get_bands(info):
    bands = 0
    for i in range(1, info[info.find("Band"):].count("Band")+1):
        bands += 1
    return bands

def get_rows(info):
    rows = info[info.find("Size is ") + len("Size is "):].split(',')[0]
    return rows

def get_cols(info):
    cols = info[info.find("Size is ") + len("Size is "):].split(',')[1]
    cols = cols.split("\n")[0].strip()
    return cols

def cog_check(fpath): ## check if a raster meets Cloud Optimized GeoTiff requirements
    command = r'python "C:\Users\rcdesobrino\Desktop\repos\ADC_archiving\adc_archiving\lib\validate_cloud_optimized_geotiff.py" ' + fpath + " --full-check=yes -q"
    check = subprocess.call(command)
    if check == 1:  ## TODO, this only catches errors, not warnings
        command = r'python "C:\Users\rcdesobrino\Desktop\repos\ADC_archiving\adc_archiving\lib\validate_cloud_optimized_geotiff.py" ' + fpath + " --full-check=yes"
        print('\n' + subprocess.call(command) + '\n')

def micasense_max(fname, info):
    if info.find("STATISTICS_MAXIMUM=") != -1:
        positions = [i for i in range(len(info)) if info.startswith("STATISTICS_MAXIMUM=", i)]
        for i in range(len(positions)):
            max = info[positions[i]:].split('\n')[0]
            max = max[len("STATISTICS_MAXIMUM="):]
            if float(max) > 2 and len(positions) > 3:
                print(max)
                print(fname + " has a maximum band value higher than 1. Is it a Micasense ortho that needs to be divided by 32768?")
    else:
        print(fname + " does not have any statistics, so we did not check the Micasense values." )

def get_gdal(tif_path):  ##
    name = os.path.basename(tif_path).split(".")[0]
    with open(os.path.join(cwd, name + "_gdalinfo.txt"), "w") as text:
        info = gdal.Info(tif_path)  ## awrsom,e now save as txt and then pull bounding box etc
        text.write(info)
    data = {}
    data["hcs"] = get_hcs(info)
    data["res"] = get_res(info)
    data["bands"] = get_bands(info)
    data["rows"] = get_rows(info)
    data["cols"] = get_cols(info)
    data["bobo"] = bobo(info)
    data["center"] = centroid(info)
    cog_check(tif_path)
    micasense_max(name, info) ##TODO only call if prior to some date? and Micasense camera?
    return data

