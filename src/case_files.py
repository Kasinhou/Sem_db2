import json
import oracledb
import requests
from datetime import datetime, timedelta

import src.db as db

# forecast API ma len poslednych par mesiacov, starsie data su v archive (s oneskorenim ~5 dni)
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"
ARCHIVE_DELAY_DAYS = 5

# API vracia WMO weather_code
WEATHER_CODES = [
    ((0, 1), "CLEAR"),
    ((2, 3), "CLOUDY"),
    ((45, 48), "FOG"),
    ((51, 67), "RAIN"),
    ((71, 77), "SNOW"),  # snow je vsetko v intervale 71 az 77
    ((80, 82), "RAIN"),
    ((85, 86), "SNOW"),
    ((95, 99), "STORM"),
]

# na zaklade kodu text informaciu
def weather_condition(code):
    for (low, high), condition in WEATHER_CODES:
        if low <= code <= high:
            return condition
    return str(code)


# Zavola verejne REST API (Open-Meteo) pre GPS suradnice a casu
# vrati JSON v tvare ako generovane data {"temp_c", "condition", "wind_kmh"} alebo None pri chybe
def fetch_weather(lat, lon, at):
    day = at.date()
    url = ARCHIVE_URL if day < datetime.now().date() - timedelta(days=ARCHIVE_DELAY_DAYS) else FORECAST_URL
    params = {
        "latitude": lat,
        "longitude": lon,
        "start_date": day.isoformat(),
        "end_date": day.isoformat(),
        "hourly": "temperature_2m,weather_code,wind_speed_10m", #
        "timezone": "auto", #hodiny v miestnom case
    }
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        hourly = response.json()["hourly"]
        #vyber hodiny lebo API vracia pre cely den
        temperature = hourly["temperature_2m"][at.hour]
        code = hourly["weather_code"][at.hour]
        wind = hourly["wind_speed_10m"][at.hour]
    except (requests.exceptions.RequestException, ValueError, KeyError, IndexError, TypeError) as e:
        print(f"Chyba pri volani Weather REST API: {e}")
        return None

    if temperature is None or code is None:
        return None
    return json.dumps({
        "temp_c": temperature,
        "condition": weather_condition(code),
        "wind_kmh": wind,
    })


# position = (latitude, longitude) alebo None -> premenna typu t_gps_position pre PL/SQL
def position_var(conn, cur, position):
    position_type = conn.gettype("T_GPS_POSITION")
    var = cur.var(position_type)
    if position is not None:
        obj = position_type.newobject()
        obj.LATITUDE, obj.LONGITUDE = position
        obj.RECORDED_AT = datetime.now()
        var.setvalue(0, obj)
    return var


# t_gps_position z DB -> (latitude, longitude) alebo None
def position_tuple(obj):
    if obj is None or obj.LATITUDE is None or obj.LONGITUDE is None:
        return None
    return obj.LATITUDE, obj.LONGITUDE


def set_weather(cur, case_id, weather_json):
    weather_var = cur.var(oracledb.DB_TYPE_LONG)  # str do CLOB parametra
    weather_var.setvalue(0, weather_json)
    cur.callproc("package_case_file.set_weather", [case_id, weather_var])


def validate_weather_snapshot(weather_json):
    if not weather_json or not weather_json.strip():
        return None

    try:
        snapshot = json.loads(weather_json)
    except ValueError as exc:
        raise ValueError("Weather snapshot must be valid JSON") from exc

    if not isinstance(snapshot, dict):
        raise ValueError("Weather snapshot must be a JSON object")

    return weather_json


# created_by = None vrati vsetky pripady
# riadok: case_id, created_by, status, opened_at, closed_at, incident_location (latitude, longitude), weather_snapshot
def list_case_files(created_by=None, limit=100):
    with db.get_connection() as conn:
        # thin mod bez tohto nepozna atributy t_gps_position v REF CURSOR
        conn.gettype("T_GPS_POSITION")
        with conn.cursor() as cur:
            ref = cur.callfunc(
                "package_case_file.list_case_files",
                oracledb.DB_TYPE_CURSOR,
                [created_by, limit],
            )
            try:
                rows = ref.fetchall()
                return [
                    tuple(
                        value.read() if isinstance(value, oracledb.LOB) else position_tuple(value) if isinstance(value,
                                                                                                                 oracledb.DbObject) else value
                        for value in row
                    )
                    for row in rows
                ]
            finally:
                ref.close()


def count_case_files(created_by=None):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            return cur.callfunc("package_case_file.count_case_files", int, [created_by])


# Vytvori pripad s volitelnou polohou incident_location = (latitude, longitude)
# k pripadu stiahne pocasie podla GPS a opened_at
# vrati None ak pripad nema polohu, True ak sa pocasie stiahlo, False ak API zlyhalo
def add_case_file(created_by, status, opened_at, closed_at=None, incident_location=None, weather_snapshot=None):
    weather_json = validate_weather_snapshot(weather_snapshot)
    if weather_json is None and incident_location is not None:
        weather_json = fetch_weather(*incident_location, opened_at)

    with db.get_connection() as conn:
        with conn.cursor() as cur:
            weather_var = cur.var(oracledb.DB_TYPE_LONG)  # str do CLOB parametra
            weather_var.setvalue(0, weather_json)
            cur.callproc(
                "package_case_file.add_case_file",
                [created_by, status, opened_at, closed_at, position_var(conn, cur, incident_location), weather_var],
            )
            conn.commit()

    if weather_snapshot is not None and weather_json is not None:
        return True
    if incident_location is None:
        return None
    return weather_json is not None


# Ak sa zmenila poloha alebo opened_at, stiahne pocasie pre nove miesto a cas
# vrati None ak pocasie netreba menit, True ak sa zmenilo, False ak API zlyhalo (ostane stare)
def update_case_file(
    case_id,
    status,
    opened_at,
    closed_at,
    incident_location,
    weather_snapshot=None,
    weather_snapshot_changed=False,
):
    if weather_snapshot_changed:
        weather_snapshot = validate_weather_snapshot(weather_snapshot)

    with db.get_connection() as conn:
        with conn.cursor() as cur:
            weather_changed = cur.callfunc(
                "package_case_file.update_case_file",
                int,
                [case_id, status, opened_at, closed_at, position_var(conn, cur, incident_location)],
            )

            result = None
            if weather_snapshot_changed:
                set_weather(cur, case_id, weather_snapshot)
                result = True
            elif weather_changed:
                if incident_location is None:
                    # bez polohy nie je pocasie zname
                    set_weather(cur, case_id, None)
                    result = True
                else:
                    weather_json = fetch_weather(*incident_location, opened_at)
                    result = weather_json is not None
                    # pri chybe API sa stare pocasie vymaze, patrilo k inemu miestu / casu
                    set_weather(cur, case_id, weather_json)

            conn.commit()
            #UI ZISTUJE ci API zlyhalo
            return result


def delete_case_file(case_id):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            cur.callproc("package_case_file.delete_case_file", [case_id])
            conn.commit()


# vrati JSON s pocasim ako text, alebo None
def get_weather(case_id):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            weather = cur.callfunc("package_case_file.get_weather", oracledb.DB_TYPE_CLOB, [case_id])
            return weather.read() if weather is not None else None
