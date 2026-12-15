-- One row is one industry. The plain name is spelled in this one place.

select
    industry_code,
    industry_name,
    description
from (
    values
    (
        'NoDur',
        'Everyday consumer goods',
        'Food, clothing, and other goods people buy often.'
    ),
    (
        'Durbl',
        'Big-ticket consumer goods',
        'Cars, furniture, and other purchases a household can postpone.'
    ),
    (
        'Manuf',
        'Manufacturing',
        'Firms that make industrial goods.'
    ),
    (
        'Enrgy',
        'Energy',
        'Firms that produce and sell oil, gas, and related fuel.'
    ),
    (
        'Chems',
        'Chemicals',
        'Firms that make chemicals.'
    ),
    (
        'BusEq',
        'Business equipment',
        'Computers and related hardware.'
    ),
    (
        'Telcm',
        'Telephone and television',
        'Firms that transmit telephone and television signals.'
    ),
    (
        'Utils',
        'Utilities',
        'Firms that supply electricity, gas, or water.'
    ),
    (
        'Shops',
        'Retail and some services',
        'Stores and some of the services people buy in person.'
    ),
    (
        'Hlth',
        'Health care and drugs',
        'Health care firms and drug companies.'
    ),
    (
        'Money',
        'Finance',
        'Banks, insurers, and other financial firms.'
    ),
    (
        'Other',
        'Other',
        'Firms that do not fall in the other eleven groups.'
    )
) as industry (industry_code, industry_name, description)
