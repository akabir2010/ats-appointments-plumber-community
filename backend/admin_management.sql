-- ============================================================
-- Admin User Management SQL Scripts
-- Use these SQL commands directly in PostgreSQL
-- ============================================================

-- CONNECT TO DATABASE
-- psql -U postgres -d plumber_booking

-- ============================================================
-- 1. LIST ALL ADMIN USERS
-- ============================================================

SELECT 
    id,
    username,
    role,
    is_active,
    created_at
FROM users
WHERE role = 'admin'
ORDER BY id;


-- ============================================================
-- 2. ADD NEW ADMIN USER
-- ============================================================

-- NOTE: You need to generate a password hash first
-- Use Python to generate hash:
-- python -c "from werkzeug.security import generate_password_hash; print(generate_password_hash('your_password'))"

-- Example: Add admin with username 'newadmin'
-- Replace 'PASTE_HASH_HERE' with the generated hash from Python command above

INSERT INTO users (username, password_hash, role, is_active, created_at)
VALUES (
    'newadmin',                    -- Change this username
    'PASTE_HASH_HERE',             -- Paste password hash here
    'admin',
    true,
    NOW()
);

-- ============================================================
-- 3. CHANGE ADMIN PASSWORD
-- ============================================================

-- First generate password hash using Python:
-- python -c "from werkzeug.security import generate_password_hash; print(generate_password_hash('new_password'))"

-- Then update the user:
UPDATE users
SET password_hash = 'PASTE_NEW_HASH_HERE'  -- Paste new password hash here
WHERE username = 'admin';                  -- Change to target username


-- ============================================================
-- 4. DELETE ADMIN USER
-- ============================================================

-- WARNING: Be careful! Make sure at least one admin remains

DELETE FROM users
WHERE username = 'oldadmin'                -- Change to username to delete
AND role = 'admin';


-- ============================================================
-- 5. CHECK ADMIN COUNT (run before deleting)
-- ============================================================

SELECT COUNT(*) as admin_count
FROM users
WHERE role = 'admin';


-- ============================================================
-- 6. ACTIVATE/DEACTIVATE ADMIN USER
-- ============================================================

-- Deactivate admin (prevents login but doesn't delete)
UPDATE users
SET is_active = false
WHERE username = 'admin';                  -- Change to target username

-- Reactivate admin
UPDATE users
SET is_active = true
WHERE username = 'admin';                  -- Change to target username


-- ============================================================
-- 7. VIEW DETAILED ADMIN INFO
-- ============================================================

SELECT 
    id,
    username,
    role,
    is_active as active,
    created_at,
    LENGTH(password_hash) as has_password
FROM users
WHERE role = 'admin'
ORDER BY created_at DESC;


-- ============================================================
-- QUICK REFERENCE - Generate Password Hash
-- ============================================================

-- Run this in terminal (not in psql):
-- cd backend
-- python -c "from werkzeug.security import generate_password_hash; print(generate_password_hash('your_password_here'))"

-- Copy the output hash and use it in the INSERT or UPDATE statements above


-- ============================================================
-- EXAMPLE: Complete workflow to add admin 'john_admin'
-- ============================================================

-- Step 1: Generate hash in terminal
-- python -c "from werkzeug.security import generate_password_hash; print(generate_password_hash('john123'))"
-- Output example: scrypt:32768:8:1$abc123xyz...

-- Step 2: Insert into database (in psql)
-- INSERT INTO users (username, password_hash, role, is_active, created_at)
-- VALUES (
--     'john_admin',
--     'scrypt:32768:8:1$abc123xyz...',  -- paste your hash
--     'admin',
--     true,
--     NOW()
-- );

-- Step 3: Verify
-- SELECT * FROM users WHERE username = 'john_admin';
