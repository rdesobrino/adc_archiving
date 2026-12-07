from lib import format
import os

def mapper(keys, data_fields, people_info):
    for key in keys.keys():  ## handles all key-matching that does not require additional formatting
        if key in data_fields:
            keys[key] = data_fields[key]
    keys["l_area"] = ", " + data_fields["l_area"]
    keys["date_desc"] = format.date_descr(data_fields["date"])
    if len(data_fields["f_start"]) != 5:
        data_fields["f_start"] = "0" + data_fields["f_start"]
        print("\n*********added a '0' to the start of", data_fields["f_start"], ". was that right?\n")
    keys["f_start"] = data_fields["f_start"] + ":00-09:00"
    if len(data_fields["f_stop"]) != 5:
        data_fields["f_stop"] = "0" + data_fields["f_stop"]
        print("\n*********added a '0' to the start of", data_fields["f_stop"], ". was that right?\n")
    keys["f_stop"] = data_fields["f_stop"] + ":00-09:00"

    dem_ct = 0
    ortho_ct = 0
    for tif in data_fields["tifs"]:     ## raster specific metadata
        data_fields["tifs"][tif], dem_ct, ortho_ct = format.describe_raster(tif, data_fields["tifs"][tif], data_fields["ms_v"], dem_ct, ortho_ct)

    if data_fields["rgb_v"]: ## if RGB camera used
        keys["rgb_desc"] = "true-color orthomosaic, "
        keys["rgb_meth"] = "RGB imagery was captured with a " + data_fields["rgb_v"] + " on a gimbal at " + data_fields[
            "f_alt"] + " meters altitude at " + data_fields["f_spd"] + " m/s with along-track overlap of " + \
                           data_fields["f_flap"] + "% and across-track overlap of " + data_fields["f_slap"] + "%."

    if data_fields["ms_v"]: ## only if a multispectral camera was used
        keys["ms_px_desc"] = ", multispectral orthomosaic: " + keys["ms_res"] + "m"
        keys["ms_desc"] =  " and multispectral orthomosaic"
        keys["ms_v"] =  data_fields["ms_v"] + " multispectral sensor"
        keys["ms_meth"] = "A " + data_fields["ms_v"] + " was flown nadir at " + data_fields[
            "m_alt"] + " meters altitude at " + data_fields["m_spd"] + " m/s with along-track overlap of " + data_fields[
                              "m_flap"] + "% and across-track overlap of " + data_fields[
                              "m_slap"] + "%. Calibration photos were taken at the start of each flight, and/or when lighting conditions changed."

    if ortho_ct > 1:    ## honestly embarrassing way to handle some specific grammar
        keys["ortho_s"] = "s"              ## todo if mult of one sensor need to add s
        keys["rgb_and_ortho"] = " and"     ## todo not inherently true
    if dem_ct > 1:
        keys["dsm_s"] = "s"

    keys["gps_desc"], keys["gps_meth"] = format.gps_methodology(data_fields["tifs"][tif], data_fields["gps_meth"], data_fields["gps_ref"]) ## from centerpoint of first tif

    bobo = data_fields["tifs"][tif]["bobo"]  ## only need one bounding box, RGB and MS will be slightly different but ah well
    keys["h_crs"] = data_fields["tifs"][tif]["hcs"] ## assumes all rasters are in same crs for description, but each gets written separately at data-level
    keys["webo"] = "-" + str(bobo[0][0])
    keys["ebo"] = "-" + str(bobo[1][0])
    keys["nobo"] = str(bobo[0][1])
    keys["sobo"] = str(bobo[1][1])
    keys["hyph_date"] = format.hyphenate_date(data_fields["date"])
    if data_fields["wx"]:
        keys["f_wx"] = "Flight occurred in " + data_fields["wx"] + " conditions."

    pis = data_fields["pis_last"].split(" ")  ## hilarious that I, Rachel de Sobrino, condone this method
    keys["fteam"] = ""
    keys["project_info"] = ""
    for person in pis:
        if person in people_info.keys(): ## TODO:  filter by year for project ?
            person_info = people_info[person]
            keys["fteam"] += format.make_pi_creators(person_info)
            for key in person_info:
                if key in keys.keys():
                   keys[key] = person_info[key]
            keys["pi_name"] += person_info["pi"] + ", "
        else:
            print("Who is ", person, "?????")

    if person_info["project_name"]:  ## TODO remove comma if no project name?
        keys["pi_name"] += "as part of the '" + person_info["project_name"] + "' project"  ## todo so this uses the narrative project description of the last person
                                                                                           ## todo whereas the award information comes from the first pi
                                                                                           ## todo in some ways this is useful but is also insider intel and you may prefer to specify
    keys["project_info"] = format.make_nsf_project(pis, people_info)

    team = data_fields["team"].split(" ")
    proc = data_fields["proc"].split(" ")
    for person in proc:
        if person not in team:
            team.append(person)
    if "RF" not in team and int(data_fields["date"][:2]) < 26:
        team.append("RF")
    for person in team:
        keys["fteam"] += format.make_tfs_creators(person)

    if data_fields["flag"] != "":
        print("**********Dataset has the following flag ***", data_fields["flag"], "***")
    if ":" not in data_fields["f_start"] or ":" not in data_fields["f_stop"] or len(data_fields["f_start"]) != 5 or len(data_fields["f_stop"]) != 5:
        print("\n***********Time is formatted incorrectly. Thanks csv formatting. Please reformat to 24 hour HH:MM\n Start: ", (data_fields["f_start"]), " Stop: ", (data_fields["f_stop"]))




    return keys





































