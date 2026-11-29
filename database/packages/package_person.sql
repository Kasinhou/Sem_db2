-- package_person
create or replace package package_person as
    function  list_persons return sys_refcursor;
    procedure add_person(p_rod_cislo char, p_name varchar2, p_surname varchar2);
    procedure update_person(p_rod_cislo char, p_name varchar2, p_surname varchar2);
    procedure delete_person(p_rod_cislo char);
    function  get_age(p_rod_cislo char) return number;
    function  get_sex(p_rod_cislo char) return varchar2;
end package_person;
/

create or replace package body package_person as

--  function load_person
    -- returns t_person object for given rod_cislo
    function load_person(p_rod_cislo char) return t_person is
        v_person t_person;
    begin
        select t_person(rod_cislo, name, surname)
        into v_person
        from personal_data
        where rod_cislo = p_rod_cislo;
        return v_person;
    end load_person;


--  function list_persons
    function list_persons return sys_refcursor is
        v_cur sys_refcursor;
    begin
        open v_cur for
            select rod_cislo, name, surname
            from personal_data
            order by rod_cislo;
        return v_cur;
    end list_persons;


--  procedure add_person
    procedure add_person(p_rod_cislo char, p_name varchar2, p_surname varchar2) is
    begin
        insert into personal_data (rod_cislo, name, surname)
        values (p_rod_cislo, p_name, p_surname);
    exception
        -- rod_cislo is primary key
        when dup_val_on_index then
            package_errors.raise_app_error(
                    package_errors.c_err_duplicate_value,
                    'Person with rod_cislo ' || p_rod_cislo || ' already exists'
            );
    end add_person;


--  procedure update_person
    procedure update_person(p_rod_cislo char, p_name varchar2, p_surname varchar2) is
    begin
        update personal_data
        set name = p_name,
            surname = p_surname
        where rod_cislo = p_rod_cislo;

        if sql%rowcount = 0 then
            package_errors.raise_app_error(
                    package_errors.c_err_not_found,
                    'Person ' || p_rod_cislo || ' does not exist'
            );
        end if;
    end update_person;


--  procedure delete_person
    procedure delete_person(p_rod_cislo char) is
    begin
        delete from personal_data
        where rod_cislo = p_rod_cislo;

        if sql%rowcount = 0 then
            package_errors.raise_app_error(
                    package_errors.c_err_not_found,
                    'Person ' || p_rod_cislo || ' does not exist'
            );
        end if;
    exception
        -- person is referenced e.g. by operator
        when package_errors.error_child_exists then
            package_errors.raise_app_error(
                    package_errors.c_err_child_exists,
                    'Cannot delete person ' || p_rod_cislo || ', it has related records'
            );
    end delete_person;


--  function get_age
    function get_age(p_rod_cislo char) return number is
    begin
        return load_person(p_rod_cislo).get_age();
    exception
        -- person with given rod_cislo does not exist
        when no_data_found then
            return null;
    end get_age;


--  function get_sex
    function get_sex(p_rod_cislo char) return varchar2 is
    begin
        return load_person(p_rod_cislo).get_sex();
    exception
        -- person with given rod_cislo does not exist
        when no_data_found then
            return null;
    end get_sex;

end package_person;
/
