from datetime import datetime
import math
from pathlib import Path

import oracledb

import src.db as db


def _position_parameters(position):
    if not position:
        return None, None, None

    parts = [part.strip() for part in position.split(",")]
    if len(parts) not in (2, 3):
        raise ValueError(
            "GPS position must be 'latitude, longitude' with an optional "
            "timestamp."
        )

    try:
        latitude = float(parts[0])
        longitude = float(parts[1])
    except ValueError as exc:
        raise ValueError("GPS latitude and longitude must be numbers.") from exc

    if not math.isfinite(latitude) or not -90 <= latitude <= 90:
        raise ValueError("GPS latitude must be between -90 and 90.")
    if not math.isfinite(longitude) or not -180 <= longitude <= 180:
        raise ValueError("GPS longitude must be between -180 and 180.")

    recorded_at = None
    if len(parts) == 3 and parts[2]:
        try:
            recorded_at = datetime.fromisoformat(parts[2])
        except ValueError as exc:
            raise ValueError(
                "GPS timestamp must use YYYY-MM-DD HH:MM:SS format."
            ) from exc

    return latitude, longitude, recorded_at


def _photo_data(photo_path):
    if not photo_path:
        return None
    return Path(photo_path).read_bytes()


def list_units(system_group_id=None):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            ref = cur.callfunc(
                "package_unit.list_units",
                oracledb.DB_TYPE_CURSOR,
                [system_group_id]
            )
            try:
                units = []
                for (
                    unit_id,
                    unit_type_id,
                    system_group_id,
                    status,
                    latitude,
                    longitude,
                    recorded_at,
                    equipment,
                    photo_status
                ) in ref.fetchall():
                    if latitude is None and longitude is None:
                        position = ""
                    elif latitude is None or longitude is None:
                        raise ValueError(
                            f"Unit {unit_id} has an incomplete GPS position."
                        )
                    else:
                        position = f"{latitude}, {longitude}"
                        if recorded_at is not None:
                            if isinstance(recorded_at, datetime):
                                timestamp = recorded_at.strftime(
                                    "%Y-%m-%d %H:%M:%S"
                                )
                            else:
                                timestamp = str(recorded_at)
                            position += f", {timestamp}"

                    units.append((
                        unit_id,
                        unit_type_id,
                        system_group_id,
                        status,
                        position,
                        equipment or "",
                        photo_status
                    ))
                return units
            finally:
                ref.close()


def list_unit_fault_summary(system_group_id=None):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            ref = cur.callfunc(
                "package_unit.list_unit_fault_summary",
                oracledb.DB_TYPE_CURSOR,
                [system_group_id]
            )
            try:
                return ref.fetchall()
            finally:
                ref.close()


def _call_unit_procedure(procedure, unit_id, unit_type_id, system_group_id,
                         status, position, photo_path):
    latitude, longitude, recorded_at = _position_parameters(position)
    photo_data = _photo_data(photo_path)

    with db.get_connection() as conn:
        with conn.cursor() as cur:
            photo = db.make_blob(cur, photo_data)
            parameters = [
                unit_type_id,
                system_group_id,
                status,
                latitude,
                longitude,
                recorded_at,
                photo
            ]
            if unit_id is not None:
                parameters.insert(0, unit_id)
            cur.callproc(procedure, parameters)
            conn.commit()


def add_unit(unit_type_id, system_group_id, status, position, photo_path):
    _call_unit_procedure(
        "package_unit.add_unit",
        None,
        unit_type_id,
        system_group_id,
        status,
        position,
        photo_path
    )


def update_unit(unit_id, unit_type_id, system_group_id, status,
                position, photo_path):
    _call_unit_procedure(
        "package_unit.update_unit",
        unit_id,
        unit_type_id,
        system_group_id,
        status,
        position,
        photo_path
    )


# obsah fotky ako bytes, None ak jednotka fotku nema
def get_photo(unit_id):
    return db.call_blob_function("package_unit.get_photo", [unit_id])


def list_equipment(unit_id):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            ref = cur.callfunc(
                "package_unit.list_equipment",
                oracledb.DB_TYPE_CURSOR,
                [unit_id]
            )
            try:
                return [row[0] for row in ref.fetchall()]
            finally:
                ref.close()


def add_equipment(unit_id, equipment_item):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            cur.callproc(
                "package_unit.add_equipment",
                [unit_id, equipment_item]
            )
            conn.commit()


def update_equipment(unit_id, old_item, new_item):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            cur.callproc(
                "package_unit.update_equipment",
                [unit_id, old_item, new_item]
            )
            conn.commit()


def delete_equipment(unit_id, equipment_item):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            cur.callproc(
                "package_unit.delete_equipment",
                [unit_id, equipment_item]
            )
            conn.commit()


def delete_unit(unit_id):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            cur.callproc("package_unit.delete_unit", [unit_id])
            conn.commit()
