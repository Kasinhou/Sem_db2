# Datova vrstva pre tabulku contact
# vsetka logika je v PL/SQL balicku package_contact
import oracledb

import src.db as db


# (person_id, "cislo1, cislo2") - cisla spaja uz PL/SQL
def list_contacts(limit=100):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            ref = cur.callfunc("package_contact.list_contacts", oracledb.DB_TYPE_CURSOR, [limit])
            try:
                return [(person_id, phones or "") for person_id, phones in ref.fetchall()]
            finally:
                ref.close()


def count_contacts():
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            return cur.callfunc("package_contact.count_contacts", int)


def add_contact(person_id, phone_number):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            cur.callproc("package_contact.add_contact", [person_id, phone_number])
            conn.commit()


def add_phone_number(person_id, phone_number):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            cur.callproc(
                "package_contact.add_phone_number",
                [person_id, phone_number]
            )
            conn.commit()


def list_phone_numbers(person_id):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            ref = cur.callfunc(
                "package_contact.list_phone_numbers",
                oracledb.DB_TYPE_CURSOR,
                [person_id]
            )
            try:
                return [row[0] for row in ref.fetchall()]
            finally:
                ref.close()


def update_phone_number(person_id, old_phone_number, new_phone_number):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            cur.callproc(
                "package_contact.update_phone_number",
                [person_id, old_phone_number, new_phone_number]
            )
            conn.commit()


def delete_phone_number(person_id, phone_number):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            cur.callproc(
                "package_contact.delete_phone_number",
                [person_id, phone_number]
            )
            conn.commit()


def delete_contact(person_id):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            cur.callproc("package_contact.delete_contact", [person_id])
            conn.commit()
