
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

    -- jednoduche pocitanie vzdialenosti euklidovsky
    -- 1 stupen sirky je cca 111 320 m, stupen dlzky sa zuzuje podla cos(sirky)
    member function distance_km(p_other t_gps_position)
    return number
    is
        v_dy number;
        v_dx number;
    begin
        if p_other is null
           or self.latitude is null or self.longitude is null
           or p_other.latitude is null or p_other.longitude is null then
            return null;
        end if;

        v_dy := (p_other.latitude - self.latitude) * 111320;
        v_dx := (p_other.longitude - self.longitude) * 111320
                * cos((self.latitude + p_other.latitude) / 2 * acos(-1) / 180);

        return round(sqrt(v_dx * v_dx + v_dy * v_dy) / 1000, 3);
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
