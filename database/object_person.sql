create or replace type t_person as object (
    rod_cislo char(11),
    name varchar2(20),
    surname varchar2(30),
    constructor function t_person(p_rod_cislo char)
    return self as result,
    member function get_age
    return number,
    member function get_sex
    return varchar2,
    member function get_full_name
    return varchar2,
    map member function sort_person
    return varchar2
);
/

create or replace type body t_person as
    constructor function t_person(p_rod_cislo char)
    return self as result
    is
    begin
        self.rod_cislo := p_rod_cislo;
        self.name := null;
        self.surname := null;
        return;
    end;
    
    member function get_age
    return number
    is
        dat_narodenia date;
        v_year number;
        v_month number;
    begin
        v_year := to_number(substr(self.rod_cislo, 1, 2));
        if v_year <= to_number(to_char(sysdate, 'YY')) then
            v_year := 2000 + v_year;
        else
            v_year := 1900 + v_year;
        end if;

        -- month for women
        v_month := mod(to_number(substr(self.rod_cislo, 3, 2)), 50);
        if v_month > 20 then
            v_month := v_month - 20;
        end if;

        dat_narodenia := to_date(
            v_year || '.' || v_month || '.' || substr(self.rod_cislo, 5, 2),
            'YYYY.MM.DD'
        );
        
        return floor(months_between(sysdate, dat_narodenia) / 12);
    exception
        -- rod_cislo does not contain a valid date of birth
        when others then
            package_errors.raise_app_error(
                    package_errors.c_err_check_violated,
                    'Invalid rod_cislo ' || self.rod_cislo
            );
    end;

    member function get_sex
    return varchar2
    is
    begin
        if to_number(substr(self.rod_cislo, 3, 2)) > 50 then
            return 'female';
        else
            return 'male';
        end if;
    exception
        -- month part of rod_cislo is not a number
        when value_error then
            package_errors.raise_app_error(
                    package_errors.c_err_check_violated,
                    'Invalid rod_cislo ' || self.rod_cislo
            );
    end;
    
    member function get_full_name
    return varchar2
    is
    begin
        return self.name||' '||self.surname;
    end;
    
    map member function sort_person
    return varchar2
    is
    begin
        return self.surname || ' ' || self.name;
        -- ak order tak davam -1,1,0
    end;
end;
/