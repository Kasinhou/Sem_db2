import oracledb

import src.db as db


def list_fault_reports(reported_by=None, limit=100):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            ref = cur.callfunc(
                "package_fault_report.list_fault_reports",
                oracledb.DB_TYPE_CURSOR,
                [reported_by, limit],
            )
            try:
                return ref.fetchall()
            finally:
                ref.close()


def count_fault_reports(reported_by=None):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            return cur.callfunc("package_fault_report.count_fault_reports", int, [reported_by])


def add_fault_report(reported_by, unit_id, status, reported_at, resolved_at):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            cur.callproc(
                "package_fault_report.add_fault_report",
                [unit_id, reported_by, status, reported_at, resolved_at],
            )
            conn.commit()


def update_fault_report(fault_id, unit_id, status, reported_at, resolved_at):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            cur.callproc(
                "package_fault_report.update_fault_report",
                [fault_id, unit_id, status, reported_at, resolved_at],
            )
            conn.commit()


def delete_fault_report(fault_id):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            cur.callproc(
                "package_fault_report.delete_fault_report",
                [fault_id],
            )
            conn.commit()
