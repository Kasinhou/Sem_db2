import oracledb

import src.db as db


def list_groups():
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            ref = cur.callfunc(
                "package_system_group.list_groups",
                oracledb.DB_TYPE_CURSOR
            )
            try:
                return ref.fetchall()
            finally:
                ref.close()


def add_group(parent_group_id, name, region):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            cur.callproc(
                "package_system_group.add_group",
                [parent_group_id, name, region]
            )
            conn.commit()


def update_group(system_group_id, parent_group_id, name, region):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            cur.callproc(
                "package_system_group.update_group",
                [system_group_id, parent_group_id, name, region]
            )
            conn.commit()


def delete_group(system_group_id):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            cur.callproc(
                "package_system_group.delete_group",
                [system_group_id]
            )
            conn.commit()
