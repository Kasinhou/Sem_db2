-- zmazanie vsetkych objektov projektu, aj nad ciastocne plnou db

declare
    procedure drop_object(p_sql varchar2) is
    begin
        execute immediate p_sql;
    exception
        -- ORA-00942 tabulka neexistuje, ORA-04043 objekt neexistuje, ORA-02289 sekvencia neexistuje
        when others then
            if sqlcode not in (-942, -4043, -2289) then
                raise;
            end if;
    end;
begin
    -- balicky
    drop_object('drop package package_reports');
    drop_object('drop package package_attachment');
    drop_object('drop package package_fault_report');
    drop_object('drop package package_case_note');
    drop_object('drop package package_case_unit_assignment');
    drop_object('drop package package_case_file');
    drop_object('drop package package_unit');
    drop_object('drop package package_unit_type');
    drop_object('drop package package_system_group');
    drop_object('drop package package_contact');
    drop_object('drop package package_call_record');
    drop_object('drop package package_operator');
    drop_object('drop package package_person');
    drop_object('drop package package_errors');

    -- tabulky (cascade constraints = netreba riesit poradie FK)
    drop_object('drop table case_note cascade constraints purge');
    drop_object('drop table attachment cascade constraints purge');
    drop_object('drop table call_record cascade constraints purge');
    drop_object('drop table case_unit_assignment cascade constraints purge');
    drop_object('drop table fault_report cascade constraints purge');
    drop_object('drop table case_file cascade constraints purge');
    drop_object('drop table contact cascade constraints purge');
    drop_object('drop table operator cascade constraints purge');
    drop_object('drop table unit cascade constraints purge');
    drop_object('drop table system_group cascade constraints purge');
    drop_object('drop table unit_type cascade constraints purge');
    drop_object('drop table personal_data cascade constraints purge');

    -- objektove typy a kolekcie (az po tabulkach, ktore ich pouzivaju)
    drop_object('drop type t_person force');
    drop_object('drop type t_gps_position force');
    drop_object('drop type t_equipment_tab force');
    drop_object('drop type t_phone_tab force');

    -- sekvencie
    drop_object('drop sequence seq_person');
    drop_object('drop sequence seq_unit_type');
    drop_object('drop sequence seq_system_group');
    drop_object('drop sequence seq_unit');
    drop_object('drop sequence seq_case_file');
    drop_object('drop sequence seq_fault_report');
    drop_object('drop sequence seq_call_record');
    drop_object('drop sequence seq_attachment');
    drop_object('drop sequence seq_case_note');
end;
/
