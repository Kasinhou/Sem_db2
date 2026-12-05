create or replace package package_reports as
    function rank_operators_by_calls(p_rank_limit number) return sys_refcursor;
    function unit_fault_summary(
        p_system_group_id number default null
    ) return sys_refcursor;
    function yearly_regional_call_load return sys_refcursor;
    function most_used_equipment return sys_refcursor;
    function weather_condition_distribution return sys_refcursor;
    function temperature_range_distribution return sys_refcursor;
    function wind_range_distribution return sys_refcursor;
    function operator_average_call_duration_last_month return sys_refcursor;
    function longest_closed_cases return sys_refcursor;
    function top_units_by_calls_per_year return sys_refcursor;
    function call_status_distribution return sys_refcursor;
    function nearest_units(p_cases number default 10, p_top number default 3,
                           p_unit_type varchar2 default null) return sys_refcursor;
    function calls_per_period(p_months number default 12, p_group_by varchar2 default 'MONTH')
        return sys_refcursor;
    function busiest_hours(p_months number default null, p_top number default 1) return sys_refcursor;
    function operator_card(p_operator_id number, p_months number default null) return sys_refcursor;
end package_reports;
/

create or replace package body package_reports as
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
                where lower(c.status) = 'completed'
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
            order by avg_resolution_duration_hours desc, fault_count desc;
        return v_cur;
    end unit_fault_summary;

    function yearly_regional_call_load return sys_refcursor is
        v_cur sys_refcursor;
    begin
        open v_cur for
            select
                extract(year from cast(c.call_datetime as date)) as call_year,
                r.system_group_id,
                r.region as region_name,
                count(c.call_id) as total_calls,
                round(
                    count(c.call_id) * 100.0
                    / nullif(
                        sum(count(c.call_id)) over (
                            partition by extract(
                                year from cast(c.call_datetime as date)
                            )
                        ),
                        0
                    ),
                    2
                ) as call_percentage
            from system_group r
            left join unit u on r.system_group_id = u.system_group_id
            left join call_record c on u.unit_id = c.unit_id
            group by
                extract(year from cast(c.call_datetime as date)),
                r.system_group_id,
                r.region
            order by call_year, call_percentage desc;
        return v_cur;
    end yearly_regional_call_load;

    function most_used_equipment return sys_refcursor is
        v_cur sys_refcursor;
    begin
        open v_cur for
            SELECT
                ut.name AS unit_type,
                e.column_value AS equipment_item,
                COUNT(*) AS usage_count
            FROM unit u
            JOIN unit_type ut ON u.unit_type_id = ut.unit_type_id
            CROSS JOIN TABLE(u.equipment) e
            GROUP BY ut.name, e.column_value
            ORDER BY ut.name, usage_count DESC;
        return v_cur;
    end most_used_equipment;

    function weather_condition_distribution return sys_refcursor is
        v_cur sys_refcursor;
    begin
        open v_cur for
            select jt.weather_condition,
                   count(*) as case_count
            from case_file f,
                 json_table(
                     f.weather_snapshot,
                     '$.condition[*]'
                     columns (
                         weather_condition varchar2(50) path '$'
                     )
                 ) jt
            group by jt.weather_condition
            order by case_count desc;
        return v_cur;
    end weather_condition_distribution;

    function temperature_range_distribution return sys_refcursor is
        v_cur sys_refcursor;
    begin
        open v_cur for
            select
                case
                    when jt.temp_c < 0 then 'Under 0 °C'
                    when jt.temp_c < 10 then '0 - 10 °C'
                    when jt.temp_c < 20 then '10 - 20 °C'
                    when jt.temp_c < 30 then '20 - 30 °C'
                    else 'Over 30 °C'
                end as temperature_range,
                count(*) as case_count
            from case_file f,
                 json_table(
                     f.weather_snapshot,
                     '$'
                     columns (
                         temp_c number path '$.temp_c'
                     )
                 ) jt
            group by
                case
                    when jt.temp_c < 0 then 'Under 0 °C'
                    when jt.temp_c < 10 then '0 - 10 °C'
                    when jt.temp_c < 20 then '10 - 20 °C'
                    when jt.temp_c < 30 then '20 - 30 °C'
                    else 'Over 30 °C'
                end
            order by min(jt.temp_c);
        return v_cur;
    end temperature_range_distribution;

    function wind_range_distribution return sys_refcursor is
        v_cur sys_refcursor;
    begin
        open v_cur for
            select
                case
                    when jt.wind_kmh < 10 then '0 - 10 km/h'
                    when jt.wind_kmh < 30 then '10 - 30 km/h'
                    when jt.wind_kmh < 50 then '30 - 50 km/h'
                    else 'Over 50 km/h'
                end as wind_range,
                count(*) as case_count
            from case_file f,
                 json_table(
                     f.weather_snapshot,
                     '$'
                     columns (
                         wind_kmh number path '$.wind_kmh'
                     )
                 ) jt
            group by
                case
                    when jt.wind_kmh < 10 then '0 - 10 km/h'
                    when jt.wind_kmh < 30 then '10 - 30 km/h'
                    when jt.wind_kmh < 50 then '30 - 50 km/h'
                    else 'Over 50 km/h'
                end
            order by min(jt.wind_kmh);
        return v_cur;
    end wind_range_distribution;

    function operator_average_call_duration_last_month return sys_refcursor is
        v_cur sys_refcursor;
    begin
        open v_cur for
            select o.username,
                   round(avg(c.duration_seconds), 2) as avg_call_duration_seconds
            from operator o
            left join call_record c
                on o.person_id = c.operator_id
                and c.call_datetime >= add_months(sysdate, -1)
                and lower(c.status) <> 'missed'
            group by o.username
            order by avg_call_duration_seconds nulls last, o.username;
        return v_cur;
    end operator_average_call_duration_last_month;

    function longest_closed_cases return sys_refcursor is
        v_cur sys_refcursor;
    begin
        open v_cur for
            select dr,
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
                    dense_rank() over (
                        order by (closed_at - opened_at) desc
                    ) as dr
                from case_file
                where closed_at is not null
            )
            where dr <= 10
            order by duration_hours desc;
        return v_cur;
    end longest_closed_cases;

    function top_units_by_calls_per_year return sys_refcursor is
        v_cur sys_refcursor;
    begin
        open v_cur for
            select call_year,
                   yearly_rank,
                   unit_id,
                   unit_type,
                   total_calls
            from (
                select
                    extract(year from cast(c.call_datetime as date)) as call_year,
                    dense_rank() over (
                        partition by extract(
                            year from cast(c.call_datetime as date)
                        )
                        order by count(c.call_id) desc
                    ) as yearly_rank,
                    u.unit_id,
                    ut.name as unit_type,
                    count(c.call_id) as total_calls
                from unit u
                join unit_type ut on u.unit_type_id = ut.unit_type_id
                join call_record c on u.unit_id = c.unit_id
                group by
                    extract(year from cast(c.call_datetime as date)),
                    u.unit_id,
                    ut.name
            )
            where yearly_rank <= 5
            order by call_year, yearly_rank, unit_id;
        return v_cur;
    end top_units_by_calls_per_year;

    function call_status_distribution return sys_refcursor is
        v_cur sys_refcursor;
    begin
        open v_cur for
            select
                c.status,
                count(c.call_id) as total_calls,
                round(
                    count(c.call_id) * 100.0
                    / sum(count(c.call_id)) over (),
                    2
                ) as call_percentage
            from call_record c
            group by c.status
            order by call_percentage desc;
        return v_cur;
    end call_status_distribution;


--  function nearest_units
    -- p_top najblizsich dostupnych jednotiek ku kazdemu z p_cases najnovsich otvorenych pripadov
    -- vzdialenost cez metodu t_gps_position.distance_km, poradie cez row_number
    -- p_unit_type = kod typu jednotky (AMB, FIRE, ...), null = vsetky typy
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


--  function calls_per_period
    -- pocet hovorov po mesiacoch / dnoch za poslednych p_months mesiacov
    -- moving_avg_3 = klzavy priemer cez aktualne a 2 predchadzajuce obdobia (window clause)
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


--  function busiest_hours
    -- p_top najvytazenejsich hodin pre kazdy den v tyzdni (rank, pri zhode viac riadkov)
    -- p_months = poslednych n mesiacov, null = vsetky hovory
    -- day_no: 0 = pondelok .. 6 = nedela (nezavisle od nls nastaveni)
    function busiest_hours(p_months number default null, p_top number default 1) return sys_refcursor is
        v_cur sys_refcursor;
    begin
        open v_cur for
            select day_name, hour_rank, hour_of_day, call_count, share_of_day_pct
            from (
                select day_no, day_name, hour_of_day, call_count,
                       rank() over (partition by day_no order by call_count desc) as hour_rank,
                       round(100 * call_count / sum(call_count) over (partition by day_no), 2) as share_of_day_pct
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
            where hour_rank <= p_top
            order by day_no, hour_rank, hour_of_day;
        return v_cur;
    end busiest_hours;


--  function operator_card
    -- suhrn jedneho operatora za poslednych p_months mesiacov (null = vsetko)
    -- udaje sa postupne naplnia do recordu a vrati sa ako jeden riadok
    function operator_card(p_operator_id number, p_months number default null) return sys_refcursor is
        type t_operator_card is record (
            username        operator.username%type,
            full_name       varchar2(51),
            group_name      system_group.name%type,
            call_count      number,
            completed_calls number,
            missed_calls    number,
            avg_duration_s  number,
            last_call       timestamp,
            case_count      number
        );
        v_card t_operator_card;
        v_from timestamp;
        v_cur  sys_refcursor;
    begin
        if p_months is not null then
            v_from := add_months(systimestamp, -p_months);
        end if;

        begin
            select o.username, p.name || ' ' || p.surname, g.name
            into v_card.username, v_card.full_name, v_card.group_name
            from operator o
            join personal_data p on p.person_id = o.person_id
            join system_group g on g.system_group_id = o.system_group_id
            where o.person_id = p_operator_id;
        exception
            when no_data_found then
                package_errors.raise_app_error(
                        package_errors.c_err_not_found,
                        'Operator ' || p_operator_id || ' does not exist'
                );
        end;

        select count(*),
               count(case when status = 'COMPLETED' then 1 end),
               count(case when status = 'MISSED' then 1 end),
               round(avg(duration_seconds)),
               max(call_datetime)
        into v_card.call_count, v_card.completed_calls, v_card.missed_calls,
             v_card.avg_duration_s, v_card.last_call
        from call_record
        where operator_id = p_operator_id
          and (v_from is null or call_datetime >= v_from);

        select count(*)
        into v_card.case_count
        from case_file
        where created_by = p_operator_id
          and (v_from is null or opened_at >= v_from);

        open v_cur for
            select v_card.username, v_card.full_name, v_card.group_name,
                   v_card.call_count, v_card.completed_calls, v_card.missed_calls,
                   v_card.avg_duration_s, v_card.last_call, v_card.case_count
            from dual;
        return v_cur;
    end operator_card;

end package_reports;
/
