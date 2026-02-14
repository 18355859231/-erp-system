zzh@zzh:~$ docker start erp-api-postgres
erp-api-postgres
zzh@zzh:~$ docker exec -it erp-api-postgres bash
f083815d7fb0:/# psql -U postgres
psql (15.5)
Type "help" for help.

postgres=# x \l
                                                List of databases
   Name    |  Owner   | Encoding |  Collate   |   Ctype    | ICU Locale | Locale Provider |   Access privileges
-----------+----------+----------+------------+------------+------------+-----------------+-----------------------
 erp_api   | api      | UTF8     | en_US.utf8 | en_US.utf8 |            | libc            | =Tc/api              +
           |          |          |            |            |            |                 | api=CTc/api
 postgres  | postgres | UTF8     | en_US.utf8 | en_US.utf8 |            | libc            |
 template0 | postgres | UTF8     | en_US.utf8 | en_US.utf8 |            | libc            | =c/postgres          +
           |          |          |            |            |            |                 | postgres=CTc/postgres
 template1 | postgres | UTF8     | en_US.utf8 | en_US.utf8 |            | libc            | =c/postgres          +
           |          |          |            |            |            |                 | postgres=CTc/postgres
(4 rows)

postgres-# \c erp_api
You are now connected to database "erp_api" as user "postgres".
erp_api-# \dt
            List of relations
 Schema |      Name      | Type  | Owner
--------+----------------+-------+-------
 public | t_category     | table | api
 public | t_customer     | table | api
 public | t_employee     | table | api
 public | t_order        | table | api
 public | t_order_detail | table | api
 public | t_product      | table | api
 public | t_purchase     | table | api
 public | t_shipper      | table | api
 public | t_supplier     | table | api
(9 rows)

erp_api-# \d t_category
                              Table "public.t_category"
  Column   |          Type          | Collation | Nullable |         Default
-----------+------------------------+-----------+----------+-------------------------
 id        | character varying(10)  |           | not null |
 name      | character varying(255) |           |          | NULL::character varying
 parent_id | character varying(10)  |           |          |
 level     | smallint               |           |          |
Indexes:
    "t_category_pkey" PRIMARY KEY, btree (id)

erp_api-# \d t_customer
                                    Table "public.t_customer"
  Column  |          Type          | Collation | Nullable |               Default       
----------+------------------------+-----------+----------+--------------------------------------
 id       | integer                |           | not null | nextval('customer_id_seq'::regclass)
 name     | character varying(255) |           | not null |
 contact  | character varying(100) |           |          | NULL::character varying
 province | character varying(50)  |           |          | NULL::character varying
 city     | character varying(50)  |           |          | NULL::character varying
 address  | character varying(255) |           |          | NULL::character varying
 region   | character varying(20)  |           |          | NULL::character varying
 phone    | character varying(30)  |           |          | NULL::character varying
Indexes:
    "t_customer_pkey" PRIMARY KEY, btree (id)

erp_api-# \d t_employee
                              Table "public.t_employee"
   Column   |          Type          | Collation | Nullable |         Default
------------+------------------------+-----------+----------+-------------------------
 id         | character varying(10)  |           | not null |
 name       | character varying(100) |           | not null |
 title      | character varying(30)  |           |          |
 gender     | character varying(5)   |           |          |
 birth_date | date                   |           |          |
 hire_date  | date                   |           |          |
 region     | character varying(20)  |           |          | NULL::character varying
 phone      | character varying(30)  |           |          | NULL::character varying
 photo      | character varying(100) |           |          | NULL::character varying
Indexes:
    "t_employee_pkey" PRIMARY KEY, btree (id)
    "idx_gender" btree (gender)
    "idx_region" btree (region)
    "idx_title" btree (title)

erp_api-# \d t_order
                                     Table "public.t_order"
     Column      |            Type             | Collation | Nullable |         Default 
-----------------+-----------------------------+-----------+----------+-------------------------
 id              | character varying(20)       |           | not null |
 customer_id     | integer                     |           | not null |
 employee_id     | character varying(10)       |           |          | NULL::character varying
 order_date      | timestamp without time zone |           |          |
 arrival_date    | timestamp without time zone |           |          |
 ship_date       | timestamp without time zone |           |          |
 shipper_id      | integer                     |           |          |
 tracking_number | character varying(50)       |           |          |
 freight         | numeric(10,2)               |           |          |
 contact         | character varying(100)      |           |          | NULL::character varying
 phone           | character varying(30)       |           |          | NULL::character varying
 ship_address    | character varying(255)      |           |          | NULL::character varying
 ship_province   | character varying(20)       |           |          |
 ship_city       | character varying(50)       |           |          | NULL::character varying
 ship_region     | character varying(20)       |           |          | NULL::character varying
Indexes:
    "t_order_pkey" PRIMARY KEY, btree (id)
    "idx_customer" btree (customer_id)
    "idx_employee" btree (employee_id)
    "idx_province" btree (ship_province)
    "idx_shipper" btree (shipper_id)

erp_api-# \d t_order_detail
                                        Table "public.t_order_detail"
      Column       |         Type          | Collation | Nullable |                 Default
-------------------+-----------------------+-----------+----------+------------------------------------------
 id                | integer               |           | not null | nextval('order_detail_id_seq'::regclass)
 order_id          | character varying(20) |           | not null |
 product_id        | integer               |           | not null |
 unit_price        | numeric(10,2)         |           |          | NULL::numeric
 actual_unit_price | numeric(10,2)         |           |          | NULL::numeric
 quantity          | integer               |           |          |
 discount          | numeric(10,2)         |           |          | NULL::numeric
Indexes:
    "t_order_detail_pkey" PRIMARY KEY, btree (id)
    "idx_order" btree (order_id)
    "idx_product" btree (product_id)
    "uni_order_product" UNIQUE, btree (order_id, product_id)

erp_api-# \d t_product
                                  Table "public.t_product"
      Column       |          Type          | Collation | Nullable |         Default    
-------------------+------------------------+-----------+----------+-------------------------
 id                | integer                |           | not null |
 brand             | character varying(255) |           |          |
 name              | character varying(255) |           | not null |
 category_id       | character varying(10)  |           |          | NULL::character varying
 bar_code          | character varying(50)  |           |          |
 quantity_per_unit | character varying(50)  |           |          |
 unit_price        | numeric(10,2)          |           |          |
 units_in_stock    | bigint                 |           |          |
 units_sell        | integer                |           |          |
 units_total       | integer                |           |          |
 photo             | character varying(255) |           |          | NULL::character varying
 photo_url         | character varying(255) |           |          | NULL::character varying
Indexes:
    "t_product_pkey" PRIMARY KEY, btree (id)
    "idx_brand" btree (brand)
    "idx_category" btree (category_id)

erp_api-# \d t_purchase
                                  Table "public.t_purchase"
       Column        |  Type   | Collation | Nullable |               Default           
---------------------+---------+-----------+----------+--------------------------------------
 id                  | integer |           | not null | nextval('purchase_id_seq'::regclass)
 product_id          | integer |           |          |
 supplier_id         | integer |           |          |
 purchase_unit_price | integer |           |          |
 amount              | integer |           |          |
 purchase_date       | date    |           |          |
Indexes:
    "t_purchase_pkey" PRIMARY KEY, btree (id)

erp_api-# \d t_shipper
                                       Table "public.t_shipper"
 Column |          Type          | Collation | Nullable |                   Default     
--------+------------------------+-----------+----------+----------------------------------------------
 id     | integer                |           | not null | nextval('shipper_id_seq'::regclass)
 name   | character varying(100) |           | not null |
 phone  | character varying(30)  |           |          | 'NULL::character varying'::character varying
Indexes:
    "t_shipper_pkey" PRIMARY KEY, btree (id)

erp_api-# \d t_supplier
                                    Table "public.t_supplier"
  Column  |          Type          | Collation | Nullable |               Default       
----------+------------------------+-----------+----------+--------------------------------------
 id       | bigint                 |           | not null | nextval('supplier_id_seq'::regclass)
 name     | character varying(50)  |           | not null |
 address  | character varying(100) |           |          |
 province | character varying(50)  |           |          |
 city     | character varying(15)  |           |          |
 region   | character varying(15)  |           |          |
 contact  | character varying(50)  |           |          |
 phone    | character varying(24)  |           |          |
Indexes:
    "t_supplier_pkey" PRIMARY KEY, btree (id)

erp_api-#