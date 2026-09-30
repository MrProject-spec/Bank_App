/*
This will reset table
*/
TRUNCATE TABLE accounts, users RESTART IDENTITY CASCADE;

INSERT INTO users (name, email)
VALUES
    ('Faker X', 'faker@gmail.com'),
    ('Jane Smith', 'jane@example.com'),
    ('Bob Wilson', 'bob@example.com');

INSERT INTO accounts(user_id, account_name, currency, balance)
VALUES
    (1, 'Personal', 'EUR', 1500.00),
    (1, 'Savings',  'EUR', 5000.00),
    (2, 'Personal', 'USD', 2500.00),
    (2, 'Business', 'USD', 10000.00),
    (3, 'Personal', 'GBP', 750.00);


