
create or replace type body t_gps_position as
    constructor function t_gps_position(lat number, lon number)
    return self as result
    is
    begin
        self.latitude := lat;
        self.longitude := lon;
        self.recorded_at := systimestamp;
        return;
    end;

    -- TODO mozno dorobit neskor zatial null
    member function distance_km(p_other t_gps_position)
    return number
    is
    begin
        return null;
    end;

    member function to_string
    return varchar2
    is
    begin
        return to_char(self.latitude, 'FM990.000000') || ', '
               || to_char(self.longitude, 'FM990.000000');
    end;

    -- triedenie zo severu na juh, pri rovnakej sirke zo zapadu na vychod
    map member function sort_key
    return number
    is
    begin
        if self.latitude is null or self.longitude is null then
            return null;
        end if;
        return round((90 - self.latitude) * 1000000) * 1000000000
               + round((self.longitude + 180) * 1000000);
    end;
end;
/
