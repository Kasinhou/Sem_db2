# Generator testovacich dat
#
#   python database/generator/generate_data.py zmaze data v tabulkach a nahra nove
#   python database/generator/generate_data.py --dry-run len vygeneruje a vypise pocty

import argparse
import json
import random
import sys
import unicodedata
from datetime import datetime, timedelta
from pathlib import Path

from faker import Faker

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

# pocty riadkov - podla potreby upravit
N_OPERATORS = 150
N_CONTACTS = 2850
N_UNITS = 300
N_CASES = 30000
N_CALLS = 105000
N_CASE_NOTES = 40000
N_FAULT_REPORTS = 3000

SEED = 42
DATE_FROM = datetime(2025, 1, 1)
DATE_TO = datetime(2026, 11, 30)
BATCH_SIZE = 5000

UNIT_TYPES = [
    ("AMB", "Ambulancia"),
    ("FIRE", "Hasicske vozidlo"),
    ("POLICE", "Policajne vozidlo"),
    ("RESCUE", "Horska zachranna sluzba"),
    ("AIR", "Vrtulnik"),
]

REGIONS = ["Bratislavsky", "Trnavsky", "Trenciansky", "Nitriansky",
           "Zilinsky", "Banskobystricky", "Presovsky", "Kosicky"]

EQUIPMENT = ["Defibrilator", "Nosidla", "Kyslik", "Hasiaci pristroj", "Lekarnicka",
             "Hydraulicke noznice", "Lano", "Vysielacka", "Termokamera", "Dychaci pristroj"]

NOTE_TEXTS = ["Jednotka na mieste.", "Pacient transportovany do nemocnice.",
              "Pozar lokalizovany.", "Volajuci nezastihnuty, opakovany pokus.",
              "Na miesto vyslana dalsia jednotka.", "Zasah ukonceny bez zranenych.",
              "Policia uzavrela cestu.", "Situacia pod kontrolou."]

WEATHER = ["CLEAR", "CLOUDY", "RAIN", "SNOW", "FOG", "STORM"]

fake = Faker("sk_SK")
fake.seed_instance(SEED)
random.seed(SEED)


def ascii_text(text):
    # bez diakritiky, aby sa mena zmestili do varchar2 (bajtova dlzka)
    return unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()


def random_date(start=DATE_FROM, end=DATE_TO):
    return start + timedelta(seconds=random.randint(0, int((end - start).total_seconds())))


def random_gps():
    # priblizne uzemie Slovenska
    return round(random.uniform(47.8, 49.5), 6), round(random.uniform(17.0, 22.5), 6)


def make_rod_cislo(female, used):
    # format YYMMDD/XXXX, cele cislo delitelne 11, zeny maju k mesiacu +50
    birth = fake.date_of_birth(minimum_age=18, maximum_age=70)
    month = birth.month + (50 if female else 0)
    while True:
        number = int(f"{birth.year % 100:02d}{month:02d}{birth.day:02d}{random.randint(0, 9999):04d}")
        number -= number % 11
        text = f"{number:010d}"
        rod_cislo = f"{text[:6]}/{text[6:]}"
        if text[:6] == f"{birth.year % 100:02d}{month:02d}{birth.day:02d}" and rod_cislo not in used:
            used.add(rod_cislo)
            return rod_cislo


def generate():
    data = {}

    data["unit_type"] = [(i, code, name) for i, (code, name) in enumerate(UNIT_TYPES, start=1)]

    # 1 = koren, 2..9 = kraje
    groups = [(1, None, "Zachranny system SR", "Slovensko")]
    groups += [(i, 1, f"Krajske stredisko {region}", region) for i, region in enumerate(REGIONS, start=2)]
    data["system_group"] = groups
    group_ids = [g[0] for g in groups]

    persons, used_rc = [], set()
    for person_id in range(1, N_OPERATORS + N_CONTACTS + 1):
        female = random.random() < 0.5
        name = fake.first_name_female() if female else fake.first_name_male()
        surname = fake.last_name_female() if female else fake.last_name_male()
        persons.append((person_id, make_rod_cislo(female, used_rc), ascii_text(name)[:20], ascii_text(surname)[:30]))
    data["personal_data"] = persons

    operators = []
    for person_id, _, name, surname in persons[:N_OPERATORS]:
        username = f"{name[0]}{surname}{person_id}".lower()[:30]
        role = random.choices(["DISPATCHER", "SUPERVISOR", "ADMIN"], [80, 15, 5])[0]
        active = "Y" if random.random() < 0.9 else "N"
        operators.append((person_id, random.choice(group_ids), username, role, active))
    data["operator"] = operators
    operator_ids = [o[0] for o in operators]

    contacts = []
    for person_id, *_ in persons[N_OPERATORS:]:
        phones = [fake.numerify("09## ### ###") for _ in range(random.randint(1, 3))]
        contacts.append((person_id, phones))
    data["contact"] = contacts
    contact_ids = [c[0] for c in contacts]

    units = []
    for unit_id in range(1, N_UNITS + 1):
        lat, lon = random_gps()
        status = random.choices(["AVAILABLE", "DISPATCHED", "MAINTENANCE", "OUT_OF_SERVICE"], [70, 15, 10, 5])[0]
        equipment = random.sample(EQUIPMENT, random.randint(2, 5))
        units.append((unit_id, random.randint(1, len(UNIT_TYPES)), random.choice(group_ids), status,
                      lat, lon, random_date(), equipment))
    data["unit"] = units
    unit_ids = [u[0] for u in units]

    cases, assignments = [], []
    for case_id in range(1, N_CASES + 1):
        opened_at = random_date()
        status = random.choices(["CLOSED", "CANCELLED", "ACTIVE", "OPEN"], [85, 5, 5, 5])[0]
        closed_at = None
        if status == "CLOSED":
            closed_at = opened_at + timedelta(minutes=random.randint(20, 300))
        elif status == "CANCELLED":
            closed_at = opened_at + timedelta(minutes=random.randint(1, 15))
        weather = {"temp_c": random.randint(-15, 35), "condition": random.choice(WEATHER),
                   "wind_kmh": random.randint(0, 80)}
        lat, lon = random_gps()
        cases.append((case_id, random.choice(operator_ids), status, opened_at, closed_at,
                      json.dumps(weather), lat, lon, opened_at))

        # k otvorenemu pripadu este nie je vyslana jednotka
        if status == "OPEN":
            continue
        for unit_id in random.sample(unit_ids, random.randint(1, 3)):
            dispatched_at = opened_at + timedelta(minutes=random.randint(1, 10))
            arrived_at = dispatched_at + timedelta(minutes=random.randint(5, 40))
            if status == "CANCELLED":
                arrived_at = None
            assignments.append((case_id, unit_id, dispatched_at, arrived_at))
    data["case_file"] = cases
    data["case_unit_assignment"] = assignments

    calls = []
    for call_id in range(1, N_CALLS + 1):
        # hovor je bud od kontaktu, alebo od jednotky (nikdy oboje)
        contact_id, unit_id = None, None
        if random.random() < 0.85:
            contact_id = random.choice(contact_ids)
        else:
            unit_id = random.choice(unit_ids)
        case = random.choice(cases) if random.random() < 0.7 else None
        case_id = case[0] if case else None
        call_datetime = case[3] + timedelta(minutes=random.randint(0, 60)) if case else random_date()
        status = random.choices(["COMPLETED", "MISSED", "TRANSFERRED", "DROPPED"], [80, 10, 5, 5])[0]
        duration = 0 if status == "MISSED" else random.randint(10, 600)
        calls.append((call_id, contact_id, unit_id, random.choice(operator_ids), case_id,
                      call_datetime, duration, status))
    data["call_record"] = calls

    notes = []
    for note_id in range(1, N_CASE_NOTES + 1):
        case = random.choice(cases)
        created_at = case[3] + timedelta(minutes=random.randint(1, 120))
        notes.append((note_id, case[0], random.choice(operator_ids), random.choice(NOTE_TEXTS), created_at))
    data["case_note"] = notes

    faults = []
    for fault_id in range(1, N_FAULT_REPORTS + 1):
        reported_at = random_date()
        status = random.choices(["RESOLVED", "IN_PROGRESS", "OPEN"], [85, 10, 5])[0]
        resolved_at = reported_at + timedelta(hours=random.randint(1, 72)) if status == "RESOLVED" else None
        faults.append((fault_id, random.choice(unit_ids), random.choice(operator_ids), status,
                       reported_at, resolved_at))
    data["fault_report"] = faults

    return data


def load_to_db(data):
    import oracledb
    import src.db as db

    N, TS, CLOB = oracledb.DB_TYPE_NUMBER, oracledb.DB_TYPE_TIMESTAMP, oracledb.DB_TYPE_LONG

    with db.get_connection() as conn:
        cur = conn.cursor()

        def insert(table, sql, rows, sizes):
            for i in range(0, len(rows), BATCH_SIZE):
                cur.setinputsizes(*sizes)
                cur.executemany(sql, rows[i:i + BATCH_SIZE])
            print(f"  {table:<22} {len(rows):>8}")

        print("Mazanie existujucich dat...")
        cur.execute("update system_group set parent_group_id = null")
        for table in ["attachment", "case_note", "call_record", "case_unit_assignment", "fault_report",
                      "case_file", "unit", "operator", "contact", "personal_data", "system_group", "unit_type"]:
            cur.execute(f"delete from {table}")

        # kolekcie sa posielaju ako oracle objekty
        phone_type = conn.gettype("T_PHONE_TAB")
        equipment_type = conn.gettype("T_EQUIPMENT_TAB")

        def collection(obj_type, values):
            obj = obj_type.newobject()
            obj.extend(values)
            return obj

        print("Vkladanie dat...")
        insert("unit_type", "insert into unit_type (unit_type_id, code, name) values (:1, :2, :3)",
               data["unit_type"], [N, 20, 50])
        insert("system_group",
               "insert into system_group (system_group_id, parent_group_id, name, region) values (:1, :2, :3, :4)",
               data["system_group"], [N, N, 100, 100])
        insert("personal_data", "insert into personal_data (person_id, rod_cislo, name, surname) values (:1, :2, :3, :4)",
               data["personal_data"], [N, 11, 20, 30])
        insert("operator",
               "insert into operator (person_id, system_group_id, username, role, active) values (:1, :2, :3, :4, :5)",
               data["operator"], [N, N, 30, 20, 1])
        insert("contact", "insert into contact (person_id, phone_numbers) values (:1, :2)",
               [(pid, collection(phone_type, phones)) for pid, phones in data["contact"]], [N, phone_type])
        insert("unit",
               "insert into unit (unit_id, unit_type_id, system_group_id, status, last_position, equipment) "
               "values (:1, :2, :3, :4, t_gps_position(:5, :6, :7), :8)",
               [u[:7] + (collection(equipment_type, u[7]),) for u in data["unit"]],
               [N, N, N, 20, N, N, TS, equipment_type])
        insert("case_file",
               "insert into case_file (case_id, created_by, status, opened_at, closed_at, weather_snapshot, "
               "incident_location) values (:1, :2, :3, :4, :5, :6, t_gps_position(:7, :8, :9))",
               data["case_file"], [N, N, 20, TS, TS, CLOB, N, N, TS])
        insert("case_unit_assignment",
               "insert into case_unit_assignment (case_id, unit_id, dispatched_at, arrived_at) values (:1, :2, :3, :4)",
               data["case_unit_assignment"], [N, N, TS, TS])
        insert("call_record",
               "insert into call_record (call_id, contact_id, unit_id, operator_id, case_id, call_datetime, "
               "duration_seconds, status) values (:1, :2, :3, :4, :5, :6, :7, :8)",
               data["call_record"], [N, N, N, N, N, TS, N, 20])
        insert("case_note",
               "insert into case_note (note_id, case_id, operator_id, note_text, created_at) values (:1, :2, :3, :4, :5)",
               data["case_note"], [N, N, N, CLOB, TS])
        insert("fault_report",
               "insert into fault_report (fault_id, unit_id, reported_by, status, reported_at, resolved_at) "
               "values (:1, :2, :3, :4, :5, :6)",
               data["fault_report"], [N, N, N, 20, TS, TS])
        conn.commit()

        # sekvencie za najvyssie ID, aby GUI mohlo pridavat dalsie zaznamy
        for sequence, table, key in [("seq_person", "personal_data", "person_id"),
                                     ("seq_unit_type", "unit_type", "unit_type_id"),
                                     ("seq_system_group", "system_group", "system_group_id"),
                                     ("seq_unit", "unit", "unit_id"),
                                     ("seq_case_file", "case_file", "case_id"),
                                     ("seq_fault_report", "fault_report", "fault_id"),
                                     ("seq_call_record", "call_record", "call_id"),
                                     ("seq_attachment", "attachment", "attachment_id"),
                                     ("seq_case_note", "case_note", "note_id")]:
            cur.execute(f"select nvl(max({key}), 0) + 1 from {table}")
            cur.execute(f"alter sequence {sequence} restart start with {cur.fetchone()[0]}")
        print("Sekvencie posunute.")


def main():
    parser = argparse.ArgumentParser(description="Generator testovacich dat")
    parser.add_argument("--dry-run", action="store_true", help="nezapisovat do DB")
    args = parser.parse_args()

    data = generate()
    for table, rows in data.items():
        print(f"  {table:<22} {len(rows):>8}")

    if args.dry_run:
        print("Dry run, bez zapisu.")
        return
    load_to_db(data)
    print("Hotovo.")


if __name__ == "__main__":
    main()
