-- package_operator
create or replace package package_operator as
    function  list_operators return sys_refcursor;
    function  rank_operators_by_calls(p_rank_limit number) return sys_refcursor;

    -- operator preberá person_id z personal_data (ISA)
    procedure add_operator(p_person_id number, p_system_group_id number, p_username varchar2,
                           p_role varchar2, p_active char);

    procedure update_operator(p_person_id number, p_system_group_id number,
                              p_username varchar2, p_role varchar2, p_active char);

    procedure delete_operator(p_person_id number);

    function  get_operator_xml(p_person_id number) return clob;
end package_operator;
/


-- package_operator body
create or replace package body package_operator as

--     list_operators
    function list_operators return sys_refcursor is
        v_cur sys_refcursor;
    begin
        open v_cur for
        select o.person_id, o.system_group_id, o.username, o.role, o.active
        from operator o
        order by o.person_id;
        return v_cur;
    end list_operators;

    function rank_operators_by_calls(p_rank_limit number) return sys_refcursor is
        v_cur sys_refcursor;
    begin
        open v_cur for
            select dr, person_id, username, handled_calls
            from (
                select
                    o.person_id,
                    o.username,
                    count(c.call_id) as handled_calls,
                    dense_rank() over (
                        order by count(c.call_id) desc
                    ) as dr
                from operator o
                left join call_record c on o.person_id = c.operator_id                
                WHERE lower(c.status) = 'completed'
                group by o.person_id, o.username
            )
            where dr <= p_rank_limit
            order by handled_calls desc, username;
        return v_cur;
    end rank_operators_by_calls;


--  procedure add_operator
    procedure add_operator(p_person_id number, p_system_group_id number, p_username varchar2,
                           p_role varchar2, p_active char) is
    begin
        insert into operator (person_id, system_group_id, username, role, active)
        values (p_person_id, p_system_group_id, p_username, p_role, p_active);
    exception
        -- person is already an operator (PK) or username is taken (UQ)
        when dup_val_on_index then
            package_errors.raise_app_error(
                    package_errors.c_err_duplicate_value,
                    'Person ' || p_person_id || ' is already an operator or username '
                    || p_username || ' is already taken'
            );
        -- system group or person does not exist
        when package_errors.error_parent_missing then
            package_errors.raise_app_error(
                    package_errors.c_err_parent_missing,
                    'System group ' || p_system_group_id || ' or person ' || p_person_id || ' does not exist'
            );
        -- invalid role or active flag
        when package_errors.error_check_violated then
            package_errors.raise_app_error(
                    package_errors.c_err_check_violated,
                    'Invalid role ' || p_role || ' or active state ' || p_active
            );
    end add_operator;


--  procedure update_operator
    procedure update_operator(p_person_id number, p_system_group_id number,
                              p_username varchar2, p_role varchar2, p_active char) is
    begin
        update operator
        set system_group_id = p_system_group_id,
            username = p_username,
            role = p_role,
            active = p_active
        where person_id = p_person_id;

        if sql%rowcount = 0 then
            package_errors.raise_app_error(
                    package_errors.c_err_not_found,
                    'Operator ' || p_person_id || ' does not exist'
            );
        end if;

    exception
        -- username of operator is unique
        when dup_val_on_index then
            package_errors.raise_app_error(
                    package_errors.c_err_duplicate_value,
                    'Username ' || p_username || ' is already taken'
            );
        -- system group does not exist
        when package_errors.error_parent_missing then
            package_errors.raise_app_error(
                    package_errors.c_err_parent_missing,
                    'System group ' || p_system_group_id || ' does not exist'
            );
        -- invalid role or active flag
        when package_errors.error_check_violated then
            package_errors.raise_app_error(
                    package_errors.c_err_check_violated,
                    'Invalid role ' || p_role || ' or active state ' || p_active
            );
    end update_operator;


--  procedure delete_operator
    procedure delete_operator(p_person_id number) is
    begin
        delete from operator
        where person_id = p_person_id;

        if sql%rowcount = 0 then
            package_errors.raise_app_error(
                    package_errors.c_err_not_found,
                    'Operator ' || p_person_id || ' does not exist'
            );
        end if;
    exception
        -- operator has related cases, notes, calls...
        when package_errors.error_child_exists then
            package_errors.raise_app_error(
                    package_errors.c_err_child_exists,
                    'Cannot delete operator ' || p_person_id || ', it has related records'
            );
    end delete_operator;


-- function get_operator_xml
    function get_operator_xml(p_person_id number) return clob is
        v_xml clob;
    begin
    select xmlserialize(document
        xmlroot(
                    xmlelement("operator",
                        xmlattributes(o.person_id as "person_id"),
                        --viacero stĺpcov vyrobí viacero samostatných child elementov naraz – každý s vlastným otváracím aj zatváracím tagom:
                        xmlforest(
                            o.username as "username",
                            o.role as "role",
                            o.active as "active_state"
                        ),
                        -- osoba
                        xmlelement("osoba",
                            xmlforest(
                                pd.rod_cislo as "rod_cislo",
                                pd.name as "name",
                                pd.surname as "surname"
                            )
                        ),
                        -- domovska stanica operatora
                        xmlelement("operator_group",
                            xmlattributes(sg.system_group_id as "system_group_id"),
                            xmlforest(
                                sg.name as "group_name",
                                sg.region as "group_region"
                            )
                        ),
                        -- pripady priradené k operatorovi
                        xmlelement("cases",
                            xmlattributes(count(cf.case_id) as "number_of_cases"),
                            -- poznamky k tomuto konkretnemu pripadu
                            xmlagg(
                                case when cf.case_id is not null then
                                    xmlelement("case",
                                        xmlattributes(cf.case_id as "case_id"),
                                        xmlforest(
                                            cf.status as "status",
                                            cf.opened_at as "opened_at",
                                            cf.closed_at as "closed_at"
                                        ),
                                        xmlelement("notes",
                                            (select xmlagg(
                                                        xmlelement("note",
                                                            xmlattributes(
                                                                n.note_id as "note_id",
                                                                n.operator_id as "operator_id",
                                                                n.created_at as "created_at"
                                                            ),
                                                            n.note_text)
                                                        order by n.created_at)
                                             from case_note n
                                             where n.case_id = cf.case_id)
                                        )
                                    )
                                end
                                order by cf.opened_at
                            )
                        )
                    ),
                    version '1.0'
                )
                as clob indent size = 2)
    into v_xml
    from operator o
             join personal_data pd on pd.person_id = o.person_id
             join system_group sg on sg.system_group_id = o.system_group_id
             left join case_file cf on cf.created_by = o.person_id
    where o.person_id = p_person_id
    group by o.person_id, o.username, o.role, o.active,
             pd.rod_cislo, pd.name, pd.surname,
             sg.system_group_id, sg.name, sg.region;

    return v_xml;
    exception
            -- operator s danym ID neexistuje
            when no_data_found then
                return null;
    end get_operator_xml;

end package_operator;
/
