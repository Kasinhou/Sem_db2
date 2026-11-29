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

def add_operator(system_group_id, rod_cislo, username, role, active):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            cur.callproc("package_operator.add_operator",
                         [system_group_id, rod_cislo, username, role, active])
            conn.commit()


def update_operator(operator_id, system_group_id, rod_cislo, username, role, active):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            cur.callproc("package_operator.update_operator",
                         [operator_id, system_group_id, rod_cislo, username, role, active])
            conn.commit()


def delete_operator(operator_id):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            cur.callproc("package_operator.delete_operator", [operator_id])
            conn.commit()


def get_operator_xml(operator_id):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            xml = cur.callfunc(
                "package_operator.get_operator_xml",
                oracledb.DB_TYPE_CLOB,
                [operator_id],
            )
            if xml is None:
                return None
            try:
                return xml.read()
            finally:
                xml.close()