# ------------------------------------------------------------
# 1. 導入圖書館
# ------------------------------------------------------------
# 管理路徑（pathlib）
from pathlib import Path

# 讀取 GeoJSON 文件中的區域多邊形（json）
import json

# 表格處理（pandas）
import pandas as pd

# 數量轉換（numpy）
import numpy as np

# 主框架（Dash）
from dash import Dash, html, dcc, Input, Output

# 簡單圖（Plotly Express）
import plotly.express as px

# 處理自定義地圖和數值（Plotly Graph Objects）
import plotly.graph_objects as go

# 可嵌入於 Dash 的互動地圖（Folium）
import folium
from folium import plugins


# ------------------------------------------------------------
# 2. 文件路徑
# ------------------------------------------------------------
# __file__ 是當前 app.py 文件； parent 文件夾是 project root
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
GEOJSON_DIR = DATA_DIR / "geojson"

PLACES_FILE = DATA_DIR / "places.csv"
TIME_SERIES_FILE = DATA_DIR / "time_series.csv"
SOURCE_FILE = DATA_DIR / "source_coverage_time_series.csv"
YEAR_EVENTS_FILE = DATA_DIR / "year_events.csv"
ADMIN_GEOJSON_FILE = GEOJSON_DIR / "taihoku_admin_test.geojson"
PLACES_GEOJSON_FILE = GEOJSON_DIR / "places.geojson"



# ------------------------------------------------------------
# 3. 加載數據
# ------------------------------------------------------------
# Dash 應用啓動後持續運行，Python 脚本只執行一次，之後每次交互，只會執行對應的 callback 函數


# 讀取地點
places_df = pd.read_csv(PLACES_FILE)

# 歷史統計年度
years = sorted(
    places_df["year"].astype(int).unique()
)

# Slider 顯示文字
year_labels = {
    i: str(year)
    for i, year in enumerate(years)
}

# 讀取 GEOJSON
with open(
    ADMIN_GEOJSON_FILE,
    encoding="utf-8"
) as f:
    admin_geojson = json.load(f)


with open(
    PLACES_GEOJSON_FILE,
    encoding="utf-8"
) as f:
    places_geojson = json.load(f)

# 防止類型錯誤
for feature in places_geojson["features"]:

    p=feature["properties"]

    for k,v in p.items():

        if isinstance(v,np.integer):
            p[k]=int(v)

        elif isinstance(v,np.floating):
            p[k]=float(v)

# 讀取事件   
year_events_df = pd.read_csv(
    YEAR_EVENTS_FILE
)

year_events_df["year"] = (
    year_events_df["year"]
    .astype(int)
)

# 讀取縂人數變化數據
time_df = pd.read_csv(TIME_SERIES_FILE)

time_df["year"] = time_df["year"].astype(int)

# 讀取資料來源
source_df = pd.read_csv(SOURCE_FILE)

# 清理欄位名稱
source_df.columns = source_df.columns.str.strip()

# 每一列代表有資料
source_df["coverage"] = 1

# coverage矩陣
coverage = source_df.pivot_table(
    index="region",
    columns="year",
    values="coverage",
    aggfunc="max",
    fill_value=0,
)


# 來源名稱矩陣
source_df["source_label"] = (
    source_df["source_title"]
    + " - "
    + source_df["category"]
)


source_titles = source_df.pivot_table(
    index="region",
    columns="year",
    values="source_label",
    aggfunc=lambda x: "<br>".join(x),
    fill_value="No source"
)

coverage = coverage.reindex(
    sorted(coverage.columns),
    axis=1
)

coverage = coverage.sort_index()


# ------------------------------------------------------------
# 4. 排版
# ------------------------------------------------------------

def apply_figure_style(fig, title=None):

    fig.update_layout(

        title=title,

        template="plotly_white",

        font=dict(
            family="Inter, Arial",
            size=14,
        ),

        paper_bgcolor="white",

        plot_bgcolor="white",

        margin=dict(
            l=80,
            r=40,
            t=70,
            b=60,
        ),
    )

    return fig


# ------------------------------------------------------------
# 5. 圖表
# ------------------------------------------------------------

# 總人數變化
def create_visitor_trend():

    fig = go.Figure()


    for region, group in time_df.groupby("region"):

        group = group.sort_values("year")

        fig.add_trace(
            go.Scatter(
                x=group["year"],
                y=group["total_visitor_num"],

                mode="lines+markers",

                name=region,

                marker={
                    "size": 9
                },

                line={
                    "width": 3
                },

                hovertemplate=(
                    "<b>Year %{x}</b><br>"
                    "Region: "
                    + region +
                    "<br>"
                    "Total Visitors: %{y:,}"
                    "<extra></extra>"
                )
            )
        )


    # 只使用資料中存在的年份
    available_years = sorted(
        time_df["year"].unique()
    )


    fig.update_layout(

        title="The Growth of Public Bath Usage in Taihoku Prefecture (1924-1941)",

        xaxis={

            "title": "Year",

            # 強制只顯示存在年份
            "tickmode": "array",

            "tickvals": available_years,

            "ticktext": [
                str(y)
                for y in available_years
            ],

        },

        yaxis={
            "title": "Total Visitors"
        },


        template="plotly_white",

        height=450,

        margin={
            "l":50,
            "r":20,
            "t":60,
            "b":50
        }

    )


    return fig

# 各浴場變化
def create_bath_trend():

    fig = go.Figure()


    for place_id, group in places_df.groupby("place_id"):

        group = group.sort_values("year")


        fig.add_trace(
            go.Scatter(
                x=group["year"],
                y=group["visitor_num"],

                mode="lines+markers",

                name=group["place_name"].iloc[0],

                hovertemplate=(
                    "<b>Year %{x}</b><br>"
                    "Location: "
                    + group["place_name"].iloc[0]
                    +
                    "<br>"
                    "Number of Visitors: %{y:,}"
                    "<extra></extra>"
                )
            )
        )


    fig.update_layout(

        title="Changes in Bathing Attendance by Public Bath in Taihoku Prefecture (1924-1941)",

        xaxis_title="Year",

        yaxis_title="Number of Visitors",

        template="plotly_white",

        height=500,

        hovermode="x unified"

    )


    return fig

# 資料完整度
def create_coverage_heatmap():

    fig = go.Figure()

    fig.add_trace(

        go.Heatmap(

            x=coverage.columns.astype(str),
            y=coverage.index,
            z=coverage.values,
            customdata=source_titles.values,

            zmin=0,
            zmax=1,

            colorscale=[
                [0.0, "#f5f5f5"],
                [0.499, "#f5f5f5"],
                [0.5, "#2E8B57"],
                [1.0, "#2E8B57"],
            ],

            showscale=False,

            xgap=3,
            ygap=3,

            hovertemplate=(
                "<b>%{y}</b><br>"
                "Year: %{x}<br>"
                "Source: %{customdata}<extra></extra>"
            ),

        )

    )

    fig.update_xaxes(
        title="Year",
        tickangle=-45,
    )

    fig.update_yaxes(
        title="Region",
    )

    return apply_figure_style(
        fig,
        "Coverage of Public Bath Statistical Sources (TaDELS)"
    )

# ------------------------------------------------------------
# 6. 地圖
# ------------------------------------------------------------

# PLOTLY 簡圖
def create_plotly_map(filtered_df):

# 使用 Plotly 地理投影顯示日本時期臺北州公共浴場。不同經營者使用不同圖層(trace)顯示。點大小代表入浴人數。
    OWNER_COLORS = {
        "州營": "red",
        "庄營": "blue",
        "街營": "green",
        "會員組織": "yellow",
    }

    fig = go.Figure()


    # 按經營者分組
    for owner, group in filtered_df.groupby("owner"):

        fig.add_trace(
            go.Scattergeo(
                lon=group["lon"],
                lat=group["lat"],

                mode="markers",

                name=owner,

                marker={
                    "size": group["visitor_num"],
                    "sizemode": "area",
                    "sizeref": 200,

                    "color": OWNER_COLORS.get(
                        owner,
                        "gray"
                    ),

                    "line": {
                        "width": 1,
                        "color": "black"
                    },
                },


                customdata=np.stack(
                    [
                        group["place_name"],
                        group["region"],
                        group["year"],
                        group["visitor_num"],
                        group["source_title"],
                    ],
                    axis=-1,
                ),


                hovertemplate=(
                    "<b>%{customdata[0]}</b><br>"
                    "Year: %{customdata[2]}<br>"
                    "Region: %{customdata[1]}<br>"
                    "Owner: "
                    + owner +
                    "<br>"
                    "Number of Visitors: %{customdata[3]:,}<br>"
                    "Source: %{customdata[4]}"
                    "<extra></extra>"
                ),
            )
        )


    fig.update_geos(
        projection_type="mercator",

        showland=True,
        landcolor="rgb(244,238,224)",

        showocean=True,
        oceancolor="rgb(216,231,239)",

        showcoastlines=True,

        lonaxis_range=[
            120.8,
            122.2
        ],

        lataxis_range=[
            24.3,
            25.6
        ],
    )


    fig.update_layout(
        title="Distribution of Public Baths in Taihoku Prefecture (1924-1941)",
        height=650,

        legend={
            "orientation": "h",
            "y":1.05
        },

        margin={
            "l":0,
            "r":0,
            "t":60,
            "b":0
        }
    )


    return fig


def create_folium_map(year):

    OWNER_COLORS = {
        "州營": "red",
        "庄營": "blue",
        "街營": "green",
        "會員組織": "yellow",
    }
    
    def valid_year(feature):

        p = feature["properties"]

        start = int(p["valid_from"][:4])
        end = int(p["valid_to"][:4])

        return start <= year <= end


    # -------------------------
    # 行政區
    # -------------------------

    admin_features = [
        f
        for f in admin_geojson["features"]
        if valid_year(f)
    ]


    admin_layer = {
        "type": "FeatureCollection",
        "features": admin_features
    }


    # -------------------------
    # 浴場
    # -------------------------

    place_features = [
        f
        for f in places_geojson["features"]
        if valid_year(f)
    ]


    place_layer = {
        "type": "FeatureCollection",
        "features": place_features
    }



    # -------------------------
    # Map
    # -------------------------

    m = folium.Map(

        location=[
            25.0,
            121.5
        ],

        zoom_start=9,

        tiles=None

    )


    # -------------------------
    # Basemap layers
    # -------------------------

    folium.TileLayer(
        "OpenStreetMap",
        name="OpenStreetMap"
    ).add_to(m)



    # -------------------------
    # Administrative polygon layer
    # -------------------------

    admin_group = folium.FeatureGroup(
        name="Administrative Districts of Taihoku Prefecture",
        show=True
    )


    folium.GeoJson(

        admin_layer,

        name="Administrative Districts",

        style_function=lambda feature: {

            "color": "#444",

            "weight": 1.2,

            "fillColor": "#8fbcd4",

            "fillOpacity": 0.25

        },


        highlight_function=lambda feature: {

            "weight": 3,

            "color": "black",

            "fillOpacity": 0.45

        },


        tooltip=folium.GeoJsonTooltip(

            fields=[
                "name_eng",
                "level_eng"
            ],

            aliases=[
                "Name",
                "Level"
            ],

            sticky=True

        ),


        popup=folium.GeoJsonPopup(

            fields=[
                "name_eng",
                "level_eng"
            ],

            aliases=[
                "Name",
                "Level"
            ]

        )

    ).add_to(admin_group)


    admin_group.add_to(m)



    # -------------------------
    # Public bath layer
    # -------------------------

    bath_group = folium.FeatureGroup(

        name="Public Baths",

        show=True

    )


    for f in place_layer["features"]:

        p = f["properties"]

        lon, lat = (
            f["geometry"]["coordinates"]
        )


        radius = max(
            5,
            min(
                p["visitor_num"] / 3000,
                35
            )
        )


        popup = f"""
        <div style="
        font-size:14px;
        ">
        
        <b>{p['place_name']}</b>
        <br>
        Region: {p['region']}
        <br>
        Owner: {p['owner']}
        <br>
        Number of Visitors:
        {p['visitor_num']:,}
        <br>
        Year:
        {p['year']}
        <br>
        Source:
        {p['source_title']}

        </div>
        """



        folium.CircleMarker(

            location=[
                lat,
                lon
            ],

            radius=radius,

            color="black",

            fill=True,

            fill_color=OWNER_COLORS.get(
            p["owner"],
            "gray"
            ),

            fill_opacity=0.7,

            tooltip=folium.Tooltip(
                p["place_name"]
            ),

            popup=folium.Popup(
                popup,
                max_width=300
            )

        ).add_to(bath_group)



    bath_group.add_to(m)



    # -------------------------
    # Layer switch
    # -------------------------

    folium.LayerControl(
        collapsed=False
    ).add_to(m)



    return m.get_root().render()

def create_year_event_panel(year):

    events = year_events_df[
        year_events_df["year"] == year
    ]


    children = [

        html.H3(
            f"{year} Historical Events"
        )

    ]


    if events.empty:

        children.append(
            html.P(
                "No recorded events."
            )
        )

        return children



    for _, row in events.iterrows():

        children.append(

            html.Div(

                [

                    html.H4(
                        row["event_title"]
                    ),

                    html.P(
                        row["description"]
                    ),

                    html.Small(
                        f"Source: {row['source']}"
                    )

                ],

                className="event-item"

            )

        )


    return children

# ------------------------------------------------------------
# 7. Dash App
# ------------------------------------------------------------
app = Dash(
    __name__,
    suppress_callback_exceptions=True
)
server = app.server

# ------------------------------------------------------------
# 8. App 排版
# ------------------------------------------------------------
app.layout = html.Div(
    id="app-shell",
    className="app-shell theme-light",
    children=[
        html.Div(
            className="hero",
            children=[
                html.P("Dash narrative mapping", className="eyebrow"),
                html.H1("Mapping Public Baths in Colonial Taiwan"),
                html.P(
                    "A Spatio-Temporal Database Based on Official Statistical Reports of Taiwan's Prefectures",
                    className="hero-subtitle",
                ),
            ],
        ),
        html.Div(
            className="main-grid",
            children=[
                html.Main(
                    className="content-panel",
                    children=[
                        html.Section(
                            className="narrative-card",
                            children=[
                                html.H2("Purpose"),
                                dcc.Markdown(
                                    """
                                    This project aims to visualize the development of public bath 
                                    facilities during the Japanese colonial period in Taiwan through 
                                    historical statistical data, combining temporal trends and 
                                    geographic distribution. The initial focus will be on **Taihoku Shū (臺北州)**
                                    from 1924-1941, where the statistical records are relatively complete, 
                                    before expanding the dataset to include other regions and prefectures.
                                    
                                    **Source: 
                                    Taiwan Colonial Statistics Database (http://tcsd.lib.ntu.edu.tw/), Taiwan Database for Empirical Legal Studies (TaDELS), implemented by the TaDELS Project and digitized by the College of Law, National Taiwan University. ©2008 National Taiwan University.
                                    Historical Taiwan Map Layers WMTS (https://gis.sinica.edu.tw/tileserver/), the Center for Geographic Information Science, Research Center for Humanities and Social Sciences, Academia Sinica.**
                                    
                                    **Note:** Spatial locations and historical information of public bath facilities were 
                                    referenced from Zeng Chih-Teng (2013), *日治時期臺灣溫泉公共浴場之建築研究*, along with 
                                    related archival materials from the Lanyang Museum and the National Museum 
                                    of Taiwan History's Taiwan Cultural Memory Bank. Geographic coordinates used in this project 
                                    were manually identified and georeferenced based on Google Maps for visualization 
                                    purposes; they represent approximate locations rather than original survey 
                                    coordinates.
                                    """
                                ),
                            ],
                        ),
                        html.Section(
                            className="narrative-card",
                            children=[
                                html.H2("What is a Public Bath?"),
                                dcc.Markdown(
                                    """
                        **Public baths (公共浴場 / 公衆浴場)** were not merely places for personal bathing, 
                        but became important institutions of modern public health and urban governance in 
                        Japan and its colonies.

                        Although bathing had long been practiced in Japan, the modern idea of the public bath 
                        was shaped during the late nineteenth and early twentieth centuries. Around the 1890s, 
                        Japanese medical and hygiene experts increasingly emphasized bathing as a hygienic 
                        practice, influenced partly by European public health discussions. At the same time, 
                        public baths were viewed as facilities for improving the sanitary conditions of urban 
                        workers and lower-income populations.

                        The establishment of public baths therefore reflected broader concerns of modern 
                        hygiene administration: preventing infectious diseases, promoting cleanliness, and 
                        regulating everyday life through public infrastructure. During the Taishō period, 
                        government-operated and publicly supported baths (公設浴場) expanded in Japanese cities, 
                        often combining administrative management with private operation.

                        In colonial Taiwan, public baths similarly functioned as part of colonial sanitary 
                        governance. Their distribution, management, and usage statistics provide insight into 
                        how modern hygiene systems were introduced, adapted, and institutionalized across 
                        different regions.

                        Source: Ritsumeikan Asia-Japan Research Organization, 
                        「入浴好きな日本人」言説はいかに生まれたのか 
                        (https://www.ritsumei-arsvi.org/essay/essay-478/)
                        """
                                ),
                            ],
                        ),
                        # ------------------------------------------------
                        # TABBED / FOLDER-LIKE PLOT AREA
                        # ------------------------------------------------
                        html.Section(
                            className="folder-card",
                            children=[

                                html.Div(
                                    className="folder-heading",
                                    children=[
                                        html.H2("Public Bath Map"),
                                        html.P(
                                            "Explore public baths by year."
                                        ),
                                    ],
                                ),

                                dcc.Tabs(
                                    id="plot-tabs",
                                    value="plotly-map",
                                    children=[
                                        dcc.Tab(
                                            label="Plotly Map",
                                            value="plotly-map",
                                        ),
                                        dcc.Tab(
                                            label="Visitor Trend",
                                            value="visitor-trend",
                                        ),
                                        dcc.Tab(
                                            label="Bath Trend",
                                            value="bath-trend"
                                        ),
                                    ],
                                ),


                                html.Div(
                                    id="tab-content",
                                    className="tab-content",
                                    children=[
                                        html.Button(
                                            "▶ Play",
                                            id="play-button",
                                            n_clicks=0
                                        ),
                                        
                                        dcc.Slider(
                                            id="year-slider",
                                            min=0,
                                            max=len(years)-1,
                                            value=0,
                                            marks=year_labels,
                                            step=1,
                                        ),
                                        
                                        dcc.Interval(
                                            id="year-animation",
                                            interval=1500,   # 1500 milliseconds = 1.5秒
                                            n_intervals=0,
                                            disabled=True
                                        ),

                                        dcc.Graph(
                                            id="bath-map"
                                        )                                    
                                    ],
                                )

                            ],
                        ),
                                html.Section(
                                    className="folder-card",
                                    children=[

                                        html.Div(
                                            className="folder-heading",
                                            children=[
                                                html.H2(
                                                    "Historical GIS Map"
                                                ),
                                                html.P(
                                                    "Explore the historical administrative boundaries and public bath locations by year."
                                                ),
                                            ],
                                        ),


                                        dcc.Slider(
                                            id="folium-year-slider",

                                            min=1920,

                                            max=1945,

                                            value=1924,

                                            marks={
                                                y:str(y)
                                                for y in range(
                                                    1894,
                                                    1947,
                                                    5
                                                )
                                            },

                                            step=1
                                        ),

                        html.Div(
                            className="folium-event-container",

                            children=[

                                html.Iframe(
                                    id="folium-map",
                                    style={
                                        "flex": "7",
                                        "height": "700px",
                                        "border": "none"
                                    }
                                ),


                                html.Div(
                                    id="event-panel",
                                    className="event-panel",
                                    style={
                                        "flex": "3"
                                    }
                                )

                            ]
                        )

                                    ]
                                ),
                        html.Section(
                            className="narrative-card",
                            children=[
                                html.H2("Data Coverage"),
                                html.P(
                                    """
                                    This heatmap shows the temporal and regional coverage of public bath statistics 
                                    during the Japanese colonial period. Each cell indicates whether statistical data 
                                    is available for a specific year and region; hovering over a cell reveals the 
                                    original source, including the statistical publication title and table name. 
                                    Data were identified through keyword searches for “浴場” in the Taiwan Colonial 
                                    Statistics Database (TaDELS).
                                    """
                                ),
                                html.Div(
                                    className="table-wrap",
                                    children=[
                                        dcc.Graph(
                                            figure=create_coverage_heatmap(),
                                        )
                                    ],
                                ),
                            ],
                        ),
                    ],
                ),
            ],
        ),
    ],
)

# ------------------------------------------------------------
# 9. CALLBACK
# ------------------------------------------------------------
from dash import Dash, html, dcc, Input, Output, State

@app.callback(
    Output(
        "tab-content",
        "children"
    ),

    Input(
        "plot-tabs",
        "value"
    )
)
def render_tab(tab):

    if tab == "plotly-map":

        return html.Div(
            [

                html.Button(
                    "Play",
                    id="play-button",
                    className="play-button"
                ),


                dcc.Slider(
                    id="year-slider",
                    min=0,
                    max=len(years)-1,
                    value=0,
                    marks=year_labels
                ),

                dcc.Interval(
                    id="year-animation",
                    interval=1500,
                    disabled=True
                ),


                dcc.Graph(
                    id="bath-map",
                    figure=create_plotly_map(
                        places_df[
                            places_df["year"]==years[0]
                        ]
                    )
                )

            ]
        )


    elif tab == "visitor-trend":

        return html.Div(

            children=[

                dcc.Graph(
                    figure=create_visitor_trend()
                )

            ],

            className="map-container"

        )
        
    elif tab == "bath-trend":

        return html.Div(
            [
                dcc.Graph(
                    figure=create_bath_trend()
                )
            ],
            className="map-container"
        )

@app.callback(
    Output(
        "year-animation",
        "disabled"
    ),

    Input(
        "play-button",
        "n_clicks"
    )
)
def toggle_play(n):

    if n is None:
        return True

    if n % 2 == 1:
        return False

    return True

from dash import ctx

@app.callback(
    Output("year-slider", "value"),
    Input("year-animation", "n_intervals"),
    State("year-slider", "value"),
)
def animate_year(n, current):

    # 第一次初始化不動
    if ctx.triggered_id is None:
        return current

    if current >= len(years)-1:
        return 0

    return current + 1

@app.callback(
    Output("bath-map", "figure"),
    Input("year-slider", "value")
)
def update_map(year_index):

    selected_year = years[year_index]

    filtered_df = places_df[
        places_df["year"] == selected_year
    ]

    return create_plotly_map(filtered_df)
    
@app.callback(
    Output("folium-map","srcDoc"),
    Output("event-panel","children"),
    Input("folium-year-slider","value")
)
def update_folium_map(year):

    if year is None:
        year = years[0]


    return (

        create_folium_map(
            int(year)
        ),

        create_year_event_panel(
            int(year)
        )

    )

# ------------------------------------------------------------
# 10. 運行
# ------------------------------------------------------------
if __name__ == "__main__":
    app.run(debug=True)