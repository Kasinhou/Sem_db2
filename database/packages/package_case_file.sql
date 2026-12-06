create or replace package package_case_file as
    function list_case_files(p_created_by number default null, p_limit number default 100) return sys_refcursor;
    function count_case_files(p_created_by number default null) return number;

    procedure add_case_file(
        p_created_by number,
        p_status varchar2,
        p_opened_at timestamp,
        p_closed_at timestamp,
        p_incident_location t_gps_position,
        p_weather_snapshot clob
    );

    -- vrati 1 ak sa zmenila poloha alebo opened_at (treba nove pocasie), inak 0
    function update_case_file(
        p_case_id number,
        p_status varchar2,
        p_opened_at timestamp,
        p_closed_at timestamp,
        p_incident_location t_gps_position
    ) return number;

    procedure delete_case_file(p_case_id number);

    function get_weather(p_case_id number) return clob;
    procedure set_weather(p_case_id number, p_weather_snapshot clob);
end package_case_file;
/

create or replace package body package_case_file as
    -- poloha je volitelna (null), ak je zadana, musi mat platne suradnice
    procedure check_position(p_position t_gps_position) is
    begin
        if p_position is null then
            return;
        end if;

        if p_position.latitude is null or p_position.longitude is null
           or p_position.latitude < -90 or p_position.latitude > 90
           or p_position.longitude < -180 or p_position.longitude > 180 then
            package_errors.raise_app_error(
                package_errors.c_err_check_violated,
                'GPS position requires latitude [-90, 90] and longitude [-180, 180]'
            );
        end if;
    end check_position;

    function list_case_files(p_created_by number default null, p_limit number default 100) return sys_refcursor is
        v_cur sys_refcursor;
    begin
        open v_cur for
            select c.case_id, c.created_by, c.status, c.opened_at, c.closed_at,
                   c.incident_location, c.weather_snapshot
            from case_file c
            where p_created_by is null or c.created_by = p_created_by
            -- najnovsie pridane hore, aby bol novy pripad vidno aj pri limite (aj so starsim opened_at)
            order by c.case_id desc
            fetch first p_limit rows only;
        return v_cur;
    end list_case_files;

    -- pocet pripadov s rovnakym filtrom ako list_case_files
    function count_case_files(p_created_by number default null) return number is
        v_count number;
    begin
        select count(*)
        into v_count
        from case_file
        where p_created_by is null or created_by = p_created_by;
        return v_count;
    end count_case_files;

    procedure add_case_file(
        p_created_by number,
        p_status varchar2,
        p_opened_at timestamp,
        p_closed_at timestamp,
        p_incident_location t_gps_position,
        p_weather_snapshot clob
    ) is
    begin
        check_position(p_incident_location);

        insert into case_file (created_by, status, opened_at, closed_at, weather_snapshot, incident_location)
        values (p_created_by, p_status, p_opened_at, p_closed_at, p_weather_snapshot, p_incident_location);
    exception
        when package_errors.error_parent_missing then
            package_errors.raise_app_error(
                package_errors.c_err_parent_missing,
                'Operator ' || p_created_by || ' does not exist'
            );
        when package_errors.error_check_violated then
            package_errors.raise_app_error(
                package_errors.c_err_check_violated,
                'Status must be OPEN / ACTIVE / CLOSED / CANCELLED, closed_at must be empty for OPEN / ACTIVE, '
                || 'filled for CLOSED / CANCELLED and '
                || 'must not precede opened_at'
            );
    end add_case_file;

    function update_case_file(
        p_case_id number,
        p_status varchar2,
        p_opened_at timestamp,
        p_closed_at timestamp,
        p_incident_location t_gps_position
    ) return number is
        -- atributy null objektu su null
        v_latitude number := round(p_incident_location.latitude, 6);
        v_longitude number := round(p_incident_location.longitude, 6);
        v_location_changed number;
        v_opened_changed number; -- zmenene opened_at
    begin
        check_position(p_incident_location);

        -- decode porovna aj null hodnoty, cas sa porovnava na sekundy (formular nema zlomky sekund)
        select case
                   when decode(c.incident_location.latitude, v_latitude, 0, 1) = 1
                     or decode(c.incident_location.longitude, v_longitude, 0, 1) = 1
                   then 1 else 0
               end,
               decode(to_char(c.opened_at, 'YYYY-MM-DD HH24:MI:SS'),
                      to_char(p_opened_at, 'YYYY-MM-DD HH24:MI:SS'), 0, 1)
        into v_location_changed, v_opened_changed
        from case_file c
        where c.case_id = p_case_id;

        -- pri rovnakych suradniciach ostane povodny objekt aj s jeho recorded_at
        update case_file
        set status = p_status,
            opened_at = p_opened_at,
            closed_at = p_closed_at,
            -- ak sa zmenila poloha, aktualizuj aj cas zmeny
            incident_location = case when v_location_changed = 1 then p_incident_location
                                     else incident_location end
        where case_id = p_case_id;

        return greatest(v_location_changed, v_opened_changed); -- ak 1 --> treba zmenit pocasie
    exception
        when no_data_found then
            package_errors.raise_app_error(
                package_errors.c_err_not_found,
                'Case file ' || p_case_id || ' does not exist'
            );
        when package_errors.error_check_violated then
            package_errors.raise_app_error(
                package_errors.c_err_check_violated,
                'Status must be OPEN / ACTIVE / CLOSED / CANCELLED, closed_at must be empty for OPEN / ACTIVE, '
                || 'filled for CLOSED / CANCELLED and '
                || 'must not precede opened_at'
            );
    end update_case_file;

    procedure delete_case_file(p_case_id number) is
    begin
        delete from case_file
        where case_id = p_case_id;

        if sql%rowcount = 0 then
            package_errors.raise_app_error(
                package_errors.c_err_not_found,
                'Case file ' || p_case_id || ' does not exist'
            );
        end if;
    exception
        -- na pripad odkazuju hovory, poznamky, nasadenia jednotiek
        when package_errors.error_child_exists then
            package_errors.raise_app_error(
                package_errors.c_err_child_exists,
                'Cannot delete case file ' || p_case_id
                || ' because related records exist'
            );
    end delete_case_file;

    function get_weather(p_case_id number) return clob is
        v_weather clob;
    begin
        select weather_snapshot
        into v_weather
        from case_file
        where case_id = p_case_id;
        return v_weather;
    exception
        when no_data_found then
            package_errors.raise_app_error(
                package_errors.c_err_not_found,
                'Case file ' || p_case_id || ' does not exist'
            );
    end get_weather;

    procedure set_weather(p_case_id number, p_weather_snapshot clob) is
    begin
        update case_file
        set weather_snapshot = p_weather_snapshot
        where case_id = p_case_id;

        if sql%rowcount = 0 then
            package_errors.raise_app_error(
                package_errors.c_err_not_found,
                'Case file ' || p_case_id || ' does not exist'
            );
        end if;
    end set_weather;
end package_case_file;
/
