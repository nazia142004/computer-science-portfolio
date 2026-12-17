-- ============================================================================
-- SQL Library Database Management System - Relational Schema (SQLite)
-- Normalised to Third Normal Form (3NF) with explicit integrity constraints.
-- ============================================================================

PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS loans;
DROP TABLE IF EXISTS book_authors;
DROP TABLE IF EXISTS books;
DROP TABLE IF EXISTS authors;
DROP TABLE IF EXISTS categories;
DROP TABLE IF EXISTS members;

-- 1. Authors table
CREATE TABLE authors (
    author_id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL CHECK (LENGTH(TRIM(full_name)) > 0),
    country TEXT NOT NULL DEFAULT 'Unknown',
    birth_year INTEGER CHECK (birth_year IS NULL OR (birth_year >= 1000 AND birth_year <= 2025)),
    UNIQUE (full_name, country)
);

-- 2. Categories table
CREATE TABLE categories (
    category_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE CHECK (LENGTH(TRIM(name)) > 0),
    shelf_code TEXT NOT NULL UNIQUE CHECK (LENGTH(TRIM(shelf_code)) > 0)
);

-- 3. Books table
CREATE TABLE books (
    book_id INTEGER PRIMARY KEY AUTOINCREMENT,
    isbn TEXT NOT NULL UNIQUE CHECK (LENGTH(TRIM(isbn)) >= 10),
    title TEXT NOT NULL CHECK (LENGTH(TRIM(title)) > 0),
    category_id INTEGER NOT NULL,
    publication_year INTEGER NOT NULL CHECK (publication_year >= 1450 AND publication_year <= 2100),
    total_copies INTEGER NOT NULL CHECK (total_copies >= 1),
    available_copies INTEGER NOT NULL CHECK (available_copies >= 0),
    CHECK (available_copies <= total_copies),
    FOREIGN KEY (category_id) REFERENCES categories(category_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);

-- 4. Junction table resolving many-to-many relationship between books & authors
CREATE TABLE book_authors (
    book_id INTEGER NOT NULL,
    author_id INTEGER NOT NULL,
    author_order INTEGER NOT NULL DEFAULT 1 CHECK (author_order >= 1),
    PRIMARY KEY (book_id, author_id),
    FOREIGN KEY (book_id) REFERENCES books(book_id)
        ON UPDATE CASCADE
        ON DELETE CASCADE,
    FOREIGN KEY (author_id) REFERENCES authors(author_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);

-- 5. Library members table
CREATE TABLE members (
    member_id INTEGER PRIMARY KEY AUTOINCREMENT,
    membership_number TEXT NOT NULL UNIQUE CHECK (LENGTH(TRIM(membership_number)) >= 4),
    full_name TEXT NOT NULL CHECK (LENGTH(TRIM(full_name)) > 0),
    email TEXT NOT NULL UNIQUE CHECK (INSTR(email, '@') > 1),
    membership_status TEXT NOT NULL DEFAULT 'active'
        CHECK (membership_status IN ('active', 'suspended', 'expired')),
    joined_date TEXT NOT NULL DEFAULT (DATE('now'))
);

-- 6. Book loans table
CREATE TABLE loans (
    loan_id INTEGER PRIMARY KEY AUTOINCREMENT,
    book_id INTEGER NOT NULL,
    member_id INTEGER NOT NULL,
    loan_date TEXT NOT NULL DEFAULT (DATE('now')),
    due_date TEXT NOT NULL,
    return_date TEXT,
    status TEXT NOT NULL DEFAULT 'borrowed'
        CHECK (status IN ('borrowed', 'returned')),
    CHECK (DATE(due_date) >= DATE(loan_date)),
    CHECK (return_date IS NULL OR DATE(return_date) >= DATE(loan_date)),
    CHECK (
        (status = 'borrowed' AND return_date IS NULL)
        OR (status = 'returned' AND return_date IS NOT NULL)
    ),
    FOREIGN KEY (book_id) REFERENCES books(book_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,
    FOREIGN KEY (member_id) REFERENCES members(member_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);

-- Performance indexes on frequently queried foreign keys and filter columns
CREATE INDEX idx_books_category_id ON books(category_id);
CREATE INDEX idx_books_title ON books(title);
CREATE INDEX idx_book_authors_author_id ON book_authors(author_id);
CREATE INDEX idx_loans_book_id ON loans(book_id);
CREATE INDEX idx_loans_member_id ON loans(member_id);
CREATE INDEX idx_loans_status_due ON loans(status, due_date);
