# Datova vrstva pre tabulku operator
# vsetka logika je v PL/SQL balicku package_operator (database/packages.sql)
import oracledb

import src.db as db

def list_operators():
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            ref = cur.callfunc("package_operator.list_operators", oracledb.DB_TYPE_CURSOR)
            try:
                return ref.fetchall()
            finally:
                ref.close()


def rank_operators_by_calls(rank_limit):
    if rank_limit < 1:
        raise ValueError("rank_limit must be at least 1")

    with db.get_connection() as conn:
        with conn.cursor() as cur:
            ref = cur.callfunc(
                "package_operator.rank_operators_by_calls",
                oracledb.DB_TYPE_CURSOR,
                [rank_limit],
            )
            try:
                return ref.fetchall()
            finally:
                ref.close()


def add_operator(person_id, system_group_id, username, role, active):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            cur.callproc("package_operator.add_operator",
                         [person_id, system_group_id, username, role, active])
            conn.commit()


def update_operator(person_id, system_group_id, username, role, active):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            cur.callproc("package_operator.update_operator",
                         [person_id, system_group_id, username, role, active])
            conn.commit()


def delete_operator(person_id):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            cur.callproc("package_operator.delete_operator", [person_id])
            conn.commit()


def get_operator_xml(person_id):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            xml = cur.callfunc(
                "package_operator.get_operator_xml",
                oracledb.DB_TYPE_CLOB,
                [person_id],
            )
            if xml is None:
                return None
            return xml.read()