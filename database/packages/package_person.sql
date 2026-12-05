-- package_person
create or replace package package_person as
    function  list_persons(p_limit number default 100) return sys_refcursor;
    function  count_persons return number;
    procedure add_person(p_rod_cislo char, p_name varchar2, p_surname varchar2);
    procedure update_person(p_person_id number, p_rod_cislo char, p_name varchar2, p_surname varchar2);
    procedure delete_person(p_person_id number);
    function  get_age(p_person_id number) return number;
    function  get_sex(p_person_id number) return varchar2;
end package_person;
/

create or replace package body package_person as

--  function load_person
    -- returns t_person object for given person_id
    function load_person(p_person_id number) return t_person is
        v_person t_person;
    begin
        select t_person(rod_cislo, name, surname)
        into v_person
        from personal_data
        where person_id = p_person_id;
        return v_person;
    end load_person;


--  function list_persons
    -- najnovsie hore, aby bol novo pridany zaznam vidno aj pri limite
    function list_persons(p_limit number default 100) return sys_refcursor is
        v_cur sys_refcursor;
    begin
        open v_cur for
            select person_id, rod_cislo, name, surname
            from personal_data
            order by person_id desc
            fetch first p_limit rows only;
        return v_cur;
    end list_persons;


--  function count_persons
    function count_persons return number is
        v_count number;
    begin
        select count(*)
        into v_count
        from personal_data;
        return v_count;
    end count_persons;


--  procedure add_person
    procedure add_person(p_rod_cislo char, p_name varchar2, p_surname varchar2) is
    begin
        insert into personal_data (rod_cislo, name, surname)
        values (p_rod_cislo, p_name, p_surname);
    exception
        -- rod_cislo is unique
        when dup_val_on_index then
            package_errors.raise_app_error(
                    package_errors.c_err_duplicate_value,
                    'Person with rod_cislo ' || p_rod_cislo || ' already exists'
            );
    end add_person;


--  procedure update_person
    procedure update_person(p_person_id number, p_rod_cislo char, p_name varchar2, p_surname varchar2) is
    begin
        update personal_data
        set rod_cislo = p_rod_cislo,
            name = p_name,
            surname = p_surname
        where person_id = p_person_id;

        if sql%rowcount = 0 then
            package_errors.raise_app_error(
                    package_errors.c_err_not_found,
                    'Person ' || p_person_id || ' does not exist'
            );
        end if;
    exception
        -- rod_cislo is unique
        when dup_val_on_index then
            package_errors.raise_app_error(
                    package_errors.c_err_duplicate_value,
                    'Person with rod_cislo ' || p_rod_cislo || ' already exists'
            );
    end update_person;


--  procedure delete_person
    procedure delete_person(p_person_id number) is
    begin
        delete from personal_data
        where person_id = p_person_id;

        if sql%rowcount = 0 then
            package_errors.raise_app_error(
                    package_errors.c_err_not_found,
                    'Person ' || p_person_id || ' does not exist'
            );
        end if;
    exception
        -- person is referenced by operator or contact
        when package_errors.error_child_exists then
            package_errors.raise_app_error(
                    package_errors.c_err_child_exists,
                    'Cannot delete person ' || p_person_id || ', it has related records'
            );
    end delete_person;


--  function get_age
    function get_age(p_person_id number) return number is
    begin
        return load_person(p_person_id).get_age();
    exception
        -- person with given person_id does not exist
        when no_data_found then
            return null;
    end get_age;


--  function get_sex
    function get_sex(p_person_id number) return varchar2 is
    begin
        return load_person(p_person_id).get_sex();
    exception
        -- person with given person_id does not exist
        when no_data_found then
            return null;
    end get_sex;

end package_person;
/
