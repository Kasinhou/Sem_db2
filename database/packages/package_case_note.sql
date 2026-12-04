create or replace package package_case_note as
    function list_case_notes(p_case_id number) return sys_refcursor;

    procedure add_case_note(
        p_case_id number,
        p_operator_id number,
        p_note_text clob,
        p_created_at timestamp
    );

    procedure update_case_note(
        p_note_id number,
        p_note_text clob,
        p_created_at timestamp
    );

    procedure delete_case_note(p_note_id number);
end package_case_note;
/

create or replace package body package_case_note as
    function list_case_notes(p_case_id number) return sys_refcursor is
        v_cur sys_refcursor;
    begin
        open v_cur for
            select note_id, case_id, operator_id, note_text, created_at
            from case_note
            where case_id = p_case_id
            order by created_at desc, note_id desc;
        return v_cur;
    end list_case_notes;

    procedure add_case_note(
        p_case_id number,
        p_operator_id number,
        p_note_text clob,
        p_created_at timestamp
    ) is
    begin
        insert into case_note (case_id, operator_id, note_text, created_at)
        values (p_case_id, p_operator_id, p_note_text, p_created_at);
    exception
        when package_errors.error_parent_missing then
            package_errors.raise_app_error(
                package_errors.c_err_parent_missing,
                'Case ' || p_case_id || ' or operator ' || p_operator_id || ' does not exist'
            );
    end add_case_note;

    procedure update_case_note(
        p_note_id number,
        p_note_text clob,
        p_created_at timestamp
    ) is
    begin
        update case_note
        set note_text = p_note_text,
            created_at = p_created_at
        where note_id = p_note_id;

        if sql%rowcount = 0 then
            package_errors.raise_app_error(
                package_errors.c_err_not_found,
                'Case note ' || p_note_id || ' does not exist'
            );
        end if;
    end update_case_note;

    procedure delete_case_note(p_note_id number) is
    begin
        delete from case_note
        where note_id = p_note_id;

        if sql%rowcount = 0 then
            package_errors.raise_app_error(
                package_errors.c_err_not_found,
                'Case note ' || p_note_id || ' does not exist'
            );
        end if;
    end delete_case_note;
end package_case_note;
/
