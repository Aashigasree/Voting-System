-- ============================================================
--  schema.sql — Student Online Voting System
--  Run this in MySQL to set up the database and tables
-- ============================================================

-- Step 1: Create and select the database
CREATE DATABASE IF NOT EXISTS voting_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE voting_db;

-- Step 2: Students table
--   id        : unique student ID (auto-increment primary key)
--   username  : unique login name chosen at registration
--   password  : bcrypt-hashed password (never stored as plain text)
--   has_voted : flag to prevent double voting (0 = not voted, 1 = voted)
CREATE TABLE IF NOT EXISTS students (
    id        INT          NOT NULL AUTO_INCREMENT,
    username  VARCHAR(150) NOT NULL UNIQUE,
    password  VARCHAR(255) NOT NULL,
    has_voted TINYINT(1)   NOT NULL DEFAULT 0,
    PRIMARY KEY (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Step 3: Votes table
--   id         : unique vote ID
--   student_id : links to students.id (one-to-one enforced by UNIQUE)
--   party_name : the party the student voted for ('A', 'B', or 'C')
CREATE TABLE IF NOT EXISTS votes (
    id         INT         NOT NULL AUTO_INCREMENT,
    student_id INT         NOT NULL UNIQUE,   -- UNIQUE prevents double voting at DB level
    party_name VARCHAR(10) NOT NULL,
    PRIMARY KEY (id),
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ── Verify tables were created ──
SHOW TABLES;
-- Expected output:
--   students
--   votes
