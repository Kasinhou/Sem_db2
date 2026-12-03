create or replace package package_system_group as
    function list_groups return sys_refcursor;
    procedure add_group(p_parent_group_id number, p_name varchar2, p_region varchar2);
    procedure update_group(
        p_system_group_id number,
        p_parent_group_id number,
        p_name varchar2,
        p_region varchar2
    );
    procedure delete_group(p_system_group_id number);
end package_system_group;
/

create or replace package body package_system_group as

    function list_groups return sys_refcursor is
        v_cur sys_refcursor;
    begin
        open v_cur for
            select system_group_id, parent_group_id, name, region
            from system_group
            order by system_group_id;
        return v_cur;
    end list_groups;


    procedure add_group(p_parent_group_id number, p_name varchar2, p_region varchar2) is
        v_system_group_id number;
        v_max_system_group_id number;
    begin
        select nvl(max(system_group_id), 0)
        into v_max_system_group_id
        from system_group;

        select seq_system_group.nextval
        into v_system_group_id
        from dual;
        while v_system_group_id <= v_max_system_group_id loop
            select seq_system_group.nextval
            into v_system_group_id
            from dual;
        end loop;

        insert into system_group (
            system_group_id, parent_group_id, name, region
        )
        values (
            v_system_group_id, p_parent_group_id, p_name, p_region
        );
    exception
        when package_errors.error_parent_missing then
            package_errors.raise_app_error(
                package_errors.c_err_parent_missing,
                'Parent group ' || p_parent_group_id || ' does not exist'
            );
    end add_group;


    procedure update_group(
        p_system_group_id number,
        p_parent_group_id number,
        p_name varchar2,
        p_region varchar2
    ) is
    begin
        update system_group
        set parent_group_id = p_parent_group_id,
            name = p_name,
            region = p_region
        where system_group_id = p_system_group_id;

        if sql%rowcount = 0 then
            package_errors.raise_app_error(
                package_errors.c_err_not_found,
                'System group ' || p_system_group_id || ' does not exist'
            );
        end if;
    exception
        when package_errors.error_parent_missing then
            package_errors.raise_app_error(
                package_errors.c_err_parent_missing,
                'Parent group ' || p_parent_group_id || ' does not exist'
            );
    end update_group;


    procedure delete_group(p_system_group_id number) is
    begin
        delete from system_group
        where system_group_id = p_system_group_id;

        if sql%rowcount = 0 then
            package_errors.raise_app_error(
                package_errors.c_err_not_found,
                'System group ' || p_system_group_id || ' does not exist'
            );
        end if;
    exception
        when package_errors.error_child_exists then
            package_errors.raise_app_error(
                package_errors.c_err_child_exists,
                'Cannot delete system group ' || p_system_group_id
                || ', it has related records'
            );
    end delete_group;

end package_system_group;
/
