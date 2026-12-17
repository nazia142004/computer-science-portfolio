-- ============================================================================
-- SQL Library Database Management System - Synthetic Demonstration Data
-- IMPORTANT: All authors, books, members, and loans below are fictional,
-- explicitly created for educational demonstration and database testing.
-- ============================================================================

PRAGMA foreign_keys = ON;

-- Categories (Synthetic Demo Shelves)
INSERT INTO categories (category_id, name, shelf_code) VALUES
(1, 'Algorithms & Data Structures', 'CS-A1'),
(2, 'Database Systems', 'CS-B2'),
(3, 'Software Engineering', 'CS-C3'),
(4, 'Computer Networks', 'CS-D4'),
(5, 'Web Technologies', 'CS-E5');

-- Authors (Fictional / Synthetic Demonstration Authors)
INSERT INTO authors (author_id, full_name, country, birth_year) VALUES
(1, 'Dr. Elena Vance (Synthetic)', 'Germany', 1978),
(2, 'Prof. Lukas Weber (Synthetic)', 'Germany', 1972),
(3, 'Dr. Priya Nair (Synthetic)', 'India', 1983),
(4, 'Marcus Lindqvist (Synthetic)', 'Sweden', 1980),
(5, 'Hannah Okafor (Synthetic)', 'United Kingdom', 1987),
(6, 'Kenji Takahashi (Synthetic)', 'Japan', 1976);

-- Books (Fictional ISBNs prefixed with 978-0-000 for synthetic identification)
INSERT INTO books (book_id, isbn, title, category_id, publication_year, total_copies, available_copies) VALUES
(1, '978-0-000-00101-1', 'Practical Graph Algorithms (Synthetic Demo)', 1, 2022, 4, 2),
(2, '978-0-000-00102-8', 'Relational Schema Design in Practice (Synthetic Demo)', 2, 2023, 3, 1),
(3, '978-0-000-00103-5', 'Clean Modular Testing Patterns (Synthetic Demo)', 3, 2021, 5, 4),
(4, '978-0-000-00104-2', 'TCP/IP & Campus Network Architecture (Synthetic Demo)', 4, 2020, 2, 0),
(5, '978-0-000-00105-9', 'Accessible Frontend Engineering (Synthetic Demo)', 5, 2024, 3, 3),
(6, '978-0-000-00106-6', 'SQL Query Optimisation Workbook (Synthetic Demo)', 2, 2023, 2, 1),
(7, '978-0-000-00107-3', 'Distributed Systems Fundamentals (Synthetic Demo)', 4, 2022, 3, 2);

-- Many-to-many book-author mappings (including co-authored titles)
INSERT INTO book_authors (book_id, author_id, author_order) VALUES
(1, 1, 1),
(1, 4, 2),
(2, 2, 1),
(2, 3, 2),
(3, 5, 1),
(4, 6, 1),
(5, 5, 1),
(5, 1, 2),
(6, 2, 1),
(7, 6, 1),
(7, 3, 2);

-- Library Members (Synthetic Demo Accounts)
INSERT INTO members (member_id, membership_number, full_name, email, membership_status, joined_date) VALUES
(1, 'MEM-2026-001', 'Demo Student Alpha', 'alpha.demo@example.invalid', 'active', DATE('now', '-180 days')),
(2, 'MEM-2026-002', 'Demo Student Beta', 'beta.demo@example.invalid', 'active', DATE('now', '-140 days')),
(3, 'MEM-2026-003', 'Demo Student Gamma', 'gamma.demo@example.invalid', 'active', DATE('now', '-95 days')),
(4, 'MEM-2026-004', 'Demo Student Delta', 'delta.demo@example.invalid', 'suspended', DATE('now', '-300 days')),
(5, 'MEM-2026-005', 'Demo Student Epsilon', 'epsilon.demo@example.invalid', 'active', DATE('now', '-30 days'));

-- Loans (Includes historical returned loans, active on-time loans, and overdue loans)
-- Note: available_copies in books matches (total_copies - active 'borrowed' loans).
INSERT INTO loans (loan_id, book_id, member_id, loan_date, due_date, return_date, status) VALUES
-- Returned historical loans
(1, 1, 1, DATE('now', '-60 days'), DATE('now', '-46 days'), DATE('now', '-48 days'), 'returned'),
(2, 2, 1, DATE('now', '-55 days'), DATE('now', '-41 days'), DATE('now', '-40 days'), 'returned'),
(3, 3, 2, DATE('now', '-50 days'), DATE('now', '-36 days'), DATE('now', '-38 days'), 'returned'),
(4, 4, 3, DATE('now', '-45 days'), DATE('now', '-31 days'), DATE('now', '-31 days'), 'returned'),
(5, 1, 2, DATE('now', '-40 days'), DATE('now', '-26 days'), DATE('now', '-27 days'), 'returned'),
(6, 6, 1, DATE('now', '-35 days'), DATE('now', '-21 days'), DATE('now', '-22 days'), 'returned'),

-- Active OVERDUE loans (due_date < current date, status = 'borrowed')
(7, 1, 3, DATE('now', '-25 days'), DATE('now', '-11 days'), NULL, 'borrowed'),
(8, 2, 4, DATE('now', '-22 days'), DATE('now', '-8 days'), NULL, 'borrowed'),
(9, 4, 2, DATE('now', '-19 days'), DATE('now', '-5 days'), NULL, 'borrowed'),

-- Active ON-TIME loans (due_date >= current date, status = 'borrowed')
(10, 1, 1, DATE('now', '-5 days'), DATE('now', '+9 days'), NULL, 'borrowed'),
(11, 2, 2, DATE('now', '-4 days'), DATE('now', '+10 days'), NULL, 'borrowed'),
(12, 3, 1, DATE('now', '-3 days'), DATE('now', '+11 days'), NULL, 'borrowed'),
(13, 4, 1, DATE('now', '-2 days'), DATE('now', '+12 days'), NULL, 'borrowed'),
(14, 6, 3, DATE('now', '-2 days'), DATE('now', '+12 days'), NULL, 'borrowed'),
(15, 7, 2, DATE('now', '-1 day'), DATE('now', '+13 days'), NULL, 'borrowed');
