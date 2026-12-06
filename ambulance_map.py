import sys
import folium
from folium.plugins import AntPath

CENTER = [12.9716, 77.5946]
AREAS = {
    "WHITEFIELD": [12.9698, 77.7500],
    "INDIRANAGAR": [12.9784, 77.6408],
    "KORAMANGALA": [12.9352, 77.6245],
    "JAYANAGAR": [12.9250, 77.5838],
    "ELECTRONIC CITY": [12.8399, 77.6770],
}
AMBULANCES = {
    "AMB-01": [12.9600, 77.7350], "AMB-02": [12.9850, 77.7200],
    "AMB-03": [12.9750, 77.6250], "AMB-04": [12.9900, 77.6500],
    "AMB-05": [12.9400, 77.6150], "AMB-06": [12.9300, 77.6350],
    "AMB-07": [12.9150, 77.5750], "AMB-08": [12.9350, 77.5900],
    "AMB-09": [12.8500, 77.6650], "AMB-10": [12.8300, 77.6900],
}

def main():
    selected_ambulance = sys.argv[1] if len(sys.argv) > 1 else None
    selected_area = sys.argv[2].upper() if len(sys.argv) > 2 else None

    m = folium.Map(location=CENTER, zoom_start=11, control_scale=True)
    folium.Marker(CENTER, tooltip="Bengaluru Control Centre",
                  icon=folium.Icon(color="blue", icon="info-sign")).add_to(m)

    for area, coords in AREAS.items():
        folium.CircleMarker(coords, radius=7, color="darkblue",
                            fill=True, fill_opacity=0.8,
                            tooltip=area.title()).add_to(m)

    for amb_id, coords in AMBULANCES.items():
        folium.Marker(coords, tooltip=f"{amb_id} (simulated)",
                      icon=folium.Icon(color="red", icon="ambulance", prefix="fa")).add_to(m)

    if selected_ambulance in AMBULANCES and selected_area in AREAS:
        origin = AMBULANCES[selected_ambulance]
        destination = AREAS[selected_area]
        folium.PolyLine([origin, destination], color="red", weight=5,
                        dash_array="8, 10", tooltip="Simulated dispatch route").add_to(m)
        folium.Marker(destination, tooltip=f"Emergency: {selected_area.title()}",
                      icon=folium.Icon(color="green", icon="plus-sign")).add_to(m)

    m.save("ambulance_map.html")
    print("Map saved as ambulance_map.html")

if __name__ == "__main__":
    main()
