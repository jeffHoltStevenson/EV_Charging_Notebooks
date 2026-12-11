# EV_Charging_Notebooks
Simple visualizations of EV Chargers.
| Notebook    | Description |
| -------- | -------  |
| Download_Latest_Data | Run this first: saves every public charger in the US and Canada, with charger power (kW), to `latest.csv`. All the other notebooks read that file |
| DC_Fast_Chargers_Map_USA | Map of the USA with current DC fast chargers with 4 or more dispensers    |
| DC_Fast_Chargers_Map_USA-Animated | Same as above but animated and cool, BUT super slow to load     |
| Networks    | A density heatmap of states and charge networks. California is winning this.    |
| Facility_Types | Breakout by Facility Type in a stacked bar chart |
| Bjorn_Data | Bjørn Nyland's EV test results (charging curves, highway range, 1000 km challenge, acceleration, braking, noise, weight, degradation, bananas): 15 filterable charts with the Ioniq 5 highlighted |
| I90_Road_Trip_Planner | Stevenson, WA ⇄ Sioux Falls, SD on I-90 in a 2022 Ioniq 5: route map, every charger along the way, 100 kW+ fast-charger table with amenities, and a time-optimal charging plan with a Bozeman overnight |
| I84_I80_Road_Trip_Planner | Alternative route via Salt Lake City (I-84 / I-80 / I-29): finds a halfway overnight, compares a charging hotel vs. a DC-fast town, and compares against the I-90 route |
| Best_Charging_Route_Planner | Scores four routes (I-90, I-90/I-94, I-84/I-80 via Salt Lake City, I-84/I-80/I-76 via Denver) on fast-charger density and halfway charging hotels, then plans the best one |
| Route_Hotel_Chargers_Map | Interactive map of every hotel with Level 2 charging along the I-90 and I-84/I-80 routes; click a hotel for chargers, access, pricing, its website, nearest fast charger and directions |
| PNW_Hotel_Chargers_Map | Interactive map of every hotel with Level 2 charging in Washington, Oregon, Northern California, Southern B.C. and Vancouver Island, with click popups (including a link to each hotel's website) and a towns-with-the-most-charging-hotels table |



# How to use
* Know how to use any kind of Jupyter Notebook.
* Get a free AFDC API key at https://developer.nlr.gov/signup/ and save it in a file named
  `afdc_api_key.txt` in this folder (or set the `AFDC_API_KEY` environment variable).
  The file is in `.gitignore`, so the key is never pushed to GitHub.
* Run the Download_Latest_Data notebook FIRST, and again whenever you want fresher charger data.
  It's the only notebook that calls the charger API; the others read `latest.csv`
  (the road-trip and hotel notebooks through `local_stations.py`).
* Install geopandas and plotly libraries (tested with JupyterLab 4.6, pandas 3.0, plotly 7.1, geopandas 1.1 on Python 3.11).
* Open the .ipynb file in your notebook.
* Run notebook.
* Profit!

# Data source
Station data comes from the AFDC Alternative Fuel Stations API. In late 2025 NREL became the
National Laboratory of the Rockies (NLR) and the API host moved from `developer.nrel.gov`
(no longer resolves) to `developer.nlr.gov`. `Download_Latest_Data` uses the new host.
Driving routes (OSRM), hotel names, websites and amenities (OpenStreetMap) and extra hotel websites
(Overture Maps, via `overture_hotels.py`) aren't in the AFDC data, so the road-trip and hotel notebooks fetch
those once and cache them in `trip_data/`. Hotels with no known website link to their Google Maps page.

![image](https://github.com/jeffHoltStevenson/EV_Charging_Notebooks/assets/1831611/6833e408-41f9-4c98-a88d-69e62c686773)


