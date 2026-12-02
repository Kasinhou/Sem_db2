create or replace package package_errors as
    -- Custom application error codes
    c_err_duplicate_value   constant number := -20010;
    c_err_parent_missing   constant number := -20011;
    c_err_not_found        constant number := -20012;
    c_err_child_exists     constant number := -20013;
    c_err_check_violated   constant number := -20014;

    -- Oracle exceptions
    error_parent_missing   exception;
    pragma exception_init(error_parent_missing, -2291);

    error_child_exists     exception;
    pragma exception_init(error_child_exists, -2292);

    error_check_violated   exception;
    pragma exception_init(error_check_violated, -2290);

    -- helper to raise a standardized application error
    procedure raise_app_error(
        p_code    in number,
        p_message in varchar2
    );
end package_errors;
/


create or replace package body package_errors as

    procedure raise_app_error(
        p_code    in number,
        p_message in varchar2
    ) is
    begin
        raise_application_error(p_code, p_message);
    end raise_app_error;

end package_errors;
/
