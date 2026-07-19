import sqlite3
import random
from datetime import date, timedelta, time

DB_PATH = "hospital_scheduler.db"
random.seed(42)

emergencies = [
    ("Chest Pain", "Cardiology", 35),
    ("Stroke", "Neurology", 60),
    ("Trauma", "Surgery", 45),
    ("Asthma", "Respiratory", 30),
    ("Seizure", "Neurology", 40),
    ("Fracture", "Orthopedics", 50),
    ("Appendicitis", "General Surgery", 55),
    ("Cardiac Arrest", "Critical Care", 70),
    ("Allergic Reaction", "Emergency Medicine", 25),
    ("Burns", "Burn Unit", 45),
    ("Pregnancy Complication", "OB/GYN", 40),
    ("Respiratory Distress", "Respiratory", 35),
]

doctors = [
    ("Dr. Asha Patel", "07:00", "15:00", "Cardiology"),
    ("Dr. Ben Ortiz", "08:00", "16:00", "Emergency Medicine"),
    ("Dr. Carla Singh", "09:00", "17:00", "Neurology"),
    ("Dr. Daniel Kim", "07:00", "15:00", "Surgery"),
    ("Dr. Elena Brooks", "10:00", "18:00", "Respiratory"),
    ("Dr. Farah Khan", "08:00", "16:00", "Orthopedics"),
    ("Dr. Gavin Lee", "09:00", "17:00", "General Surgery"),
    ("Dr. Hannah Moore", "11:00", "19:00", "Critical Care"),
    ("Dr. Isaac Grant", "07:00", "15:00", "OB/GYN"),
    ("Dr. Julia Chen", "08:00", "16:00", "Burn Unit"),
    ("Dr. Malik Hassan", "09:00", "17:00", "Emergency Medicine"),
    ("Dr. Nina Alvarez", "10:00", "18:00", "Neurology"),
]

coverage = {
    "Dr. Asha Patel": ["Chest Pain", "Cardiac Arrest"],
    "Dr. Ben Ortiz": ["Allergic Reaction", "Asthma", "Respiratory Distress"],
    "Dr. Carla Singh": ["Stroke", "Seizure"],
    "Dr. Daniel Kim": ["Trauma", "Appendicitis"],
    "Dr. Elena Brooks": ["Asthma", "Respiratory Distress"],
    "Dr. Farah Khan": ["Fracture", "Trauma"],
    "Dr. Gavin Lee": ["Appendicitis", "Trauma"],
    "Dr. Hannah Moore": ["Cardiac Arrest", "Respiratory Distress"],
    "Dr. Isaac Grant": ["Pregnancy Complication"],
    "Dr. Julia Chen": ["Burns"],
    "Dr. Malik Hassan": ["Allergic Reaction", "Chest Pain", "Respiratory Distress"],
    "Dr. Nina Alvarez": ["Stroke", "Seizure", "Chest Pain"],
}

rooms = [
    ("Room 1", "Trauma,Fracture,Burns"),
    ("Room 2", "Cardiac Arrest,Chest Pain,Respiratory Distress"),
    ("Room 3", "Stroke,Seizure"),
    ("Room 4", "Asthma,Respiratory Distress"),
    ("Room 5", "Trauma,Fracture"),
    ("Room 6", "Appendicitis,Trauma"),
    ("Room 7", "Pregnancy Complication,Allergic Reaction"),
    ("Room 8", "Chest Pain,Cardiac Arrest,Stroke"),
]

room_compatibility = {
    "Room 1": ["Trauma", "Fracture", "Burns"],
    "Room 2": ["Cardiac Arrest", "Chest Pain", "Respiratory Distress"],
    "Room 3": ["Stroke", "Seizure"],
    "Room 4": ["Asthma", "Respiratory Distress"],
    "Room 5": ["Trauma", "Fracture"],
    "Room 6": ["Appendicitis", "Trauma"],
    "Room 7": ["Pregnancy Complication", "Allergic Reaction"],
    "Room 8": ["Chest Pain", "Cardiac Arrest", "Stroke"],
}

first_names = [
    "Aiden", "Maya", "Liam", "Sophia", "Noah", "Emma", "Elijah", "Olivia", "Lucas", "Ava",
    "Mason", "Isabella", "Ethan", "Mia", "James", "Amelia", "Benjamin", "Harper", "Logan",
    "Evelyn", "Henry", "Abigail", "Alexander", "Emily", "Sebastian", "Charlotte", "Jack",
    "Scarlett", "Owen", "Grace", "Samuel", "Chloe", "Matthew", "Ellie", "Levi", "Lily",
    "David", "Nora", "Joseph", "Hazel", "John", "Violet", "Wyatt", "Aurora", "Nathan",
    "Penelope", "Isaac", "Lucy", "Caleb", "Zoe", "Julian", "Stella", "Leo", "Naomi",
    "Hudson", "Ruby", "Ryan", "Ivy", "Adam", "Clara"
]

last_names = [
    "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
    "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson",
    "Thomas", "Taylor", "Moore", "Jackson", "Martin", "Lee", "Perez", "Thompson",
    "White", "Harris", "Sanchez", "Clark", "Ramirez", "Lewis", "Robinson", "Walker", "Young"
]


def parse_hm(value: str) -> int:
    h, m = map(int, value.split(":"))
    return h * 60 + m


def in_shift(case_time: time, shift_start: str, shift_end: str) -> bool:
    case_minutes = case_time.hour * 60 + case_time.minute
    return parse_hm(shift_start) <= case_minutes <= parse_hm(shift_end)


conn = sqlite3.connect(DB_PATH)
conn.execute("PRAGMA foreign_keys = ON")
conn.executescript("""
CREATE TABLE emergencies (
    emergency_id INTEGER PRIMARY KEY,
    emergency_name TEXT NOT NULL UNIQUE,
    specialty TEXT NOT NULL,
    base_duration_minutes INTEGER NOT NULL
);

CREATE TABLE doctors (
    doctor_id INTEGER PRIMARY KEY,
    doctor_name TEXT NOT NULL UNIQUE,
    shift_start TEXT NOT NULL,
    shift_end TEXT NOT NULL,
    specialty TEXT NOT NULL
);

CREATE TABLE doctor_emergency_coverage (
    doctor_id INTEGER NOT NULL,
    emergency_id INTEGER NOT NULL,
    PRIMARY KEY (doctor_id, emergency_id),
    FOREIGN KEY (doctor_id) REFERENCES doctors(doctor_id),
    FOREIGN KEY (emergency_id) REFERENCES emergencies(emergency_id)
);

CREATE TABLE rooms (
    room_id INTEGER PRIMARY KEY,
    room_name TEXT NOT NULL UNIQUE,
    room_type TEXT NOT NULL
);

CREATE TABLE room_emergency_compatibility (
    room_id INTEGER NOT NULL,
    emergency_id INTEGER NOT NULL,
    PRIMARY KEY (room_id, emergency_id),
    FOREIGN KEY (room_id) REFERENCES rooms(room_id),
    FOREIGN KEY (emergency_id) REFERENCES emergencies(emergency_id)
);

CREATE TABLE historical_cases (
    case_id INTEGER PRIMARY KEY,
    case_date TEXT NOT NULL,
    case_time TEXT NOT NULL,
    patient_name TEXT NOT NULL,
    doctor_id INTEGER NOT NULL,
    emergency_id INTEGER NOT NULL,
    room_id INTEGER,
    duration_minutes INTEGER NOT NULL,
    wait_minutes INTEGER NOT NULL,
    FOREIGN KEY (doctor_id) REFERENCES doctors(doctor_id),
    FOREIGN KEY (emergency_id) REFERENCES emergencies(emergency_id),
    FOREIGN KEY (room_id) REFERENCES rooms(room_id)
);

CREATE INDEX idx_historical_cases_date ON historical_cases(case_date);
CREATE INDEX idx_historical_cases_doctor ON historical_cases(doctor_id);
CREATE INDEX idx_historical_cases_emergency ON historical_cases(emergency_id);
""")

for emergency_name, specialty, duration in emergencies:
    conn.execute(
        "INSERT INTO emergencies (emergency_name, specialty, base_duration_minutes) VALUES (?, ?, ?)",
        (emergency_name, specialty, duration),
    )

for doctor_name, start, end, specialty in doctors:
    conn.execute(
        "INSERT INTO doctors (doctor_name, shift_start, shift_end, specialty) VALUES (?, ?, ?, ?)",
        (doctor_name, start, end, specialty),
    )

emergency_ids = {name: i + 1 for i, (name, *_rest) in enumerate(emergencies)}
doctor_ids = {name: i + 1 for i, (name, *_rest) in enumerate(doctors)}

for doctor_name, emergency_names in coverage.items():
    doctor_id = doctor_ids[doctor_name]
    for emergency_name in emergency_names:
        emergency_id = emergency_ids[emergency_name]
        conn.execute(
            "INSERT INTO doctor_emergency_coverage (doctor_id, emergency_id) VALUES (?, ?)",
            (doctor_id, emergency_id),
        )

for room_name, room_desc in rooms:
    conn.execute(
        "INSERT INTO rooms (room_name, room_type) VALUES (?, ?)",
        (room_name, room_desc),
    )

room_rows = conn.execute("SELECT room_id, room_name FROM rooms ORDER BY room_id").fetchall()
room_lookup = {room_name: room_id for room_id, room_name in room_rows}

for room_name, emergency_names in room_compatibility.items():
    room_id = room_lookup[room_name]
    for emergency_name in emergency_names:
        emergency_id = emergency_ids[emergency_name]
        conn.execute(
            "INSERT INTO room_emergency_compatibility (room_id, emergency_id) VALUES (?, ?)",
            (room_id, emergency_id),
        )

start_date = date(2026, 1, 1)
end_date = date(2026, 6, 30)
current_date = start_date
case_count = 0

while current_date <= end_date:
    if current_date.weekday() < 5:
        for _ in range(random.randint(24, 34)):
            emergency_name, _, base_duration = random.choice(emergencies)
            emergency_id = emergency_ids[emergency_name]

            eligible_doctors = [
                doctor_name for doctor_name in coverage if emergency_name in coverage[doctor_name]
            ]
            if not eligible_doctors:
                eligible_doctors = [doctor_name for doctor_name, *_ in doctors]

            hour = random.randint(8, 17)
            minute = random.choice([0, 15, 30, 45])
            case_time = time(hour, minute)

            shift_candidates = []
            for doctor_name in eligible_doctors:
                doctor_row = next(d for d in doctors if d[0] == doctor_name)
                if in_shift(case_time, doctor_row[1], doctor_row[2]):
                    shift_candidates.append(doctor_name)

            if not shift_candidates:
                shift_candidates = eligible_doctors

            doctor_name = random.choice(shift_candidates)
            doctor_id = doctor_ids[doctor_name]

            compatible_rooms = [
                room_name for room_name in room_compatibility if emergency_name in room_compatibility[room_name]
            ]
            room_name = random.choice(compatible_rooms) if compatible_rooms else None
            room_id = room_lookup[room_name] if room_name else None

            duration = max(15, base_duration + random.randint(-10, 20))
            wait = random.randint(5, 45)
            patient_name = f"{random.choice(first_names)} {random.choice(last_names)}"

            conn.execute(
                """
                INSERT INTO historical_cases
                (case_date, case_time, patient_name, doctor_id, emergency_id, room_id, duration_minutes, wait_minutes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    current_date.strftime("%Y-%m-%d"),
                    case_time.strftime("%H:%M"),
                    patient_name,
                    doctor_id,
                    emergency_id,
                    room_id,
                    duration,
                    wait,
                ),
            )
            case_count += 1
    current_date += timedelta(days=1)

conn.commit()
print(f"Created {DB_PATH}")
print(f"Historical cases inserted: {case_count}")
print(f"Emergencies: {conn.execute('SELECT COUNT(*) FROM emergencies').fetchone()[0]}")
print(f"Doctors: {conn.execute('SELECT COUNT(*) FROM doctors').fetchone()[0]}")
print(f"Rooms: {conn.execute('SELECT COUNT(*) FROM rooms').fetchone()[0]}")
print(f"Historical rows: {conn.execute('SELECT COUNT(*) FROM historical_cases').fetchone()[0]}")
print(conn.execute("""
SELECT case_date, patient_name, doctor_id, emergency_id, duration_minutes
FROM historical_cases
ORDER BY case_id
LIMIT 5
""").fetchall())
conn.close()
