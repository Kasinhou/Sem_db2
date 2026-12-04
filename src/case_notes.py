import oracledb

import src.db as db


def list_case_notes(case_id):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            ref = cur.callfunc(
                "package_case_note.list_case_notes",
                oracledb.DB_TYPE_CURSOR,
                [case_id],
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


def add_case_note(case_id, operator_id, note_text, created_at):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            note = cur.var(oracledb.DB_TYPE_CLOB)
            note.setvalue(0, note_text)
            cur.callproc(
                "package_case_note.add_case_note",
                [case_id, operator_id, note, created_at],
            )
            conn.commit()


def update_case_note(note_id, note_text, created_at):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            note = cur.var(oracledb.DB_TYPE_CLOB)
            note.setvalue(0, note_text)
            cur.callproc(
                "package_case_note.update_case_note",
                [note_id, note, created_at],
            )
            conn.commit()


def delete_case_note(note_id):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            cur.callproc("package_case_note.delete_case_note", [note_id])
            conn.commit()
