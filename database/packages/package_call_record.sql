
create or replace package package_call_record as
    function  list_calls(p_operator_id number default null, p_limit number default 100) return sys_refcursor;
    function  count_calls(p_operator_id number default null) return number;
    procedure add_call(p_contact_id number, p_unit_id number, p_operator_id number, p_case_id number,
                       p_call_datetime timestamp, p_duration_seconds number, p_status varchar2);
    procedure update_call(p_call_id number, p_contact_id number, p_unit_id number, p_operator_id number,
                          p_case_id number, p_call_datetime timestamp, p_duration_seconds number,
                          p_status varchar2);
    procedure delete_call(p_call_id number);
end package_call_record;
/

create or replace package body package_call_record as


--  function list_calls
    -- all calls, or only calls of given operator, newest p_limit rows
    function list_calls(p_operator_id number default null, p_limit number default 100) return sys_refcursor is
        v_cur sys_refcursor;
    begin
        open v_cur for
            select call_id, contact_id, unit_id, operator_id, case_id,
                   call_datetime, duration_seconds, status
            from call_record
            where p_operator_id is null or operator_id = p_operator_id
            order by call_datetime desc
            fetch first p_limit rows only;
        return v_cur;
    end list_calls;


--  function count_calls
    -- number of calls with the same filter as list_calls
    function count_calls(p_operator_id number default null) return number is
        v_count number;
    begin
        select count(*)
        into v_count
        from call_record
        where p_operator_id is null or operator_id = p_operator_id;
        return v_count;
    end count_calls;


--  procedure add_call
    procedure add_call(p_contact_id number, p_unit_id number, p_operator_id number, p_case_id number,
                       p_call_datetime timestamp, p_duration_seconds number, p_status varchar2) is
    begin
        insert into call_record (contact_id, unit_id, operator_id, case_id,
                                 call_datetime, duration_seconds, status)
        values (p_contact_id, p_unit_id, p_operator_id, p_case_id,
                p_call_datetime, p_duration_seconds, p_status);
    exception
        -- contact, unit, operator or case does not exist
        when package_errors.error_parent_missing then
            package_errors.raise_app_error(
                    package_errors.c_err_parent_missing,
                    'Contact, unit, operator or case does not exist'
            );
        -- invalid source, duration or status
        when package_errors.error_check_violated then
            package_errors.raise_app_error(
                    package_errors.c_err_check_violated,
                    'Call must have either contact_id or unit_id, duration >= 0 '
                    || 'and status COMPLETED / MISSED / TRANSFERRED / DROPPED'
            );
    end add_call;


--  procedure update_call
    procedure update_call(p_call_id number, p_contact_id number, p_unit_id number, p_operator_id number,
                          p_case_id number, p_call_datetime timestamp, p_duration_seconds number,
                          p_status varchar2) is
    begin
        update call_record
        set contact_id = p_contact_id,
            unit_id = p_unit_id,
            operator_id = p_operator_id,
            case_id = p_case_id,
            call_datetime = p_call_datetime,
            duration_seconds = p_duration_seconds,
            status = p_status
        where call_id = p_call_id;

        if sql%rowcount = 0 then
            package_errors.raise_app_error(
                    package_errors.c_err_not_found,
                    'Call ' || p_call_id || ' does not exist'
            );
        end if;
    exception
        -- contact, unit, operator or case does not exist
        when package_errors.error_parent_missing then
            package_errors.raise_app_error(
                    package_errors.c_err_parent_missing,
                    'Contact, unit, operator or case does not exist'
            );
        -- invalid source, duration or status
        when package_errors.error_check_violated then
            package_errors.raise_app_error(
                    package_errors.c_err_check_violated,
                    'Call must have either contact_id or unit_id, duration >= 0 '
                    || 'and status COMPLETED / MISSED / TRANSFERRED / DROPPED'
            );
    end update_call;


--  procedure delete_call
    procedure delete_call(p_call_id number) is
    begin
        delete from call_record
        where call_id = p_call_id;

        if sql%rowcount = 0 then
            package_errors.raise_app_error(
                    package_errors.c_err_not_found,
                    'Call ' || p_call_id || ' does not exist'
            );
        end if;
    end delete_call;

end package_call_record;
/
