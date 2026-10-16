DROP TABLE IF EXISTS transactions;
DROP TABLE IF EXISTS accounts;
DROP TABLE IF EXISTS users;

CREATE TABLE users(
    user_id BIGSERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    password TEXT NOT NULL,
    role VARCHAR(10) NOT NULL DEFAULT 'user',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    deleted_at TIMESTAMPTZ,
    CHECK (role IN ('user', 'admin'))
);

CREATE TABLE accounts(
    account_id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL,
    account_name VARCHAR(30) NOT NULL,
    currency CHAR(3) NOT NULL,
    balance NUMERIC(19,4) NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),


    FOREIGN KEY (user_id) REFERENCES users(user_id),

    CONSTRAINT positive_balance
        check (balance >= 0),

    CHECK (account_name IN ('Personal', 'Business','Savings')),
    CHECK (currency IN ('JPY', 'EUR','USD', 'GBP'))

);


CREATE TABLE transactions(
    transaction_id BIGSERIAL PRIMARY KEY,
    from_account BIGINT REFERENCES accounts(account_id), 
    to_account BIGINT REFERENCES accounts(account_id),
    transaction_type VARCHAR(20) NOT NULL,
    amount NUMERIC(19,4) NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CHECK (amount > 0),
    CHECK (
        (transaction_type = 'deposit'    AND from_account IS NULL     AND to_account IS NOT NULL) OR
        (transaction_type = 'withdrawal' AND from_account IS NOT NULL AND to_account IS NULL) OR
        (transaction_type = 'transfer'   AND from_account IS NOT NULL AND to_account IS NOT NULL
                                         AND from_account <> to_account)
    )
);