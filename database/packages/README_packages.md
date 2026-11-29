# PL/SQL Packages - Application Data Layer

Python (`src/`) no longer sends SQL directly; it only calls these procedures and functions.

PL/SQL packages:

* Phone calls (`call_record`)
* Cases (`case`)
* Errors (`package_errors`) - a single package containing public constants
* Operators (`operator`)
* Persons (`person`)

## Deployment order:
You must create `pkg_errors` (the specification) before compiling the packages that reference it.