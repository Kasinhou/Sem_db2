create or replace package package_reports as
    function rank_operators_by_calls(p_rank_limit number) return sys_refcursor;
    function unit_fault_summary(
        p_system_group_id number default null
    ) return sys_refcursor;
    function yearly_regional_call_load return sys_refcursor;
    function most_used_equipment return sys_refcursor;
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
end package_reports;
/
