import oracledb

import src.db as db


def list_case_files(created_by=None, limit=100):
    with db.get_connection() as conn:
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
                        value.read() if isinstance(value, oracledb.LOB) else value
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


def add_case_file(created_by, status, opened_at, closed_at, weather_snapshot):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            cur.callproc(
                "package_case_file.add_case_file",
                [created_by, status, opened_at, closed_at, weather_snapshot],
            )
            conn.commit()


def update_case_file(case_id, status, opened_at, closed_at, weather_snapshot):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            cur.callproc(
                "package_case_file.update_case_file",
                [case_id, status, opened_at, closed_at, weather_snapshot],
            )
            conn.commit()


def delete_case_file(case_id):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            cur.callproc("package_case_file.delete_case_file", [case_id])
            conn.commit()
