-- ============================================================================
-- SQL Library Database Management System - Transaction Examples
-- Demonstrates atomic checkout, atomic book return, and rollback safety.
-- ============================================================================

PRAGMA foreign_keys = ON;

-- Example 1: Atomic book checkout (insert loan + decrement available_copies)
BEGIN TRANSACTION;

INSERT INTO loans (book_id, member_id, loan_date, due_date, return_date, status)
VALUES (5, 5, DATE('now'), DATE('now', '+14 days'), NULL, 'borrowed');

UPDATE books
SET available_copies = available_copies - 1
WHERE book_id = 5
  AND available_copies > 0;

COMMIT;

-- Example 2: Atomic book return (update loan status + increment available_copies)
BEGIN TRANSACTION;

UPDATE loans
SET status = 'returned',
    return_date = DATE('now')
WHERE book_id = 5
  AND member_id = 5
  AND status = 'borrowed';

UPDATE books
SET available_copies = available_copies + 1
WHERE book_id = 5
  AND available_copies < total_copies;

COMMIT;

-- Example 3: Rollback demonstration (prevent inconsistent state)
BEGIN TRANSACTION;

-- Attempt to loan book_id 4 (currently 0 available_copies)
INSERT INTO loans (book_id, member_id, loan_date, due_date, return_date, status)
VALUES (4, 5, DATE('now'), DATE('now', '+14 days'), NULL, 'borrowed');

-- Rolling back ensures neither the loan nor a negative copy count persists.
ROLLBACK;
