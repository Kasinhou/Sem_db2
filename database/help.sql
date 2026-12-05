--1. zoradiť jednotky podľa počtu porúch 
SELECT 
    u.unit_id, 
    u.status, 
    ut.name as unit_type, 
    sg.name as system_group, 
    count(f.fault_id) as fault_count
FROM unit u 
JOIN unit_type ut ON u.unit_type_id = ut.unit_type_id
JOIN system_group sg ON u.system_group_id = sg.system_group_id
LEFT JOIN fault_report f ON u.unit_id = f.unit_id
GROUP BY u.unit_id, u.status, ut.name, sg.name;
-- pridat aj priemernu dlzku opravy poruch
SELECT 
    u.unit_id, 
    u.status, 
    ut.name as unit_type, 
    sg.name as system_group, 
    count(f.fault_id) as fault_count,
    ROUND(AVG(CASE
        WHEN f.resolved_at IS NOT NULL THEN
            EXTRACT(DAY FROM (f.resolved_at - f.reported_at)) * 24
            + EXTRACT(HOUR FROM (f.resolved_at - f.reported_at))
            + EXTRACT(MINUTE FROM (f.resolved_at - f.reported_at)) / 60
    END), 2) as avg_resolution_duration_hours
FROM unit u
JOIN unit_type ut ON u.unit_type_id = ut.unit_type_id
JOIN system_group sg ON u.system_group_id = sg.system_group_id
LEFT JOIN fault_report f ON u.unit_id = f.unit_id
GROUP BY u.unit_id, u.status, ut.name, sg.name
ORDER BY avg_resolution_duration_hours DESC;

select * from fault_report;