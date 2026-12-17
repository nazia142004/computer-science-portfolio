-- ============================================================================
-- SQL Library Database Management System - Analytical & Operational Queries
-- Demonstrates SELECT, INNER JOIN, LEFT JOIN, GROUP BY, HAVING, Aggregates,
-- Subqueries, Common Table Expressions (CTEs), and Views.
-- ============================================================================

-- Q1: Books with concatenated authors and category (INNER JOIN + GROUP_CONCAT)
SELECT
    b.isbn,
    b.title,
    c.name AS category,
    GROUP_CONCAT(a.full_name, '; ') AS authors,
    b.available_copies || '/' || b.total_copies AS availability
FROM books AS b
INNER JOIN categories AS c ON c.category_id = b.category_id
INNER JOIN book_authors AS ba ON ba.book_id = b.book_id
INNER JOIN authors AS a ON a.author_id = ba.author_id
GROUP BY b.book_id, b.isbn, b.title, c.name, b.available_copies, b.total_copies
ORDER BY b.title ASC;

-- Q2: Book availability analysis using view
SELECT
    title,
    category_name,
    shelf_code,
    total_copies,
    available_copies,
    checked_out_copies,
    availability_status
FROM vw_book_availability
ORDER BY available_copies ASC, title ASC;

-- Q3: Overdue books identification (View + INNER JOIN)
SELECT
    loan_id,
    membership_number,
    member_name,
    book_title,
    loan_date,
    due_date,
    days_overdue
FROM vw_overdue_loans
ORDER BY days_overdue DESC;

-- Q4: Most frequently borrowed books (LEFT JOIN + GROUP BY + HAVING + COUNT)
SELECT
    b.book_id,
    b.title,
    c.name AS category,
    COUNT(l.loan_id) AS total_borrow_count,
    SUM(CASE WHEN l.status = 'borrowed' THEN 1 ELSE 0 END) AS currently_borrowed
FROM books AS b
INNER JOIN categories AS c ON c.category_id = b.category_id
LEFT JOIN loans AS l ON l.book_id = b.book_id
GROUP BY b.book_id, b.title, c.name
HAVING COUNT(l.loan_id) >= 1
ORDER BY total_borrow_count DESC, b.title ASC;

-- Q5: Member borrowing history & zero-loan members (LEFT JOIN + CTE)
WITH member_activity AS (
    SELECT
        m.member_id,
        m.membership_number,
        m.full_name,
        m.membership_status,
        COUNT(l.loan_id) AS loan_count,
        MAX(l.loan_date) AS latest_loan_date
    FROM members AS m
    LEFT JOIN loans AS l ON l.member_id = m.member_id
    GROUP BY m.member_id, m.membership_number, m.full_name, m.membership_status
)
SELECT
    membership_number,
    full_name,
    membership_status,
    loan_count,
    COALESCE(latest_loan_date, 'No loans recorded') AS latest_loan_date
FROM member_activity
ORDER BY loan_count DESC, membership_number ASC;

-- Q6: Category utilisation above average borrow rate (Subquery + GROUP BY + HAVING)
SELECT
    c.name AS category_name,
    COUNT(DISTINCT b.book_id) AS distinct_titles,
    COUNT(l.loan_id) AS total_loans
FROM categories AS c
INNER JOIN books AS b ON b.category_id = c.category_id
LEFT JOIN loans AS l ON l.book_id = b.book_id
GROUP BY c.category_id, c.name
HAVING COUNT(l.loan_id) >= (
    SELECT AVG(cat_loans)
    FROM (
        SELECT COUNT(l2.loan_id) AS cat_loans
        FROM categories AS c2
        LEFT JOIN books AS b2 ON b2.category_id = c2.category_id
        LEFT JOIN loans AS l2 ON l2.book_id = b2.book_id
        GROUP BY c2.category_id
    )
)
ORDER BY total_loans DESC;
