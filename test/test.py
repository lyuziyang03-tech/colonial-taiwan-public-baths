import dash
from dash import html, dcc, Input, Output
import folium
import json
from datetime import datetime

"""
ADMIN_FILE = 

PLACES_FILE = 
"""


with open(ADMIN_FILE, encoding="utf-8") as f:
    admin_data = json.load(f)


with open(PLACES_FILE, encoding="utf-8") as f:
    places_data = json.load(f)



def check_date(feature, year):

    prop = feature["properties"]

    start = int(prop["valid_from"][:4])
    end = int(prop["valid_to"][:4])

    return start <= year <= end



def create_map(year):

    # -------------------------
    # filter admin
    # -------------------------
    admin_features = [
        f for f in admin_data["features"]
        if check_date(f, year)
    ]

    admin_geojson = {
        "type":"FeatureCollection",
        "features":admin_features
    }


    # -------------------------
    # filter places
    # -------------------------
    place_features = [
        f for f in places_data["features"]
        if check_date(f, year)
    ]

    place_geojson = {
        "type":"FeatureCollection",
        "features":place_features
    }


    m = folium.Map(
        location=[25.0,121.5],
        zoom_start=9,
        tiles="OpenStreetMap"
    )


    # -------------------------
    # Admin polygon
    # -------------------------

    folium.GeoJson(
        admin_geojson,
        name="行政區",
        style_function=lambda x:{
            "color":"black",
            "weight":1,
            "fillOpacity":0.05
        },

        tooltip=folium.GeoJsonTooltip(
            fields=[
                "name_ja",
                "level_ja"
            ],
            aliases=[
                "名稱",
                "層級"
            ]
        )

    ).add_to(m)



    # -------------------------
    # Places points
    # -------------------------

    for f in place_geojson["features"]:

        p = f["properties"]

        lat = f["geometry"]["coordinates"][1]
        lon = f["geometry"]["coordinates"][0]


        radius = max(
            5,
            min(
                p["visitor_num"]/3000,
                40
            )
        )


        popup = f"""
        <b>{p['place_name']}</b><br>
        所有者：{p['owner']}<br>
        人數：{p['visitor_num']:,}<br>
        地區：{p['region']}<br>
        資料來源：{p['source_title']}<br>
        出版年：{p['published_year']}
        """


        folium.CircleMarker(
            location=[
                lat,
                lon
            ],

            radius=radius,

            color="red",
            fill=True,
            fill_opacity=0.7,

            popup=popup,

            tooltip=p["place_name"]

        ).add_to(m)



    folium.LayerControl().add_to(m)


    return m.get_root().render()



# ======================
# Dash
# ======================

app = dash.Dash(__name__)


app.layout = html.Div([

    html.H2(
        "Mapping Public Baths in Colonial Taiwan"
    ),


    dcc.Slider(

        min=1924,
        max=1941,

        step=1,

        value=1924,

        marks={
            y:str(y)
            for y in range(1924,1942)
        },

        id="year-slider"

    ),


    html.Iframe(

        id="map",

        width="100%",

        height="750"

    )

])



@app.callback(
    Output("map","srcDoc"),
    Input("year-slider","value")
)

def update(year):

    return create_map(year)



if __name__=="__main__":

    app.run(debug=True)