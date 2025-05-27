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
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_email, name)
);

CREATE TABLE IF NOT EXISTS budget_viewers (
    owner_email TEXT NOT NULL,
    budget_name TEXT NOT NULL,
    viewer_email TEXT NOT NULL REFERENCES users(email) ON DELETE CASCADE,

    FOREIGN KEY (owner_email, budget_name)
        REFERENCES budgets(user_email, name)
        ON DELETE CASCADE,

    UNIQUE (owner_email, budget_name, viewer_email)
);

CREATE TABLE IF NOT EXISTS budget_editors (
    owner_email TEXT NOT NULL,
    budget_name TEXT NOT NULL,
    editor_email TEXT NOT NULL REFERENCES users(email) ON DELETE CASCADE,

    FOREIGN KEY (owner_email, budget_name)
        REFERENCES budgets(user_email, name)
        ON DELETE CASCADE,

    UNIQUE (owner_email, budget_name, editor_email)
);

CREATE TABLE IF NOT EXISTS budget_elements (
    user_email TEXT NOT NULL,
    budget_name TEXT NOT NULL,
    name TEXT NOT NULL,
    path TEXT NOT NULL,
    parent_path TEXT,
    amount REAL NOT NULL DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'private' CHECK (status IN ('private', 'public')),

    PRIMARY KEY (user_email, budget_name, path),

    FOREIGN KEY (user_email, budget_name)
        REFERENCES budgets(user_email, name)
        ON DELETE CASCADE,

    FOREIGN KEY (user_email, budget_name, parent_path)
        REFERENCES budget_elements(user_email, budget_name, path)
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
    element_path TEXT NOT NULL,
    source_name TEXT NOT NULL,
    amount REAL NOT NULL,

    PRIMARY KEY (user_email, budget_name, element_path, source_name),

    FOREIGN KEY (user_email, budget_name, element_path)
        REFERENCES budget_elements(user_email, budget_name, path)
        ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS budget_reviews (
    owner_email TEXT NOT NULL,
    budget_name TEXT NOT NULL,
    reviewer_email TEXT NOT NULL REFERENCES users(email) ON DELETE CASCADE,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    rating INTEGER NOT NULL CHECK (rating BETWEEN 1 AND 5),
    text TEXT NOT NULL CHECK (length(text) <= 1000), -- 1000 characters max

    FOREIGN KEY (owner_email, budget_name)
        REFERENCES budgets(user_email, name)
        ON DELETE CASCADE,

    PRIMARY KEY (owner_email, budget_name, reviewer_email) -- one review per reviewer per budget
);

CREATE TABLE IF NOT EXISTS saved_budgets (
    user_email TEXT,
    original_owner_email TEXT,
    original_budget_name TEXT,
    saved_name TEXT,
    saved_at TEXT DEFAULT CURRENT_TIMESTAMP,
    snapshot_json TEXT,
    PRIMARY KEY (user_email, original_budget_name, original_owner_email)
);