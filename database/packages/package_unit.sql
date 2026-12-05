create or replace package package_unit as
    function list_units(p_system_group_id number default null) return sys_refcursor;
    function list_unit_fault_summary(
        p_system_group_id number default null
    ) return sys_refcursor;
    procedure add_unit(
        p_unit_type_id number,
        p_system_group_id number,
        p_status varchar2,
        p_latitude number,
        p_longitude number,
        p_recorded_at timestamp,
        p_photo blob
    );
    procedure update_unit(
        p_unit_id number,
        p_unit_type_id number,
        p_system_group_id number,
        p_status varchar2,
        p_latitude number,
        p_longitude number,
        p_recorded_at timestamp,
        p_photo blob
    );
    function list_equipment(p_unit_id number) return sys_refcursor;
    procedure add_equipment(p_unit_id number, p_equipment_item varchar2);
    procedure update_equipment(
        p_unit_id number,
        p_old_item varchar2,
        p_new_item varchar2
    );
    procedure delete_equipment(p_unit_id number, p_equipment_item varchar2);
    procedure delete_unit(p_unit_id number);
    function get_photo(p_unit_id number) return blob;
end package_unit;
/

create or replace package body package_unit as

    function make_position(
        p_latitude number,
        p_longitude number,
        p_recorded_at timestamp
    ) return t_gps_position is
    begin
        if p_latitude is null and p_longitude is null then
            return null;
        end if;

        if p_latitude is null or p_longitude is null
           or p_latitude < -90 or p_latitude > 90
           or p_longitude < -180 or p_longitude > 180 then
            package_errors.raise_app_error(
                package_errors.c_err_check_violated,
                'GPS position requires latitude [-90, 90] and longitude [-180, 180]'
            );
        end if;

        return t_gps_position(p_latitude, p_longitude, p_recorded_at);
    end make_position;


    function list_units(p_system_group_id number default null) return sys_refcursor is
        v_cur sys_refcursor;
    begin
        open v_cur for
            select u.unit_id,
                   u.unit_type_id,
                   u.system_group_id,
                   u.status,
                   u.last_position.latitude,
                   u.last_position.longitude,
                   u.last_position.recorded_at,
                   (select listagg(e.column_value, ', ')
                               within group (order by e.column_value)
                    from table(u.equipment) e) as equipment,
                   case when u.photo is null then 'No' else 'Yes' end as photo_status
            from unit u
            where p_system_group_id is null
               or u.system_group_id = p_system_group_id
            order by u.unit_id;
        return v_cur;
    end list_units;

    function list_unit_fault_summary(
        p_system_group_id number default null
    ) return sys_refcursor is
        v_cur sys_refcursor;
    begin
        open v_cur for
            select u.unit_id,
                   u.status,
                   ut.name as unit_type,
                   sg.name as system_group,
                   count(f.fault_id) as fault_count,
                   count(case when f.resolved_at is not null then 1 end) as resolved_faults,
                   round(avg(case
                       when f.resolved_at is not null then
                           extract(day from (
                               f.resolved_at - f.reported_at
                           )) * 24
                           + extract(hour from (
                               f.resolved_at - f.reported_at
                           ))
                           + extract(minute from (
                               f.resolved_at - f.reported_at
                           )) / 60
                   end), 2) as avg_resolution_duration_hours
            from unit u
            join unit_type ut on u.unit_type_id = ut.unit_type_id
            join system_group sg on u.system_group_id = sg.system_group_id
            left join fault_report f on u.unit_id = f.unit_id
            where p_system_group_id is null
               or u.system_group_id = p_system_group_id
            group by u.unit_id, u.status, ut.name, sg.name
            order by avg_resolution_duration_hours desc, fault_count desc;
        return v_cur;
    end list_unit_fault_summary;

    function list_equipment(p_unit_id number) return sys_refcursor is
        v_cur sys_refcursor;
    begin
        open v_cur for
            select e.column_value as equipment_item
            from unit u, table(u.equipment) e
            where u.unit_id = p_unit_id
            order by e.column_value;
        return v_cur;
    end list_equipment;


    procedure add_unit(
        p_unit_type_id number,
        p_system_group_id number,
        p_status varchar2,
        p_latitude number,
        p_longitude number,
        p_recorded_at timestamp,
        p_photo blob
    ) is
        v_unit_id number;
        v_max_unit_id number;
        v_last_position t_gps_position;
        v_equipment t_equipment_tab := t_equipment_tab();
    begin
        v_last_position := make_position(
            p_latitude, p_longitude, p_recorded_at
        );

        select nvl(max(unit_id), 0)
        into v_max_unit_id
        from unit;

        select seq_unit.nextval
        into v_unit_id
        from dual;
        while v_unit_id <= v_max_unit_id loop
            select seq_unit.nextval
            into v_unit_id
            from dual;
        end loop;

        insert into unit (
            unit_id, unit_type_id, system_group_id, status,
            last_position, equipment, photo
        )
        values (
            v_unit_id,
            p_unit_type_id,
            p_system_group_id,
            p_status,
            v_last_position,
            v_equipment,
            p_photo
        );
    exception
        when package_errors.error_parent_missing then
            package_errors.raise_app_error(
                package_errors.c_err_parent_missing,
                'Unit type or system group does not exist'
            );
        when package_errors.error_check_violated then
            package_errors.raise_app_error(
                package_errors.c_err_check_violated,
                'Unit status or GPS position is invalid'
            );
    end add_unit;


    procedure update_unit(
        p_unit_id number,
        p_unit_type_id number,
        p_system_group_id number,
        p_status varchar2,
        p_latitude number,
        p_longitude number,
        p_recorded_at timestamp,
        p_photo blob
    ) is
        v_last_position t_gps_position;
    begin
        v_last_position := make_position(
            p_latitude, p_longitude, p_recorded_at
        );

        if p_photo is null then
            update unit
            set unit_type_id = p_unit_type_id,
                system_group_id = p_system_group_id,
                status = p_status,
                last_position = v_last_position
            where unit_id = p_unit_id;
        else
            update unit
            set unit_type_id = p_unit_type_id,
                system_group_id = p_system_group_id,
                status = p_status,
                last_position = v_last_position,
                photo = p_photo
            where unit_id = p_unit_id;
        end if;

        if sql%rowcount = 0 then
            package_errors.raise_app_error(
                package_errors.c_err_not_found,
                'Unit ' || p_unit_id || ' does not exist'
            );
        end if;
    exception
        when package_errors.error_parent_missing then
            package_errors.raise_app_error(
                package_errors.c_err_parent_missing,
                'Unit type or system group does not exist'
            );
        when package_errors.error_check_violated then
            package_errors.raise_app_error(
                package_errors.c_err_check_violated,
                'Unit status or GPS position is invalid'
            );
    end update_unit;

    procedure add_equipment(p_unit_id number, p_equipment_item varchar2) is
        v_equipment t_equipment_tab;
    begin
        if trim(p_equipment_item) is null then
            package_errors.raise_app_error(
                package_errors.c_err_check_violated,
                'Equipment item is required'
            );
        end if;
        if length(p_equipment_item) > 100 then
            package_errors.raise_app_error(
                package_errors.c_err_check_violated,
                'Equipment items must be 100 characters or fewer'
            );
        end if;

        select equipment
        into v_equipment
        from unit
        where unit_id = p_unit_id
        for update;

        if v_equipment is null then
            v_equipment := t_equipment_tab();
        end if;
        v_equipment.extend;
        v_equipment(v_equipment.count) := trim(p_equipment_item);

        update unit
        set equipment = v_equipment
        where unit_id = p_unit_id;
    exception
        when no_data_found then
            package_errors.raise_app_error(
                package_errors.c_err_not_found,
                'Unit ' || p_unit_id || ' does not exist'
            );
    end add_equipment;


    procedure update_equipment(
        p_unit_id number,
        p_old_item varchar2,
        p_new_item varchar2
    ) is
        v_equipment t_equipment_tab;
        v_found boolean := false;
    begin
        if trim(p_new_item) is null then
            package_errors.raise_app_error(
                package_errors.c_err_check_violated,
                'Equipment item is required'
            );
        end if;
        if length(p_new_item) > 100 then
            package_errors.raise_app_error(
                package_errors.c_err_check_violated,
                'Equipment items must be 100 characters or fewer'
            );
        end if;

        select equipment
        into v_equipment
        from unit
        where unit_id = p_unit_id
        for update;

        if v_equipment is not null then
            for i in 1 .. v_equipment.count loop
                if v_equipment(i) = p_old_item then
                    v_equipment(i) := trim(p_new_item);
                    v_found := true;
                    exit;
                end if;
            end loop;
        end if;

        if not v_found then
            package_errors.raise_app_error(
                package_errors.c_err_not_found,
                'Equipment item was not found for unit ' || p_unit_id
            );
        end if;

        update unit
        set equipment = v_equipment
        where unit_id = p_unit_id;
    exception
        when no_data_found then
            package_errors.raise_app_error(
                package_errors.c_err_not_found,
                'Unit ' || p_unit_id || ' does not exist'
            );
    end update_equipment;


    procedure delete_equipment(p_unit_id number, p_equipment_item varchar2) is
        v_equipment t_equipment_tab;
        v_updated_equipment t_equipment_tab := t_equipment_tab();
        v_found boolean := false;
    begin
        select equipment
        into v_equipment
        from unit
        where unit_id = p_unit_id
        for update;

        if v_equipment is not null then
            for i in 1 .. v_equipment.count loop
                if not v_found and v_equipment(i) = p_equipment_item then
                    v_found := true;
                else
                    v_updated_equipment.extend;
                    v_updated_equipment(v_updated_equipment.count) :=
                        v_equipment(i);
                end if;
            end loop;
        end if;

        if not v_found then
            package_errors.raise_app_error(
                package_errors.c_err_not_found,
                'Equipment item was not found for unit ' || p_unit_id
            );
        end if;

        update unit
        set equipment = v_updated_equipment
        where unit_id = p_unit_id;
    exception
        when no_data_found then
            package_errors.raise_app_error(
                package_errors.c_err_not_found,
                'Unit ' || p_unit_id || ' does not exist'
            );
    end delete_equipment;


    procedure delete_unit(p_unit_id number) is
    begin
        delete from unit
        where unit_id = p_unit_id;

        if sql%rowcount = 0 then
            package_errors.raise_app_error(
                package_errors.c_err_not_found,
                'Unit ' || p_unit_id || ' does not exist'
            );
        end if;
    exception
        when package_errors.error_child_exists then
            package_errors.raise_app_error(
                package_errors.c_err_child_exists,
                'Cannot delete unit ' || p_unit_id || ', it has related records'
            );
    end delete_unit;


    -- fotka jednotky, null ak jednotka fotku nema
    function get_photo(p_unit_id number) return blob is
        v_photo blob;
    begin
        select photo
        into v_photo
        from unit
        where unit_id = p_unit_id;

        return v_photo;
    exception
        when no_data_found then
            package_errors.raise_app_error(
                package_errors.c_err_not_found,
                'Unit ' || p_unit_id || ' does not exist'
            );
    end get_photo;

end package_unit;
/
