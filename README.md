# Ambulance Tracking and Emergency Management System Using Apache Spark (PySpark)

This is an academic demonstration project for Bengaluru. It generates **1,000 synthetic incident records**, processes them with PySpark, stores the processed data in Parquet, creates analysis charts, and provides a Streamlit dashboard with a Folium map and simulated dispatch workflow.

**Important:** This project does not use real ambulance records, live GPS, real traffic data, HDFS, or Hive. Do not describe simulated results as official Bengaluru statistics.

## Project files

- `etl.py` — generates synthetic incidents, calculates response time and writes Parquet.
- `analysis.py` — reads Parquet, calculates area-wise metrics and creates charts.
- `ambulance_map.py` — creates the interactive Folium map and optional dispatch route.
- `app.py` — Streamlit dashboard.
- `requirements.txt` — Python dependencies.

## Recommended environment

The project was developed for Ubuntu under WSL2 on Windows, using Python 3.10 and Java 17. PySpark requires Java.

## Setup in Ubuntu / WSL2

Open Ubuntu and change to the extracted project directory. Example:

```bash
cd ~/ambulance_tracking_project
```

Install Java 17 if it is not already installed:

```bash
sudo apt update
sudo apt install -y openjdk-17-jdk python3-pip python3-venv
```

Set Java for the current terminal:

```bash
export JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
export PATH=$JAVA_HOME/bin:$PATH
```

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the Python packages:

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

## Run the project

### 1. Generate and process data

```bash
python3 etl.py
```

This creates the `output_incidents` Parquet folder. To choose another output folder:

```bash
python3 etl.py my_output
```

### 2. Generate analysis charts

```bash
python3 analysis.py
```

The charts are saved as:

- `avg_response_by_borough.png`
- `delayed_incidents_by_borough.png`

### 3. Create the map

```bash
python3 ambulance_map.py
```

To create a dispatch route for an ambulance:

```bash
python3 ambulance_map.py AMB-02 WHITEFIELD
```

This writes `ambulance_map.html`. Routes and marker locations are approximate simulated coordinates, not road-navigation directions.

### 4. Start the dashboard

```bash
streamlit run app.py
```

Streamlit prints a local URL, usually `http://localhost:8501`. Open it in your browser.

## Demonstration workflow

1. Run `etl.py` to generate the data.
2. Run `analysis.py` to generate the charts.
3. Run `streamlit run app.py` to open the dashboard.
4. In Dispatch Center, choose an available ambulance and an emergency area.
5. Select **Dispatch Ambulance**. The fleet status changes to On Call and the map route is regenerated.
6. Use **Reset Demo Fleet** to restore the initial demonstration statuses.

## Project assumptions and limitations

- The incident dataset is synthetic and generated with a fixed random seed.
- The delay threshold is 8 minutes.
- Response time is represented by the difference between generated dispatch and arrival timestamps.
- Ambulance statuses, alerts and GPS positions are simulated.
- The map draws straight-line demonstration routes, not actual road routes.
- The response-time chart in the dashboard displays the area-wise values obtained in the project's analysis run; dispatching an ambulance does not recalculate those historical analysis values.
- This project does not configure a Hadoop HDFS cluster or Hive.

## Suggested report screenshots

Capture your own screenshots after running the project:

1. Terminal showing successful `etl.py` execution.
2. VS Code or terminal showing the `output_incidents` folder.
3. Terminal showing the area-wise output from `analysis.py`.
4. `avg_response_by_borough.png`.
5. `delayed_incidents_by_borough.png`.
6. Streamlit dashboard.
7. Dispatch Center after dispatch.
8. Map showing the simulated dispatch route.

Do not invent terminal outputs or screenshots. Use the results produced by your own run.
