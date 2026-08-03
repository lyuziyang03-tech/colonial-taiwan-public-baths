# Mapping Public Baths in Colonial Taiwan

## A Spatio-Temporal Database and Interactive Historical GIS of Public Baths in Japanese Colonial Taiwan

![Project Status](https://img.shields.io/badge/status-under%20development-orange)

## Overview

**Mapping Public Baths in Colonial Taiwan** is an interactive historical GIS project that reconstructs the spatial and temporal development of public baths (*kōshū yokujō*, 公共浴場) in Taiwan during the Japanese colonial period (1895–1945).

The project combines historical statistical records, geographic information systems (GIS), and narrative visualization techniques to explore how public bathing facilities developed as part of colonial public health administration, urban modernization, and everyday social infrastructure.

The current prototype focuses on:

**Taihoku Prefecture (臺北州), 1924–1941**

using data extracted mainly from Japanese colonial official statistical reports (*Taihoku Prefecture Statistical Books / 臺北州統計書*).

The long-term goal is to build a Taiwan-wide historical database of public baths covering all prefectures and administrative regions during the colonial period.

---

# Research Background

Public baths played an important role in modern public health and urban management in Japan and its colonies.

During the late Meiji and Taishō periods, bathing became increasingly associated with hygiene, disease prevention, and social improvement. Public bath facilities were not only places for personal cleanliness but also part of broader governmental efforts related to sanitation, urban planning, and social welfare.

In colonial Taiwan, public baths were established through different forms of administration and ownership. This project visualizes how these facilities were distributed geographically and how their usage changed over time.

---

# Main Features

## 1. Interactive Historical Map

The project provides an interactive map interface combining:

* Historical administrative boundaries
* Public bath locations
* Temporal filtering
* Historical metadata

Users can explore:

* Where public baths were located
* Which administrative areas developed more facilities
* How bathing attendance changed over time

---

## 2. Public Bath Attendance Visualization

The system visualizes annual bathing attendance statistics.

Current visualization includes:

* Individual public bath comparison
* Annual visitor trends
* Spatial distribution
* Ownership-based classification

Example analysis questions:

* Which public baths attracted the largest number of visitors?
* How did public bath usage change between 1924 and 1941?
* Were state-operated facilities different from local-operated facilities?

---

## 3. Ownership-Based Visualization

Public baths are categorized according to ownership:

| Ownership | Description                       |
| --------- | --------------------------------- |
| 州營        | Prefecture-operated               |
| 庄營        | Village-operated                  |
| 街營        | Street-operated                   |
| 會員組織      | Membership/community organization |

Different ownership types are displayed using different colors to highlight administrative differences.

---

## 4. Historical Timeline Integration

The project is designed to integrate historical events with spatial data.

Future timeline functions will connect:

* Public bath establishment
* Sanitation regulations
* Urban development projects
* Colonial government policies
* Public health campaigns

Users will be able to examine public baths within their broader historical context.

---

# Technology Stack

## Programming

* Python

## Visualization

* Dash
* Plotly
* Folium
* Leaflet

## Data Formats

* CSV
* GeoJSON

## Mapping

* Historical administrative boundary GeoJSON
* Interactive web maps

## Test Utilities

The `test` folder contains two Python scripts used for data preparation and map testing.

* The first script converts CSV datasets into GeoJSON format, allowing tabular historical records with geographic coordinates to be visualized as spatial data layers.
* The second script is a testing tool for Folium map generation, used to verify that GeoJSON layers, markers, and map interactions work correctly before integration into the main Dash application.

These scripts are not part of the main application workflow, but they can be reused when new datasets are added. If additional CSV files containing geographic information become available, the conversion script can be used to generate new GeoJSON files, and the Folium testing script can be used to validate the resulting map layers before deployment.

---

# Installation Guide

## 1. Create Environment

Recommended:

```bash
python -m venv venv
```

Activate environment:

Windows:

```bash
venv\Scripts\activate
```

Mac/Linux:

```bash
source venv/bin/activate
```

---

## 2. Install Dependencies

```bash
pip install -r requirements.txt
```

---

# Running the Application

Start Dash application:

```bash
python app.py
```

---

# User Guide

## Map Panel

### Year Selection

Use the timeline slider to select a year.

The map will update:

* Administrative boundaries
* Available public baths
* Historical events

---

## Public Bath Markers

Each marker represents a public bath.

Marker size:

* Larger circle = More visitors

Marker color:

* Different ownership categories

Click a marker to view:

* Bath name
* Location
* Owner
* Annual visitors
* Data source

---

## Historical Event Panel

The event panel displays historical events corresponding to the selected year.

Example:

Selecting 1930 will show:

* Events in 1930
* Related historical background
* Source references

---

# Current Limitations

This project is currently a prototype and remains under development.

The current version has several limitations:

## 1. Geographic Data

Current GeoJSON boundaries are preliminary.

Future improvements:

* More accurate historical boundaries
* Detailed township-level mapping
* Boundary changes

## 2. Public Bath Database

Current bath data focuses mainly on available statistical records.

Future improvements:

* More accurate coordinates
* Construction/opening dates
* Ownership changes

## 3. Historical Events

The current event database is incomplete.

Future development:

* Add public bath-related events
* Add sanitation policy changes
* Add urban infrastructure projects
* Connect events with spatial locations

## 4. Taiwan-wide Expansion

The current prototype focuses on:

**Taihoku Prefecture (臺北州)**

Future expansion:

* Hsinchu Prefecture (新竹州)
* Taichung Prefecture (臺中州)
* Tainan Prefecture (臺南州)
* Kaohsiung Prefecture (高雄州)
* Taitō Agency (臺東廳)
* Karenkō Agency (花蓮港廳)
* Penghu Agency (澎湖廳)

The final goal is a complete GIS database covering all colonial Taiwan.

---

# Citation

Historical data sources:

* Taihoku Prefecture Statistical Reports 1924-1941 (*臺北州統計書*)

Map service:

* Academia Sinica Historical Map Tile Server: https://gis.sinica.edu.tw/tileserver/

Historical background references:

* https://www.ritsumei-arsvi.org/essay/essay-478/
* Wikipedia

---

# License

This project is intended for historical research and educational visualization.

Please cite original archival sources when using the dataset.

---

# Project Status

**Current Version:** Prototype

**Research Area:** Taihoku Prefecture, Colonial Taiwan

**Period:** 1924–1941

**Future Goal:**
A comprehensive historical GIS database of public baths in Japanese colonial Taiwan.
