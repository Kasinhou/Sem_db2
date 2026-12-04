# PL/SQL Packages - Application Data Layer

Python (`src/`) no longer sends SQL directly; it only calls these procedures and functions.

PL/SQL packages:

* Phone calls (`package_call_record`)
* Errors (`package_errors`) - a single package containing public constants
* Operators (`package_operator`)
* Persons (`package_person`)

## Deployment order:
You must create `package_errors` before compiling `t_person` and the packages that reference it.