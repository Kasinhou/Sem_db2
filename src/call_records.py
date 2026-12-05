# Datova vrstva pre tabulku call_record
# vsetka logika je v PL/SQL balicku package_call_record (database/packages/package_call_record.sql)
import oracledb

import src.db as db


# operator_id = None vrati vsetky hovory, najviac limit najnovsich
def list_calls(operator_id=None, limit=100):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            ref = cur.callfunc("package_call_record.list_calls", oracledb.DB_TYPE_CURSOR, [operator_id, limit])
            try:
                return ref.fetchall()
            finally:
                ref.close()


def count_calls(operator_id=None):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            return cur.callfunc("package_call_record.count_calls", int, [operator_id])


def add_call(contact_id, unit_id, operator_id, case_id, call_datetime, duration_seconds, status):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            cur.callproc("package_call_record.add_call",
                         [contact_id, unit_id, operator_id, case_id, call_datetime, duration_seconds, status])
            conn.commit()


def update_call(call_id, contact_id, unit_id, operator_id, case_id, call_datetime, duration_seconds, status):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            cur.callproc("package_call_record.update_call",
                         [call_id, contact_id, unit_id, operator_id, case_id,
                          call_datetime, duration_seconds, status])
            conn.commit()


def delete_call(call_id):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            cur.callproc("package_call_record.delete_call", [call_id])
            conn.commit()
