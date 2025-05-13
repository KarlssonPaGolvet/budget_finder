CREATE TABLE IF NOT EXISTS users(
    email TEXT PRIMARY KEY,
    username TEXT NOT NULL,
    password TEXT NOT NULL
);

CREATE TABLE if NOT EXISTS logged_in_users(
    email TEXT PRIMARY KEY REFERENCES users(email) ON DELETE CASCADE,
    token TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS budgets (
    user_email TEXT NOT NULL REFERENCES users(email) ON DELETE CASCADE,
    name TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'private' CHECK (status IN ('private', 'public')),
    UNIQUE(user_email, name)
);

CREATE TABLE IF NOT EXISTS budget_elements (
    user_email TEXT NOT NULL,
    budget_name TEXT NOT NULL,
    name TEXT NOT NULL,
    amount REAL NOT NULL DEFAULT 0,
    parent_name TEXT,
    status TEXT NOT NULL DEFAULT 'private' CHECK (status IN ('private', 'public')),

    PRIMARY KEY (user_email, budget_name, name),

    FOREIGN KEY (user_email, budget_name)
        REFERENCES budgets(user_email, name)
        ON DELETE CASCADE,

    FOREIGN KEY (user_email, budget_name, parent_name)
        REFERENCES budget_elements(user_email, budget_name, name)
        ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS budget_keywords (
    user_email TEXT NOT NULL,
    budget_name TEXT NOT NULL,
    keyword TEXT NOT NULL,

    FOREIGN KEY (user_email, budget_name)
        REFERENCES budgets(user_email, name)
        ON DELETE CASCADE,

    UNIQUE (user_email, budget_name, keyword), -- avoid duplicates

    CHECK (length(keyword) > 0) -- optional: ensure not empty
);

CREATE TABLE IF NOT EXISTS income_sources (
    user_email TEXT NOT NULL,
    budget_name TEXT NOT NULL,
    element_name TEXT NOT NULL,
    source_name TEXT NOT NULL,
    amount REAL NOT NULL,

    PRIMARY KEY (user_email, budget_name, element_name, source_name),

    FOREIGN KEY (user_email, budget_name, element_name)
        REFERENCES budget_elements(user_email, budget_name, name)
        ON DELETE CASCADE
);
