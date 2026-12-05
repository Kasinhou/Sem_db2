create or replace package package_contact as
    function list_contacts(p_limit number default 100) return sys_refcursor;
    function count_contacts return number;
    function list_phone_numbers(p_person_id number) return sys_refcursor;
    procedure add_contact(p_person_id number, p_phone_number varchar2);
    procedure add_phone_number(p_person_id number, p_phone_number varchar2);
    procedure update_phone_number(
        p_person_id number,
        p_old_phone_number varchar2,
        p_new_phone_number varchar2
    );
    procedure delete_phone_number(p_person_id number, p_phone_number varchar2);
    procedure delete_contact(p_person_id number);
end package_contact;
/

create or replace package body package_contact as

    -- jeden riadok na kontakt, telefonne cisla spojene ciarkou, najnovsie hore
    function list_contacts(p_limit number default 100) return sys_refcursor is
        v_cur sys_refcursor;
    begin
        open v_cur for
            select c.person_id,
                   (select listagg(p.column_value, ', ') within group (order by p.column_value)
                    from table(c.phone_numbers) p) as phone_numbers
            from contact c
            order by c.person_id desc
            fetch first p_limit rows only;
        return v_cur;
    end list_contacts;

    function count_contacts return number is
        v_count number;
    begin
        select count(*)
        into v_count
        from contact;
        return v_count;
    end count_contacts;

    function list_phone_numbers(p_person_id number) return sys_refcursor is
        v_cur sys_refcursor;
    begin
        open v_cur for
            select p.column_value as phone_number
            from contact c, table(c.phone_numbers) p
            where c.person_id = p_person_id
            order by p.column_value;
        return v_cur;
    end list_phone_numbers;


    procedure add_contact(p_person_id number, p_phone_number varchar2) is
    begin
        if trim(p_phone_number) is null then
            package_errors.raise_app_error(
                package_errors.c_err_check_violated,
                'Phone number is required'
            );
        end if;

        if length(p_phone_number) > 20 then
            package_errors.raise_app_error(
                package_errors.c_err_check_violated,
                'Phone numbers must be 20 characters or fewer'
            );
        end if;

        insert into contact (person_id, phone_numbers)
        values (p_person_id, t_phone_tab(p_phone_number));
    exception
        when package_errors.error_parent_missing then
            package_errors.raise_app_error(
                package_errors.c_err_parent_missing,
                'Person ' || p_person_id || ' does not exist'
            );
        when dup_val_on_index then
            package_errors.raise_app_error(
                package_errors.c_err_duplicate_value,
                'Contact for person ' || p_person_id || ' already exists'
            );
    end add_contact;


    procedure add_phone_number(p_person_id number, p_phone_number varchar2) is
        v_phone_numbers t_phone_tab;
    begin
        if trim(p_phone_number) is null then
            package_errors.raise_app_error(
                package_errors.c_err_check_violated,
                'Phone number is required'
            );
        end if;

        if length(p_phone_number) > 20 then
            package_errors.raise_app_error(
                package_errors.c_err_check_violated,
                'Phone numbers must be 20 characters or fewer'
            );
        end if;

        select phone_numbers
        into v_phone_numbers
        from contact
        where person_id = p_person_id
        for update;

        if v_phone_numbers is null then
            v_phone_numbers := t_phone_tab();
        end if;
        v_phone_numbers.extend;
        v_phone_numbers(v_phone_numbers.count) := p_phone_number;

        update contact
        set phone_numbers = v_phone_numbers
        where person_id = p_person_id;
    exception
        when no_data_found then
            package_errors.raise_app_error(
                package_errors.c_err_not_found,
                'Contact for person ' || p_person_id || ' does not exist'
            );
    end add_phone_number;

    procedure update_phone_number(
        p_person_id number,
        p_old_phone_number varchar2,
        p_new_phone_number varchar2
    ) is
        v_phone_numbers t_phone_tab;
        v_found boolean := false;
    begin
        if trim(p_new_phone_number) is null then
            package_errors.raise_app_error(
                package_errors.c_err_check_violated,
                'Phone number is required'
            );
        end if;

        if length(p_new_phone_number) > 20 then
            package_errors.raise_app_error(
                package_errors.c_err_check_violated,
                'Phone numbers must be 20 characters or fewer'
            );
        end if;

        select phone_numbers
        into v_phone_numbers
        from contact
        where person_id = p_person_id
        for update;

        if v_phone_numbers is null then
            v_phone_numbers := t_phone_tab();
        end if;

        for i in 1 .. v_phone_numbers.count loop
            if v_phone_numbers(i) = p_old_phone_number then
                v_phone_numbers(i) := p_new_phone_number;
                v_found := true;
                exit;
            end if;
        end loop;

        if not v_found then
            package_errors.raise_app_error(
                package_errors.c_err_not_found,
                'Phone number was not found for contact ' || p_person_id
            );
        end if;

        update contact
        set phone_numbers = v_phone_numbers
        where person_id = p_person_id;
    exception
        when no_data_found then
            package_errors.raise_app_error(
                package_errors.c_err_not_found,
                'Contact for person ' || p_person_id || ' does not exist'
            );
    end update_phone_number;


    procedure delete_phone_number(p_person_id number, p_phone_number varchar2) is
        v_phone_numbers t_phone_tab;
        v_updated_phone_numbers t_phone_tab := t_phone_tab();
        v_found boolean := false;
    begin
        select phone_numbers
        into v_phone_numbers
        from contact
        where person_id = p_person_id
        for update;

        if v_phone_numbers is not null then
            for i in 1 .. v_phone_numbers.count loop
                if not v_found and v_phone_numbers(i) = p_phone_number then
                    v_found := true;
                else
                    v_updated_phone_numbers.extend;
                    v_updated_phone_numbers(v_updated_phone_numbers.count) :=
                        v_phone_numbers(i);
                end if;
            end loop;
        end if;

        if not v_found then
            package_errors.raise_app_error(
                package_errors.c_err_not_found,
                'Phone number was not found for contact ' || p_person_id
            );
        end if;

        update contact
        set phone_numbers = v_updated_phone_numbers
        where person_id = p_person_id;
    exception
        when no_data_found then
            package_errors.raise_app_error(
                package_errors.c_err_not_found,
                'Contact for person ' || p_person_id || ' does not exist'
            );
    end delete_phone_number;


    procedure delete_contact(p_person_id number) is
    begin
        delete from contact
        where person_id = p_person_id;

        if sql%rowcount = 0 then
            package_errors.raise_app_error(
                package_errors.c_err_not_found,
                'Contact for person ' || p_person_id || ' does not exist'
            );
        end if;
    exception
        when package_errors.error_child_exists then
            package_errors.raise_app_error(
                package_errors.c_err_child_exists,
                'Cannot delete contact for person ' || p_person_id
                || ', it has related records'
            );
    end delete_contact;

end package_contact;
/
