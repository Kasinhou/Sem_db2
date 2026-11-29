-- Public constants for error codes


create or replace package package_errors as

    error_parent_missing exception;
    pragma exception_init(e_parent_missing, -2291);

    error_child_exists exception;
    pragma exception_init(e_child_exists, -2292);

    error_check_violated exception;
    pragma exception_init(e_check_violated, -2290);

end package_errors;
/