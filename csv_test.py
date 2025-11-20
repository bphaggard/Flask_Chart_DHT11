from flask import Flask, render_template
from temperature import DHT11
import csv
import time
import threading
import os

app = Flask(__name__)

dht11 = DHT11(17)
filename = "dht_records.csv"
fields = ["temperature", "humidity", "time"]


def measurement_loop():
    """Smyčka, která každých 5 s načte data z DHT11 a uloží je do CSV."""
    while True:
        humidity, temperature = dht11.read_data()

        if temperature != 0.0:
            print(f"Teplota: {temperature}˚C, Vlhkost: {humidity}%")

            record = {
                "temperature": temperature,
                "humidity": humidity,
                "time": time.strftime("%H:%M:%S")
            }

            file_exists = os.path.exists(filename)

            with open(filename, "a", newline="", encoding="utf-8") as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=fields)
                if not file_exists or os.path.getsize(filename) == 0:
                    writer.writeheader()
                writer.writerow(record)

        time.sleep(5)


@app.route("/")
def csv_graf():
    labels = []   # osa X – čas
    values = []   # osa Y – teplota

    # když ještě není CSV, pošleme prázdná data
    if not os.path.exists(filename):
        return render_template("csv_graf.html", labels=labels, data=values)

    with open(filename, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)  # jména sloupců: temperature, humidity, time

        for row in reader:
            labels.append(row["time"])
            values.append(float(row["temperature"]))

    # ⚠️ DŮLEŽITÉ: template čeká proměnnou "data", ne "values"
    return render_template("csv_graf.html", labels=labels, data=values)


if __name__ == "__main__":
    # spustíme měření v pozadí
    t = threading.Thread(target=measurement_loop, daemon=True)
    t.start()

    # spustíme Flask
    app.run(host="127.0.0.1", port=5005, debug=True)
