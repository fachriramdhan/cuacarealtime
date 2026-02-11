import requests
from flask import Flask, render_template, jsonify
from datetime import datetime
import time
import csv
import os
import threading

app = Flask(__name__)

DAERAH_BEKASI = {
    "Bantargebang": {"id": "BKS-01", "lat": -6.34, "lon": 106.99},
    "Bekasi Barat": {"id": "BKS-02", "lat": -6.23, "lon": 106.97},
    "Bekasi Selatan": {"id": "BKS-03", "lat": -6.26, "lon": 106.98},
    "Bekasi Timur": {"id": "BKS-04", "lat": -6.25, "lon": 107.01},
    "Bekasi Utara": {"id": "BKS-05", "lat": -6.21, "lon": 107.01},
    "Jatiasih": {"id": "BKS-06", "lat": -6.31, "lon": 106.96},
    "Jatisampurna": {"id": "BKS-07", "lat": -6.37, "lon": 106.92},
    "Medansatria": {"id": "BKS-08", "lat": -6.20, "lon": 106.98},
    "Mustikajaya": {"id": "BKS-09", "lat": -6.29, "lon": 107.03},
    "Pondok Gede": {"id": "BKS-10", "lat": -6.28, "lon": 106.92},
    "Pondok Melati": {"id": "BKS-11", "lat": -6.31, "lon": 106.92},
    "Rawalumbu": {"id": "BKS-12", "lat": -6.28, "lon": 107.00}
}

# Kamus untuk menyimpan data terakhir yang dicatat (History)
last_logged_state = {}

def get_weather_data():
    lats = ",".join([str(v['lat']) for v in DAERAH_BEKASI.values()])
    lons = ",".join([str(v['lon']) for v in DAERAH_BEKASI.values()])
    url = f"https://api.open-meteo.com/v1/forecast?latitude={lats}&longitude={lons}&current=temperature_2m,weather_code,relative_humidity_2m,precipitation&hourly=temperature_2m,weather_code,precipitation&timezone=Asia%2FJakarta"
    
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            raw_data = response.json()
            results = []
            for i, name in enumerate(DAERAH_BEKASI.keys()):
                curr = raw_data[i]['current']
                hourly = raw_data[i]['hourly']
                
                # Logic Hujan Akurat
                rain_now = curr['precipitation']
                if rain_now > 0.5: kondisi, icon = "Hujan", "🌧️"
                elif rain_now > 0: kondisi, icon = "Gerimis", "🌦️"
                else: kondisi, icon = "Berawan", "☁️"

                # Timeline Logic
                now_hour = datetime.now().strftime("%Y-%m-%dT%H:00")
                try: start_idx = hourly['time'].index(now_hour) + 1
                except: start_idx = 0
                timeline = [{"jam": hourly['time'][j][-5:], "temp": f"{round(hourly['temperature_2m'][j])}°", "icon": "🌧️" if hourly['precipitation'][j] > 0 else "☁️"} for j in range(start_idx, start_idx + 5)]

                results.append({
                    "id_wilayah": DAERAH_BEKASI[name]['id'],
                    "nama": name,
                    "suhu": round(curr['temperature_2m'], 1),
                    "kelembapan": curr['relative_humidity_2m'],
                    "curah_hujan": rain_now,
                    "kondisi_teks": kondisi,
                    "icon": icon,
                    "timeline": timeline,
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                })
            return results
    except: return []

def auto_logger():
    global last_logged_state
    print("Sistem Logger Deteksi Perubahan Aktif...")
    
    while True:
        data = get_weather_data()
        if data:
            changes_detected = []
            
            for d in data:
                id_w = d['id_wilayah']
                # Bandingkan suhu dan curah hujan dengan data terakhir di memori
                current_state = (d['suhu'], d['curah_hujan'], d['kondisi_teks'])
                
                if id_w not in last_logged_state or last_logged_state[id_w] != current_state:
                    changes_detected.append(d)
                    last_logged_state[id_w] = current_state # Update state terakhir

            # Jika ada perubahan, baru tulis ke CSV
            if changes_detected:
                file_exists = os.path.isfile('database_cuaca_bekasi.csv')
                with open('database_cuaca_bekasi.csv', mode='a', newline='') as f:
                    writer = csv.DictWriter(f, fieldnames=["id_wilayah", "timestamp", "nama", "suhu", "kelembapan", "curah_hujan", "kondisi_teks"])
                    if not file_exists:
                        writer.writeheader()
                    for d in changes_detected:
                        row = {k: v for k, v in d.items() if k not in ['timeline', 'icon']}
                        writer.writerow(row)
                print(f"[{datetime.now().strftime('%H:%M:%S')}] {len(changes_detected)} wilayah berubah. CSV diperbarui.")

        # Cek setiap 10 detik untuk efisiensi Mac Anda
        time.sleep(10)

@app.route('/')
def index():
    return render_template('index.html', daerahs=get_weather_data())

@app.route('/api/status')
def api_status():
    return jsonify(get_weather_data())

if __name__ == '__main__':
    threading.Thread(target=auto_logger, daemon=True).start()
    app.run(debug=True, port=8080)