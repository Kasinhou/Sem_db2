create or replace package package_unit_type as
    function list_unit_types return sys_refcursor;
    procedure add_unit_type(p_code varchar2, p_name varchar2);
    procedure update_unit_type(p_unit_type_id number, p_code varchar2, p_name varchar2);
    procedure delete_unit_type(p_unit_type_id number);
end package_unit_type;
/

create or replace package body package_unit_type as

    function list_unit_types return sys_refcursor is
        v_cur sys_refcursor;
    begin
        open v_cur for
            select unit_type_id, code, name
            from unit_type
            order by unit_type_id;
        return v_cur;
    end list_unit_types;


    procedure add_unit_type(p_code varchar2, p_name varchar2) is
        v_unit_type_id number;
        v_max_unit_type_id number;
    begin
        select nvl(max(unit_type_id), 0)
        into v_max_unit_type_id
        from unit_type;

        select seq_unit_type.nextval
        into v_unit_type_id
        from dual;
        while v_unit_type_id <= v_max_unit_type_id loop
            select seq_unit_type.nextval
            into v_unit_type_id
            from dual;
        end loop;

        insert into unit_type (unit_type_id, code, name)
        values (v_unit_type_id, p_code, p_name);
    exception
        when dup_val_on_index then
            package_errors.raise_app_error(
                package_errors.c_err_duplicate_value,
                'Unit type code ' || p_code || ' already exists'
            );
    end add_unit_type;


    procedure update_unit_type(p_unit_type_id number, p_code varchar2, p_name varchar2) is
    begin
        update unit_type
        set code = p_code,
            name = p_name
        where unit_type_id = p_unit_type_id;

        if sql%rowcount = 0 then
            package_errors.raise_app_error(
                package_errors.c_err_not_found,
                'Unit type ' || p_unit_type_id || ' does not exist'
            );
        end if;
    exception
        when dup_val_on_index then
            package_errors.raise_app_error(
                package_errors.c_err_duplicate_value,
                'Unit type code ' || p_code || ' already exists'
            );
    end update_unit_type;


    procedure delete_unit_type(p_unit_type_id number) is
    begin
        delete from unit_type
        where unit_type_id = p_unit_type_id;

        if sql%rowcount = 0 then
            package_errors.raise_app_error(
                package_errors.c_err_not_found,
                'Unit type ' || p_unit_type_id || ' does not exist'
            );
        end if;
    exception
        when package_errors.error_child_exists then
            package_errors.raise_app_error(
                package_errors.c_err_child_exists,
                'Cannot delete unit type ' || p_unit_type_id
                || ', it is used by units'
            );
    end delete_unit_type;

end package_unit_type;
/
