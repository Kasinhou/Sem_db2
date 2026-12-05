create or replace package package_reports as
    function rank_operators_by_calls(p_rank_limit number default 10, p_months number default null)
        return sys_refcursor;
    function unit_fault_summary(
        p_system_group_id number default null
    ) return sys_refcursor;
    function yearly_regional_call_load(p_year number default null) return sys_refcursor;
    function most_used_equipment(p_unit_type varchar2 default null) return sys_refcursor;
    function weather_distribution(p_type varchar2, p_step number default 10) return sys_refcursor;
    function operator_average_call_duration(p_months number default 1) return sys_refcursor;
    function longest_closed_cases(p_top number default 10) return sys_refcursor;
    function top_units_per_year(p_top number default 5, p_year number default null) return sys_refcursor;
    function call_status_distribution(p_months number default null) return sys_refcursor;
    function nearest_units(p_cases number default 10, p_top number default 3,
                           p_unit_type varchar2 default null) return sys_refcursor;
    function calls_per_period(p_months number default 12, p_group_by varchar2 default 'MONTH')
        return sys_refcursor;
    function busiest_hours(p_months number default null) return sys_refcursor;
    function case_summary(p_case_id number) return sys_refcursor;
    function file_statistics return sys_refcursor;
end package_reports;
/

create or replace package body package_reports as
    -- p_months = poslednych n mesiacov, null = vsetky hovory
    -- left join + podmienky v on -> aj operatori bez vybavenych hovorov (0)
    function rank_operators_by_calls(p_rank_limit number default 10, p_months number default null)
        return sys_refcursor is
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
                left join call_record c
                    on o.person_id = c.operator_id
                    and c.status = 'COMPLETED'
                    and (p_months is null or c.call_datetime >= add_months(systimestamp, -p_months))
                group by o.person_id, o.username
            )
            where dr <= p_rank_limit
            order by handled_calls desc, username;
        return v_cur;
    end rank_operators_by_calls;

    function unit_fault_summary(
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
            order by avg_resolution_duration_hours desc nulls last, fault_count desc;
        return v_cur;
    end unit_fault_summary;

    -- hovor patri do regionu skupiny operatora, ktory ho prijal
    -- p_year = len dany rok, null = vsetky roky
    function yearly_regional_call_load(p_year number default null) return sys_refcursor is
        v_cur sys_refcursor;
    begin
        open v_cur for
            select
                extract(year from c.call_datetime) as call_year,
                r.system_group_id,
                r.region as region_name,
                count(c.call_id) as total_calls,
                round(
                    count(c.call_id) * 100.0
                    / sum(count(c.call_id)) over (
                        partition by extract(year from c.call_datetime)
                    ),
                    2
                ) as call_percentage
            from call_record c
            join operator o on c.operator_id = o.person_id
            join system_group r on o.system_group_id = r.system_group_id
            where p_year is null or extract(year from c.call_datetime) = p_year
            group by
                extract(year from c.call_datetime),
                r.system_group_id,
                r.region
            order by call_year, call_percentage desc;
        return v_cur;
    end yearly_regional_call_load;

    -- p_unit_type = kod typu jednotky (AMB, FIRE, ...), null = vsetky typy
    function most_used_equipment(p_unit_type varchar2 default null) return sys_refcursor is
        v_cur sys_refcursor;
    begin
        open v_cur for
            select
                ut.name as unit_type,
                e.column_value as equipment_item,
                count(*) as usage_count
            from unit u
            join unit_type ut on u.unit_type_id = ut.unit_type_id
            cross join table(u.equipment) e
            where p_unit_type is null or ut.code = upper(p_unit_type)
            group by ut.name, e.column_value
            order by ut.name, usage_count desc;
        return v_cur;
    end most_used_equipment;

    -- pocet pripadov podla pocasia (JSON v CLOB stlpci weather_snapshot)
    -- p_type = CONDITION, TEMPERATURE alebo WIND
    -- p_step = sirka intervalu pre teplotu (°C) a vietor (km/h)
    function weather_distribution(p_type varchar2, p_step number default 10) return sys_refcursor is
        v_cur sys_refcursor;
    begin
        case upper(p_type)
            when 'CONDITION' then
                open v_cur for
                    select json_value(weather_snapshot, '$.condition') as weather,
                           count(*) as case_count
                    from case_file
                    where weather_snapshot is not null
                    group by json_value(weather_snapshot, '$.condition')
                    order by case_count desc;
            when 'TEMPERATURE' then
                open v_cur for
                    select range_from || ' - ' || (range_from + p_step) || ' °C' as weather,
                           count(*) as case_count
                    from (
                        select floor(json_value(weather_snapshot, '$.temp_c' returning number) / p_step) * p_step
                                   as range_from
                        from case_file
                        where weather_snapshot is not null
                    )
                    group by range_from
                    order by range_from;
            when 'WIND' then
                open v_cur for
                    select range_from || ' - ' || (range_from + p_step) || ' km/h' as weather,
                           count(*) as case_count
                    from (
                        select floor(json_value(weather_snapshot, '$.wind_kmh' returning number) / p_step) * p_step
                                   as range_from
                        from case_file
                        where weather_snapshot is not null
                    )
                    group by range_from
                    order by range_from;
            else
                package_errors.raise_app_error(
                        package_errors.c_err_check_violated,
                        'Type must be CONDITION, TEMPERATURE or WIND'
                );
        end case;
        return v_cur;
    end weather_distribution;

    -- priemerna dlzka nezmeskanych hovorov za poslednych p_months mesiacov
    function operator_average_call_duration(p_months number default 1) return sys_refcursor is
        v_cur sys_refcursor;
    begin
        open v_cur for
            select o.username,
                   round(avg(c.duration_seconds), 2) as avg_call_duration_seconds
            from operator o
            left join call_record c
                on o.person_id = c.operator_id
                and c.call_datetime >= add_months(systimestamp, -p_months)
                and c.status <> 'MISSED'
            group by o.username
            order by avg_call_duration_seconds nulls last, o.username;
        return v_cur;
    end operator_average_call_duration;

    -- row_number -> presne p_top pripadov (trvania su zaokruhlene na minuty, vela zhod)
    function longest_closed_cases(p_top number default 10) return sys_refcursor is
        v_cur sys_refcursor;
    begin
        open v_cur for
            select rn,
                   case_id,
                   created_by,
                   status,
                   opened_at,
                   closed_at,
                   round(
                       extract(day from (closed_at - opened_at)) * 24
                       + extract(hour from (closed_at - opened_at))
                       + extract(minute from (closed_at - opened_at)) / 60,
                       2
                   ) as duration_hours
            from (
                select
                    case_id,
                    created_by,
                    status,
                    opened_at,
                    closed_at,
                    row_number() over (
                        order by (closed_at - opened_at) desc, case_id
                    ) as rn
                from case_file
                where closed_at is not null
            )
            where rn <= p_top
            order by rn;
        return v_cur;
    end longest_closed_cases;

    -- zasah = vyslanie jednotky k pripadu (case_unit_assignment)
    -- rank -> pri zhode na hranici moze byt v roku viac ako p_top jednotiek
    -- p_year = len dany rok, null = vsetky roky
    function top_units_per_year(p_top number default 5, p_year number default null) return sys_refcursor is
        v_cur sys_refcursor;
    begin
        open v_cur for
            select assignment_year,
                   yearly_rank,
                   unit_id,
                   unit_type,
                   assignment_count
            from (
                select
                    extract(year from a.dispatched_at) as assignment_year,
                    rank() over (
                        partition by extract(year from a.dispatched_at)
                        order by count(*) desc
                    ) as yearly_rank,
                    u.unit_id,
                    ut.name as unit_type,
                    count(*) as assignment_count
                from case_unit_assignment a
                join unit u on a.unit_id = u.unit_id
                join unit_type ut on u.unit_type_id = ut.unit_type_id
                where p_year is null or extract(year from a.dispatched_at) = p_year
                group by
                    extract(year from a.dispatched_at),
                    u.unit_id,
                    ut.name
            )
            where yearly_rank <= p_top
            order by assignment_year, yearly_rank, unit_id;
        return v_cur;
    end top_units_per_year;

    -- p_months = poslednych n mesiacov, null = vsetky hovory
    function call_status_distribution(p_months number default null) return sys_refcursor is
        v_cur sys_refcursor;
    begin
        open v_cur for
            select
                status,
                count(*) as total_calls,
                round(
                    count(*) * 100.0
                    / sum(count(*)) over (),
                    2
                ) as call_percentage
            from call_record
            where p_months is null or call_datetime >= add_months(systimestamp, -p_months)
            group by status
            order by call_percentage desc;
        return v_cur;
    end call_status_distribution;

    function nearest_units(p_cases number default 10, p_top number default 3,
                           p_unit_type varchar2 default null) return sys_refcursor is
        v_cur sys_refcursor;
    begin
        open v_cur for
            with open_cases as (
                select case_id, opened_at, incident_location
                from case_file
                where status = 'OPEN'
                order by opened_at desc
                fetch first p_cases rows only
            ),
            distances as (
                select c.case_id, c.opened_at,
                       c.incident_location.to_string() as incident_position,
                       u.unit_id, t.code as unit_type,
                       u.last_position.to_string() as unit_position,
                       c.incident_location.distance_km(u.last_position) as distance_km
                from open_cases c
                cross join unit u
                join unit_type t on t.unit_type_id = u.unit_type_id
                where u.status = 'AVAILABLE'
                  and (p_unit_type is null or t.code = upper(p_unit_type))
            )
            select case_id, opened_at, incident_position, unit_rank,
                   unit_id, unit_type, unit_position, distance_km
            from (
                select d.*,
                       row_number() over (partition by case_id order by distance_km) as unit_rank
                from distances d
            )
            where unit_rank <= p_top
            order by opened_at desc, unit_rank;
        return v_cur;
    end nearest_units;

    function calls_per_period(p_months number default 12, p_group_by varchar2 default 'MONTH')
        return sys_refcursor is
        v_cur sys_refcursor;
        v_fmt varchar2(2);
    begin
        case upper(p_group_by)
            when 'MONTH' then v_fmt := 'MM';
            when 'DAY' then v_fmt := 'DD';
            else
                package_errors.raise_app_error(
                        package_errors.c_err_check_violated,
                        'Group by must be MONTH or DAY'
                );
        end case;

        open v_cur for
            select to_char(period, case v_fmt when 'MM' then 'YYYY-MM' else 'YYYY-MM-DD' end) as period,
                   call_count,
                   round(avg_duration_s) as avg_duration_s,
                   round(avg(call_count) over (order by period
                                               rows between 2 preceding and current row), 1) as moving_avg_3
            from (
                select trunc(call_datetime, v_fmt) as period,
                       count(*) as call_count,
                       avg(duration_seconds) as avg_duration_s
                from call_record
                where call_datetime >= add_months(trunc(sysdate, 'MM'), -p_months)
                group by trunc(call_datetime, v_fmt)
            )
            order by period;
        return v_cur;
    end calls_per_period;

    -- najvytazenejsia hodina pre kazdy den v tyzdni (pri zhode viac riadkov)
    -- day_no: 0 = pondelok .. 6 = nedela (nezavisle od nls nastaveni)
    function busiest_hours(p_months number default null) return sys_refcursor is
        v_cur sys_refcursor;
    begin
        open v_cur for
            select day_name, hour_of_day, call_count
            from (
                select day_no, day_name, hour_of_day, call_count,
                       rank() over (partition by day_no order by call_count desc) as hour_rank
                from (
                    select trunc(call_datetime) - trunc(call_datetime, 'IW') as day_no,
                           to_char(call_datetime, 'fmDay', 'nls_date_language=english') as day_name,
                           extract(hour from call_datetime) as hour_of_day,
                           count(*) as call_count
                    from call_record
                    where p_months is null or call_datetime >= add_months(systimestamp, -p_months)
                    group by trunc(call_datetime) - trunc(call_datetime, 'IW'),
                             to_char(call_datetime, 'fmDay', 'nls_date_language=english'),
                             extract(hour from call_datetime)
                )
            )
            where hour_rank = 1
            order by day_no, hour_of_day;
        return v_cur;
    end busiest_hours;

    -- prehlad jedneho pripadu, riadok pripadu sa nacita do recordu (%rowtype)
    function case_summary(p_case_id number) return sys_refcursor is
        v_case case_file%rowtype;
        v_cur sys_refcursor;
    begin
        select * into v_case from case_file where case_id = p_case_id;

        open v_cur for
            select v_case.case_id as case_id,
                   v_case.status as status,
                   v_case.opened_at as opened_at,
                   v_case.closed_at as closed_at,
                   (select count(*) from call_record where case_id = v_case.case_id) as call_count,
                   (select count(*) from case_unit_assignment where case_id = v_case.case_id) as unit_count,
                   (select count(*) from case_note where case_id = v_case.case_id) as note_count
            from dual;
        return v_cur;
    exception
        when no_data_found then
            package_errors.raise_app_error(
                    package_errors.c_err_not_found,
                    'Case ' || p_case_id || ' does not exist'
            );
    end case_summary;

    -- pocet a velkost suborov ulozenych v BLOB stlpcoch (fotky jednotiek a prilohy)
    function file_statistics return sys_refcursor is
        v_cur sys_refcursor;
    begin
        open v_cur for
            select file_source,
                   count(*) as file_count,
                   round(sum(dbms_lob.getlength(content)) / 1024, 1) as total_kb,
                   round(avg(dbms_lob.getlength(content)) / 1024, 1) as avg_kb,
                   round(max(dbms_lob.getlength(content)) / 1024, 1) as max_kb
            from (
                select 'UNIT PHOTO' as file_source, photo as content from unit where photo is not null
                union all
                select attachment_type, file_content from attachment
            )
            group by file_source
            order by total_kb desc;
        return v_cur;
    end file_statistics;

end package_reports;
/
