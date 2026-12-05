create or replace package package_fault_report as
    function list_fault_reports(p_reported_by number default null, p_limit number default 100) return sys_refcursor;
    function count_fault_reports(p_reported_by number default null) return number;

    procedure add_fault_report(
        p_unit_id number,
        p_reported_by number,
        p_status varchar2,
        p_reported_at timestamp,
        p_resolved_at timestamp
    );

    procedure update_fault_report(
        p_fault_id number,
        p_unit_id number,
        p_status varchar2,
        p_reported_at timestamp,
        p_resolved_at timestamp
    );

    procedure delete_fault_report(p_fault_id number);
end package_fault_report;
/

create or replace package body package_fault_report as
    function list_fault_reports(p_reported_by number default null, p_limit number default 100) return sys_refcursor is
        v_cur sys_refcursor;
    begin
        open v_cur for
            select fault_id, unit_id, reported_by, status, reported_at, resolved_at
            from fault_report
            where p_reported_by is null or reported_by = p_reported_by
            order by reported_at desc, fault_id desc
            fetch first p_limit rows only;
        return v_cur;
    end list_fault_reports;

    -- pocet poruch s rovnakym filtrom ako list_fault_reports
    function count_fault_reports(p_reported_by number default null) return number is
        v_count number;
    begin
        select count(*)
        into v_count
        from fault_report
        where p_reported_by is null or reported_by = p_reported_by;
        return v_count;
    end count_fault_reports;

    procedure add_fault_report(
        p_unit_id number,
        p_reported_by number,
        p_status varchar2,
        p_reported_at timestamp,
        p_resolved_at timestamp
    ) is
    begin
        insert into fault_report (unit_id, reported_by, status, reported_at, resolved_at)
        values (p_unit_id, p_reported_by, p_status, p_reported_at, p_resolved_at);
    exception
        when package_errors.error_parent_missing then
            package_errors.raise_app_error(
                package_errors.c_err_parent_missing,
                'Unit ' || p_unit_id || ' or operator ' || p_reported_by || ' does not exist'
            );
        when package_errors.error_check_violated then
            package_errors.raise_app_error(
                package_errors.c_err_check_violated,
                'Status must be OPEN / IN_PROGRESS / RESOLVED and resolved_at '
                || 'must not precede reported_at'
            );
    end add_fault_report;

    procedure update_fault_report(
        p_fault_id number,
        p_unit_id number,
        p_status varchar2,
        p_reported_at timestamp,
        p_resolved_at timestamp
    ) is
    begin
        update fault_report
        set unit_id = p_unit_id,
            status = p_status,
            reported_at = p_reported_at,
            resolved_at = p_resolved_at
        where fault_id = p_fault_id;

        if sql%rowcount = 0 then
            package_errors.raise_app_error(
                package_errors.c_err_not_found,
                'Fault report ' || p_fault_id || ' does not exist'
            );
        end if;
    exception
        when package_errors.error_parent_missing then
            package_errors.raise_app_error(
                package_errors.c_err_parent_missing,
                'Unit ' || p_unit_id || ' does not exist'
            );
        when package_errors.error_check_violated then
            package_errors.raise_app_error(
                package_errors.c_err_check_violated,
                'Status must be OPEN / IN_PROGRESS / RESOLVED and resolved_at '
                || 'must not precede reported_at'
            );
    end update_fault_report;

    procedure delete_fault_report(p_fault_id number) is
    begin
        delete from fault_report
        where fault_id = p_fault_id;

        if sql%rowcount = 0 then
            package_errors.raise_app_error(
                package_errors.c_err_not_found,
                'Fault report ' || p_fault_id || ' does not exist'
            );
        end if;
    end delete_fault_report;
end package_fault_report;
/
