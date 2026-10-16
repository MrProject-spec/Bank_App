/*
This will reset table
*/
TRUNCATE TABLE accounts, users RESTART IDENTITY CASCADE;

INSERT INTO users (name, email, password, role)
VALUES
    ('Faker X', 'faker@gmail.com', '$argon2id$v=19$m=65536,t=3,p=4$tYXCASICettBgvpwB3Oz1A$Uwsz6UcbbcyicrOJZo7YnNiTW9S8Il0CKIQG7GLdY+4', 'admin'),
    ('Jane Smith', 'jane@example.com', '$argon2id$v=19$m=65536,t=3,p=4$tYXCASICettBgvpwB3Oz1A$Uwsz6UcbbcyicrOJZo7YnNiTW9S8Il0CKIQG7GLdY+4', 'user'),
    ('Bob Wilson', 'bob@example.com', '$argon2id$v=19$m=65536,t=3,p=4$tYXCASICettBgvpwB3Oz1A$Uwsz6UcbbcyicrOJZo7YnNiTW9S8Il0CKIQG7GLdY+4', 'user');

INSERT INTO accounts(user_id, account_name, currency, balance)
VALUES
    (1, 'Personal', 'EUR', 1500.00),
    (1, 'Savings',  'EUR', 5000.00),
    (2, 'Personal', 'USD', 2500.00),
    (2, 'Business', 'USD', 10000.00),
    (3, 'Personal', 'GBP', 750.00);


