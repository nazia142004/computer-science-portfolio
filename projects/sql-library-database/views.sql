-- ============================================================================
-- SQL Library Database Management System - Views
-- ============================================================================

PRAGMA foreign_keys = ON;

DROP VIEW IF EXISTS vw_overdue_loans;
DROP VIEW IF EXISTS vw_book_availability;
DROP VIEW IF EXISTS vw_member_loan_summary;

-- View 1: Current book availability with category and active loan count
CREATE VIEW vw_book_availability AS
SELECT
    b.book_id,
    b.isbn,
    b.title,
    c.name AS category_name,
    c.shelf_code,
    b.total_copies,
    b.available_copies,
    (b.total_copies - b.available_copies) AS checked_out_copies,
    CASE
        WHEN b.available_copies = 0 THEN 'Unavailable'
        WHEN b.available_copies = 1 THEN 'Last Copy'
        ELSE 'Available'
    END AS availability_status
FROM books AS b
INNER JOIN categories AS c ON c.category_id = b.category_id;

-- View 2: Currently overdue unreturned loans
CREATE VIEW vw_overdue_loans AS
SELECT
    l.loan_id,
    m.membership_number,
    m.full_name AS member_name,
    m.email AS member_email,
    b.isbn,
    b.title AS book_title,
    l.loan_date,
    l.due_date,
    CAST(JULIANDAY(DATE('now')) - JULIANDAY(l.due_date) AS INTEGER) AS days_overdue
FROM loans AS l
INNER JOIN members AS m ON m.member_id = l.member_id
INNER JOIN books AS b ON b.book_id = l.book_id
WHERE l.status = 'borrowed'
  AND DATE(l.due_date) < DATE('now');

-- View 3: Per-member borrowing history summary
CREATE VIEW vw_member_loan_summary AS
SELECT
    m.member_id,
    m.membership_number,
    m.full_name,
    m.membership_status,
    COUNT(l.loan_id) AS total_loans,
    SUM(CASE WHEN l.status = 'borrowed' THEN 1 ELSE 0 END) AS active_loans,
    SUM(CASE WHEN l.status = 'borrowed' AND DATE(l.due_date) < DATE('now') THEN 1 ELSE 0 END) AS overdue_loans
FROM members AS m
LEFT JOIN loans AS l ON l.member_id = m.member_id
GROUP BY m.member_id, m.membership_number, m.full_name, m.membership_status;
