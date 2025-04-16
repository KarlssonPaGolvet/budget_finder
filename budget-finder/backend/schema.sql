CREATE TABLE IF NOT EXISTS users(
    email TEXT PRIMARY KEY,
    username TEXT NOT NULL,
    password TEXT NOT NULL
);