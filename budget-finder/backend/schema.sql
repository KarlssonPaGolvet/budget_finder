CREATE TABLE IF NOT EXISTS users(
    email TEXT PRIMARY KEY,
    username TEXT NOT NULL,
    password TEXT NOT NULL
);

CREATE TABLE if NOT EXISTS logged_in_users(
    email TEXT PRIMARY KEY REFERENCES users(email) ON DELETE CASCADE,
    token TEXT NOT NULL
);
