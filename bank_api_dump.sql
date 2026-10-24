--
-- PostgreSQL database dump
--

\restrict bus8P54TfB4wjNXb8a4ophfXplxmvZWnugr0nGLp7Cgw04eto2ekFnCPB85oSh9

-- Dumped from database version 18.6
-- Dumped by pg_dump version 18.6

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: accounts; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.accounts (
    account_id bigint NOT NULL,
    user_id bigint NOT NULL,
    account_name character varying(30) NOT NULL,
    currency character(3) NOT NULL,
    balance numeric(19,4) DEFAULT 0 NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT accounts_account_name_check CHECK (((account_name)::text = ANY ((ARRAY['Personal'::character varying, 'Business'::character varying, 'Savings'::character varying])::text[]))),
    CONSTRAINT accounts_currency_check CHECK ((currency = ANY (ARRAY['JPY'::bpchar, 'EUR'::bpchar, 'USD'::bpchar, 'GBP'::bpchar]))),
    CONSTRAINT positive_balance CHECK ((balance >= (0)::numeric))
);


ALTER TABLE public.accounts OWNER TO postgres;

--
-- Name: accounts_account_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.accounts_account_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.accounts_account_id_seq OWNER TO postgres;

--
-- Name: accounts_account_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.accounts_account_id_seq OWNED BY public.accounts.account_id;


--
-- Name: transactions; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.transactions (
    transaction_id bigint NOT NULL,
    from_account bigint,
    to_account bigint,
    transaction_type character varying(20) NOT NULL,
    amount numeric(19,4) DEFAULT 0 NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT transactions_amount_check CHECK ((amount > (0)::numeric)),
    CONSTRAINT transactions_check CHECK (((((transaction_type)::text = 'deposit'::text) AND (from_account IS NULL) AND (to_account IS NOT NULL)) OR (((transaction_type)::text = 'withdrawal'::text) AND (from_account IS NOT NULL) AND (to_account IS NULL)) OR (((transaction_type)::text = 'transfer'::text) AND (from_account IS NOT NULL) AND (to_account IS NOT NULL) AND (from_account <> to_account))))
);


ALTER TABLE public.transactions OWNER TO postgres;

--
-- Name: transactions_transaction_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.transactions_transaction_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.transactions_transaction_id_seq OWNER TO postgres;

--
-- Name: transactions_transaction_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.transactions_transaction_id_seq OWNED BY public.transactions.transaction_id;


--
-- Name: users; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.users (
    user_id bigint NOT NULL,
    name character varying(100) NOT NULL,
    email character varying(255) NOT NULL,
    password character varying(100) NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    role character varying(10) DEFAULT 'user'::character varying NOT NULL,
    deleted_at timestamp with time zone,
    CONSTRAINT users_password_check CHECK ((char_length((password)::text) >= 8)),
    CONSTRAINT users_role_check CHECK (((role)::text = ANY ((ARRAY['user'::character varying, 'admin'::character varying])::text[])))
);


ALTER TABLE public.users OWNER TO postgres;

--
-- Name: users_user_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.users_user_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.users_user_id_seq OWNER TO postgres;

--
-- Name: users_user_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.users_user_id_seq OWNED BY public.users.user_id;


--
-- Name: accounts account_id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.accounts ALTER COLUMN account_id SET DEFAULT nextval('public.accounts_account_id_seq'::regclass);


--
-- Name: transactions transaction_id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.transactions ALTER COLUMN transaction_id SET DEFAULT nextval('public.transactions_transaction_id_seq'::regclass);


--
-- Name: users user_id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.users ALTER COLUMN user_id SET DEFAULT nextval('public.users_user_id_seq'::regclass);


--
-- Data for Name: accounts; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.accounts (account_id, user_id, account_name, currency, balance, created_at) FROM stdin;
1	1	Personal	JPY	900.0000	2026-10-04 13:39:13.700415+02
2	1	Savings	JPY	100.0000	2026-10-04 13:39:32.903167+02
4	2	Savings	JPY	0.0000	2026-10-10 17:41:05.298804+02
3	2	Personal	JPY	100.0000	2026-10-10 17:38:15.664412+02
\.


--
-- Data for Name: transactions; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.transactions (transaction_id, from_account, to_account, transaction_type, amount, created_at) FROM stdin;
1	\N	2	deposit	100.0000	2026-10-11 14:36:52.521352+02
\.


--
-- Data for Name: users; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.users (user_id, name, email, password, created_at, role, deleted_at) FROM stdin;
1	string	user@example.com	$argon2id$v=19$m=65536,t=3,p=4$EYlA0ngsjfvAcYFCVeBZXw$ThM1ymuMZdd5+ri5rDeY4vYbaNmzqOxWq8ODLIZ4Y3E	2026-10-04 13:33:20.871514+02	user	\N
2	string	user1@example.com	$argon2id$v=19$m=65536,t=3,p=4$7lyPel3b3oLmJSo2zYBoLA$gmol5yEVBrBiO+9LIXFqCVqf5OIWsh3kZqrni2ynT3M	2026-10-04 21:25:12.862756+02	admin	\N
3	josh	josh@example.com	$argon2id$v=19$m=65536,t=3,p=4$0TW+pY6nrNEtyISB+f9WXA$wUYT/xSfJhqVXV72mTd8nKq4fDAsBTu365r/k+4x9Rc	2026-10-10 21:19:45.38502+02	user	\N
5	Miiimi	john@example.com	$argon2id$v=19$m=65536,t=3,p=4$bvISLuujsExTphQiHbm/9Q$89PmFxbiRWYxLT8sTZ2qrIhkIgD6c3lVgchnA/P4yW8	2026-10-12 22:31:35.513775+02	user	\N
\.


--
-- Name: accounts_account_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.accounts_account_id_seq', 4, true);


--
-- Name: transactions_transaction_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.transactions_transaction_id_seq', 1, true);


--
-- Name: users_user_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.users_user_id_seq', 118, true);


--
-- Name: accounts accounts_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.accounts
    ADD CONSTRAINT accounts_pkey PRIMARY KEY (account_id);


--
-- Name: transactions transactions_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.transactions
    ADD CONSTRAINT transactions_pkey PRIMARY KEY (transaction_id);


--
-- Name: users users_email_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_email_key UNIQUE (email);


--
-- Name: users users_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_pkey PRIMARY KEY (user_id);


--
-- Name: accounts accounts_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.accounts
    ADD CONSTRAINT accounts_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(user_id);


--
-- Name: transactions transactions_from_account_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.transactions
    ADD CONSTRAINT transactions_from_account_fkey FOREIGN KEY (from_account) REFERENCES public.accounts(account_id);


--
-- Name: transactions transactions_to_account_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.transactions
    ADD CONSTRAINT transactions_to_account_fkey FOREIGN KEY (to_account) REFERENCES public.accounts(account_id);


--
-- PostgreSQL database dump complete
--

\unrestrict bus8P54TfB4wjNXb8a4ophfXplxmvZWnugr0nGLp7Cgw04eto2ekFnCPB85oSh9

