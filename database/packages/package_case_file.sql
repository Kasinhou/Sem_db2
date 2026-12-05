create or replace package package_case_file as
    function list_case_files(p_created_by number default null, p_limit number default 100) return sys_refcursor;
    function count_case_files(p_created_by number default null) return number;

    procedure add_case_file(
        p_created_by number,
        p_status varchar2,
        p_opened_at timestamp,
        p_closed_at timestamp,
        p_weather_snapshot clob
    );

    procedure update_case_file(
        p_case_id number,
        p_status varchar2,
        p_opened_at timestamp,
        p_closed_at timestamp,
        p_weather_snapshot clob
    );

    procedure delete_case_file(p_case_id number);
end package_case_file;
/

create or replace package body package_case_file as
    function list_case_files(p_created_by number default null, p_limit number default 100) return sys_refcursor is
        v_cur sys_refcursor;
    begin
        open v_cur for
            select case_id, created_by, status, opened_at, closed_at, weather_snapshot
            from case_file
            where p_created_by is null or created_by = p_created_by
            order by opened_at desc, case_id desc
            fetch first p_limit rows only;
        return v_cur;
    end list_case_files;

    -- pocet pripadov s rovnakym filtrom ako list_case_files
    function count_case_files(p_created_by number default null) return number is
        v_count number;
    begin
        select count(*)
        into v_count
        from case_file
        where p_created_by is null or created_by = p_created_by;
        return v_count;
    end count_case_files;

    procedure add_case_file(
        p_created_by number,
        p_status varchar2,
        p_opened_at timestamp,
        p_closed_at timestamp,
        p_weather_snapshot clob
    ) is
    begin
        insert into case_file (created_by, status, opened_at, closed_at, weather_snapshot)
        values (p_created_by, p_status, p_opened_at, p_closed_at, p_weather_snapshot);
    exception
        when package_errors.error_parent_missing then
            package_errors.raise_app_error(
                package_errors.c_err_parent_missing,
                'Operator ' || p_created_by || ' does not exist'
            );
        when package_errors.error_check_violated then
            package_errors.raise_app_error(
                package_errors.c_err_check_violated,
                'Status must be OPEN / ACTIVE / CLOSED / CANCELLED and closed_at '
                || 'must not precede opened_at'
            );
    end add_case_file;

    procedure update_case_file(
        p_case_id number,
        p_status varchar2,
        p_opened_at timestamp,
        p_closed_at timestamp,
        p_weather_snapshot clob
    ) is
    begin
        update case_file
        set status = p_status,
            opened_at = p_opened_at,
            closed_at = p_closed_at,
            weather_snapshot = p_weather_snapshot
        where case_id = p_case_id;

        if sql%rowcount = 0 then
            package_errors.raise_app_error(
                package_errors.c_err_not_found,
                'Case file ' || p_case_id || ' does not exist'
            );
        end if;
    exception
        when package_errors.error_check_violated then
            package_errors.raise_app_error(
                package_errors.c_err_check_violated,
                'Status must be OPEN / ACTIVE / CLOSED / CANCELLED and closed_at '
                || 'must not precede opened_at'
            );
    end update_case_file;

    procedure delete_case_file(p_case_id number) is
    begin
        delete from case_file
        where case_id = p_case_id;

        if sql%rowcount = 0 then
            package_errors.raise_app_error(
                package_errors.c_err_not_found,
                'Case file ' || p_case_id || ' does not exist'
            );
        end if;
    exception
        when package_errors.error_child_exists then
            package_errors.raise_app_error(
                package_errors.c_err_child_exists,
                'Cannot delete case file ' || p_case_id
                || ' because related records exist'
            );
    end delete_case_file;
end package_case_file;
/
