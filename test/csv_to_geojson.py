import pandas as pd
import json


"""
CSV_FILE = 

OUTPUT_FILE = 
"""


df = pd.read_csv(CSV_FILE)


features = []


for _, row in df.iterrows():

    feature = {
        "type": "Feature",
        "properties": {
            "year": int(row["year"]),
            "valid_from": row["valid_from"],
            "valid_to": row["valid_to"],

            "place_name": row["place_name"],
            "place_id": row["place_id"],

            "region": row["region"],
            "owner": row["owner"],

            "source_title": row["source_title"],
            "published_year": int(row["published_year"]),
            "category": row["category"],

            "visitor_num": int(row["visitor_num"])
        },

        "geometry": {
            "type": "Point",
            "coordinates": [
                float(row["lon"]),
                float(row["lat"])
            ]
        }
    }

    features.append(feature)


geojson = {
    "type": "FeatureCollection",
    "features": features
}


with open(
    OUTPUT_FILE,
    "w",
    encoding="utf-8"
) as f:
    json.dump(
        geojson,
        f,
        ensure_ascii=False,
        indent=2
    )


print("done:", OUTPUT_FILE)