[out:json][timeout:120];
rel(around:12000,49.0069,8.4037)["boundary"="administrative"]["admin_level"~"^(6|8|9|10|11)$"]->.g;
.g out body geom;
way(r.g);
out tags;
node(around:14000,49.0069,8.4037)["place"~"^(city|town|village|suburb|quarter|neighbourhood|hamlet)$"];
out;
