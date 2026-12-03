
-- vytvorenie celej DB v spravnom poradi (bez dat)
-- spustit v SQL Developeri cez "Run Script" (F5) alebo v SQL*Plus / SQLcl: @install.sql

@@schema.sql
@@constraints.sql
@@object_gps_position.sql
@@packages/package_errors.sql
@@object_person.sql
@@packages/package_person.sql
@@packages/package_operator.sql
@@packages/package_call_record.sql
