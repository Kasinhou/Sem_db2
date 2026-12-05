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
end package_reports;
/
