import oracledb

import src.db as db


def list_unit_types():
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            ref = cur.callfunc(
                "package_unit_type.list_unit_types",
                oracledb.DB_TYPE_CURSOR
            )
            try:
                return ref.fetchall()
            finally:
                ref.close()


def add_unit_type(code, name):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            cur.callproc("package_unit_type.add_unit_type", [code, name])
            conn.commit()


def update_unit_type(unit_type_id, code, name):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            cur.callproc(
                "package_unit_type.update_unit_type",
                [unit_type_id, code, name]
            )
            conn.commit()


def delete_unit_type(unit_type_id):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            cur.callproc(
                "package_unit_type.delete_unit_type",
                [unit_type_id]
            )
            conn.commit()
