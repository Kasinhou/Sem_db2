import oracledb

import src.db as db


def list_assignments(case_id):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            ref = cur.callfunc(
                "package_case_unit_assignment.list_assignments",
                oracledb.DB_TYPE_CURSOR,
                [case_id],
            )
            try:
                return ref.fetchall()
            finally:
                ref.close()


def add_assignment(case_id, unit_id, dispatched_at, arrived_at):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            cur.callproc(
                "package_case_unit_assignment.add_assignment",
                [case_id, unit_id, dispatched_at, arrived_at],
            )
            conn.commit()


def update_assignment(
    case_id, old_unit_id, new_unit_id, dispatched_at, arrived_at
):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            cur.callproc(
                "package_case_unit_assignment.update_assignment",
                [case_id, old_unit_id, new_unit_id, dispatched_at, arrived_at],
            )
            conn.commit()


def delete_assignment(case_id, unit_id):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            cur.callproc(
                "package_case_unit_assignment.delete_assignment",
                [case_id, unit_id],
            )
            conn.commit()
