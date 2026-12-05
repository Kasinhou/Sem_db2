from pathlib import Path

import oracledb

import src.db as db


def list_case_attachments(case_id):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            ref = cur.callfunc(
                "package_attachment.list_case_attachments",
                oracledb.DB_TYPE_CURSOR,
                [case_id],
            )
            try:
                return ref.fetchall()
            finally:
                ref.close()


def add_case_attachment(case_id, uploaded_by, attachment_type, file_path):
    content = Path(file_path).read_bytes()
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            blob = db.make_blob(cur, content)
            cur.callproc(
                "package_attachment.add_case_attachment",
                [case_id, uploaded_by, attachment_type, blob],
            )
            conn.commit()


def update_case_attachment(attachment_id, attachment_type, file_path=None):
    content = Path(file_path).read_bytes() if file_path else None
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            blob = db.make_blob(cur, content)
            cur.callproc(
                "package_attachment.update_case_attachment",
                [attachment_id, attachment_type, blob],
            )
            conn.commit()


def get_file(attachment_id):
    return db.call_blob_function("package_attachment.get_file", [attachment_id])


def delete_case_attachment(attachment_id):
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            cur.callproc(
                "package_attachment.delete_case_attachment",
                [attachment_id],
            )
            conn.commit()
