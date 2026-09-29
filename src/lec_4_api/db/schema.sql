CREATE TABLE IF NOT EXISTS users(
    id BIGSERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS accounts(
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL,
    account_name VARCHAR(30) NOT NULL,
    currency CHAR(3) NOT NULL,
    balance NUMERIC(19,4) NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),


    FOREIGN KEY (user_id) REFERENCES users(id),

    CONSTRAINT positive_balance
        check (balance >= 0),

    CHECK (account_name IN ('Personal', 'Business','Savings')),
    CHECK (currency IN ('JPY', 'EUR','USD', 'GBP'))

);

/*
CREATE TABLE IF NOT EXISTS transfers(
    
)
*/