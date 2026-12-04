create or replace package package_case_unit_assignment as
    function list_assignments(p_case_id number) return sys_refcursor;

    procedure add_assignment(
        p_case_id number,
        p_unit_id number,
        p_dispatched_at timestamp,
        p_arrived_at timestamp
    );

    procedure update_assignment(
        p_case_id number,
        p_old_unit_id number,
        p_new_unit_id number,
        p_dispatched_at timestamp,
        p_arrived_at timestamp
    );

    procedure delete_assignment(p_case_id number, p_unit_id number);
end package_case_unit_assignment;
/

create or replace package body package_case_unit_assignment as
    function list_assignments(p_case_id number) return sys_refcursor is
        v_cur sys_refcursor;
    begin
        open v_cur for
            select case_id, unit_id, dispatched_at, arrived_at
            from case_unit_assignment
            where case_id = p_case_id
            order by unit_id;
        return v_cur;
    end list_assignments;

    procedure add_assignment(
        p_case_id number,
        p_unit_id number,
        p_dispatched_at timestamp,
        p_arrived_at timestamp
    ) is
    begin
        insert into case_unit_assignment (case_id, unit_id, dispatched_at, arrived_at)
        values (p_case_id, p_unit_id, p_dispatched_at, p_arrived_at);
    exception
        when dup_val_on_index then
            package_errors.raise_app_error(
                package_errors.c_err_duplicate_value,
                'Unit ' || p_unit_id || ' is already assigned to case ' || p_case_id
            );
        when package_errors.error_parent_missing then
            package_errors.raise_app_error(
                package_errors.c_err_parent_missing,
                'Case ' || p_case_id || ' or unit ' || p_unit_id || ' does not exist'
            );
        when package_errors.error_check_violated then
            package_errors.raise_app_error(
                package_errors.c_err_check_violated,
                'arrived_at must not precede dispatched_at'
            );
    end add_assignment;

    procedure update_assignment(
        p_case_id number,
        p_old_unit_id number,
        p_new_unit_id number,
        p_dispatched_at timestamp,
        p_arrived_at timestamp
    ) is
    begin
        update case_unit_assignment
        set unit_id = p_new_unit_id,
            dispatched_at = p_dispatched_at,
            arrived_at = p_arrived_at
        where case_id = p_case_id
          and unit_id = p_old_unit_id;

        if sql%rowcount = 0 then
            package_errors.raise_app_error(
                package_errors.c_err_not_found,
                'Assignment for case ' || p_case_id || ' and unit '
                || p_old_unit_id || ' does not exist'
            );
        end if;
    exception
        when dup_val_on_index then
            package_errors.raise_app_error(
                package_errors.c_err_duplicate_value,
                'Unit ' || p_new_unit_id || ' is already assigned to case ' || p_case_id
            );
        when package_errors.error_parent_missing then
            package_errors.raise_app_error(
                package_errors.c_err_parent_missing,
                'Case ' || p_case_id || ' or unit ' || p_new_unit_id || ' does not exist'
            );
        when package_errors.error_check_violated then
            package_errors.raise_app_error(
                package_errors.c_err_check_violated,
                'arrived_at must not precede dispatched_at'
            );
    end update_assignment;

    procedure delete_assignment(p_case_id number, p_unit_id number) is
    begin
        delete from case_unit_assignment
        where case_id = p_case_id
          and unit_id = p_unit_id;

        if sql%rowcount = 0 then
            package_errors.raise_app_error(
                package_errors.c_err_not_found,
                'Assignment for case ' || p_case_id || ' and unit '
                || p_unit_id || ' does not exist'
            );
        end if;
    end delete_assignment;
end package_case_unit_assignment;
/
