create or replace package package_attachment as
    function list_case_attachments(p_case_id number) return sys_refcursor;

    procedure add_case_attachment(
        p_case_id number,
        p_uploaded_by number,
        p_attachment_type varchar2,
        p_file_content blob
    );

    procedure update_case_attachment(
        p_attachment_id number,
        p_attachment_type varchar2,
        p_file_content blob
    );

    procedure delete_case_attachment(p_attachment_id number);

    function get_file(p_attachment_id number) return blob;
end package_attachment;
/

create or replace package body package_attachment as
    procedure assert_case_exists(p_case_id number) is
        v_case_id number;
    begin
        select case_id
        into v_case_id
        from case_file
        where case_id = p_case_id;
    exception
        when no_data_found then
            package_errors.raise_app_error(
                package_errors.c_err_parent_missing,
                'Case ' || p_case_id || ' does not exist'
            );
    end assert_case_exists;

    function list_case_attachments(p_case_id number) return sys_refcursor is
        v_cur sys_refcursor;
    begin
        open v_cur for
            select attachment_id, entity_type, entity_id, attachment_type,
                   dbms_lob.getlength(file_content) as file_size_bytes, uploaded_by
            from attachment
            where entity_type = 'CASE_FILE'
              and entity_id = p_case_id
            order by attachment_id;
        return v_cur;
    end list_case_attachments;

    procedure add_case_attachment(
        p_case_id number,
        p_uploaded_by number,
        p_attachment_type varchar2,
        p_file_content blob
    ) is
    begin
        assert_case_exists(p_case_id);

        insert into attachment (
            entity_type, entity_id, uploaded_by, attachment_type, file_content
        )
        values (
            'CASE_FILE', p_case_id, p_uploaded_by, p_attachment_type, p_file_content
        );
    exception
        when package_errors.error_parent_missing then
            package_errors.raise_app_error(
                package_errors.c_err_parent_missing,
                'Case ' || p_case_id || ' or operator ' || p_uploaded_by || ' does not exist'
            );
        when package_errors.error_check_violated then
            package_errors.raise_app_error(
                package_errors.c_err_check_violated,
                'Attachment type must be PHOTO / INVOICE_SCAN / RECORDING / DOCUMENT'
            );
    end add_case_attachment;

    procedure update_case_attachment(
        p_attachment_id number,
        p_attachment_type varchar2,
        p_file_content blob
    ) is
    begin
        if p_file_content is null then
            update attachment
            set attachment_type = p_attachment_type
            where attachment_id = p_attachment_id
              and entity_type = 'CASE_FILE';
        else
            update attachment
            set attachment_type = p_attachment_type,
                file_content = p_file_content
            where attachment_id = p_attachment_id
              and entity_type = 'CASE_FILE';
        end if;

        if sql%rowcount = 0 then
            package_errors.raise_app_error(
                package_errors.c_err_not_found,
                'Case file attachment ' || p_attachment_id || ' does not exist'
            );
        end if;
    exception
        when package_errors.error_check_violated then
            package_errors.raise_app_error(
                package_errors.c_err_check_violated,
                'Attachment type must be PHOTO / INVOICE_SCAN / RECORDING / DOCUMENT'
            );
    end update_case_attachment;

    procedure delete_case_attachment(p_attachment_id number) is
    begin
        delete from attachment
        where attachment_id = p_attachment_id
          and entity_type = 'CASE_FILE';

        if sql%rowcount = 0 then
            package_errors.raise_app_error(
                package_errors.c_err_not_found,
                'Case file attachment ' || p_attachment_id || ' does not exist'
            );
        end if;
    end delete_case_attachment;

    -- obsah prilohy
    function get_file(p_attachment_id number) return blob is
        v_content blob;
    begin
        select file_content
        into v_content
        from attachment
        where attachment_id = p_attachment_id;

        return v_content;
    exception
        when no_data_found then
            package_errors.raise_app_error(
                package_errors.c_err_not_found,
                'Attachment ' || p_attachment_id || ' does not exist'
            );
    end get_file;
end package_attachment;
/
