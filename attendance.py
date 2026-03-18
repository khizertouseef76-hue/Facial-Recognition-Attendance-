import csv
from datetime import datetime
import os

def mark_attendance(name, file_path="attendance.csv"):
    date_today = datetime.now().strftime("%Y-%m-%d")
    time_now = datetime.now().strftime("%H:%M:%S") 

    if not os.path.exists(file_path):
        with open(file_path, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(["Name", "Date", "Time"])

    with open(file_path, 'r') as f:
        lines = f.readlines()
        for line in lines:
            if name in line and date_today in line:
                return False

    with open(file_path, 'a', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([name, date_today, time_now])

    return True
