# Datova vrstva pre tabulku personal_data
# vsetka logika je v PL/SQL balicku package_person (database/packages/package_person.sql)
import oracledb

import src.db as db


def list_persons(limit=100):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            ref = cur.callfunc("package_person.list_persons", oracledb.DB_TYPE_CURSOR, [limit])
            try:
                return ref.fetchall()
            finally:
                ref.close()


def count_persons():
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            return cur.callfunc("package_person.count_persons", int)


def add_person(rod_cislo, name, surname):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            cur.callproc("package_person.add_person", [rod_cislo, name, surname])
            conn.commit()


def update_person(person_id, rod_cislo, name, surname):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            cur.callproc("package_person.update_person", [person_id, rod_cislo, name, surname])
            conn.commit()


def delete_person(person_id):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            cur.callproc("package_person.delete_person", [person_id])
            conn.commit()

def get_person_age(person_id):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            return cur.callfunc("package_person.get_age", oracledb.DB_TYPE_NUMBER, [person_id])


def get_person_sex(person_id):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            return cur.callfunc("package_person.get_sex", oracledb.DB_TYPE_VARCHAR, [person_id])
