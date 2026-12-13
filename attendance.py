import cv2, os, csv
import numpy as np
import face_recognition
from datetime import datetime

KNOWN_DIR = "known_faces"
LOG_FILE = "attendance.csv"
TOLERANCE = 0.5  # lower = stricter matching

known_encodings, known_names = [], []
for file in os.listdir(KNOWN_DIR):
    if file.lower().endswith((".jpg", ".jpeg", ".png")):
        img = face_recognition.load_image_file(os.path.join(KNOWN_DIR, file))
        enc = face_recognition.face_encodings(img)
        if enc:
            known_encodings.append(enc[0])
            known_names.append(os.path.splitext(file)[0])
        else:
            print("No face found in", file)

if not os.path.exists(LOG_FILE):
    with open(LOG_FILE, "w", newline="") as f:
        csv.writer(f).writerow(["Name_Roll", "Date", "Time", "Status"])

def already_marked(name, date):
    with open(LOG_FILE) as f:
        return any(r[0] == name and r[1] == date for r in csv.reader(f))

def mark(name):
    now = datetime.now()
    date, time = now.strftime("%Y-%m-%d"), now.strftime("%H:%M:%S")
    if not already_marked(name, date):
        with open(LOG_FILE, "a", newline="") as f:
            csv.writer(f).writerow([name, date, time, "Present"])
        print(f"Marked {name} present at {time}")

cap = cv2.VideoCapture(0)
while True:
    ok, frame = cap.read()
    if not ok:
        break
    small = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
    rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)

    locations = face_recognition.face_locations(rgb)
    encodings = face_recognition.face_encodings(rgb, locations)

    for enc, (top, right, bottom, left) in zip(encodings, locations):
        label = "Unknown"
        if known_encodings:
            dists = face_recognition.face_distance(known_encodings, enc)
            best = int(np.argmin(dists))
            if dists[best] <= TOLERANCE:
                label = known_names[best]
                mark(label)
        top, right, bottom, left = top*4, right*4, bottom*4, left*4
        color = (0, 200, 0) if label != "Unknown" else (0, 0, 255)
        cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
        cv2.putText(frame, label, (left, top - 8),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

    cv2.imshow("Attendance - press p to quit", frame)
    if cv2.waitKey(1) & 0xFF == ord("p"):
        break
cap.release()
cv2.destroyAllWindows()