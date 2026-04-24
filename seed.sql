-- DATABASE NAME: campus_cortex

-- Drop tables if they exist to allow re-running cleanly
DROP TABLE IF EXISTS message_logs CASCADE;
DROP TABLE IF EXISTS assignment_submission CASCADE;
DROP TABLE IF EXISTS assignment CASCADE;
DROP TABLE IF EXISTS attendance CASCADE;
DROP TABLE IF EXISTS class_session CASCADE;
DROP TABLE IF EXISTS classroom_membership CASCADE;
DROP TABLE IF EXISTS classroom CASCADE;
DROP TABLE IF EXISTS parent_student_link CASCADE;
DROP TABLE IF EXISTS user_account CASCADE;

-- ==================================================
-- CREATE TABLES
-- ==================================================

CREATE TABLE user_account (
    id SERIAL PRIMARY KEY,
    username VARCHAR(100) UNIQUE NOT NULL,
    password_hash TEXT,
    full_name VARCHAR(150),
    role VARCHAR(20) NOT NULL CHECK (role IN ('student', 'parent')),
    school_id INTEGER NOT NULL,
    phone_number VARCHAR(20) UNIQUE NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE parent_student_link (
    id SERIAL PRIMARY KEY,
    parent_id INTEGER REFERENCES user_account(id) ON DELETE CASCADE,
    student_id INTEGER REFERENCES user_account(id) ON DELETE CASCADE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(parent_id, student_id)
);

CREATE TABLE classroom (
    id SERIAL PRIMARY KEY,
    name VARCHAR(150) NOT NULL,
    school_id INTEGER NOT NULL,
    grade_level VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE classroom_membership (
    id SERIAL PRIMARY KEY,
    classroom_id INTEGER REFERENCES classroom(id) ON DELETE CASCADE,
    user_id INTEGER REFERENCES user_account(id) ON DELETE CASCADE,
    role VARCHAR(20) DEFAULT 'student',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(classroom_id, user_id)
);

CREATE TABLE class_session (
    id SERIAL PRIMARY KEY,
    classroom_id INTEGER REFERENCES classroom(id) ON DELETE CASCADE,
    session_date DATE NOT NULL,
    topic VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE attendance (
    id SERIAL PRIMARY KEY,
    student_id INTEGER REFERENCES user_account(id) ON DELETE CASCADE,
    session_id INTEGER REFERENCES class_session(id) ON DELETE CASCADE,
    status VARCHAR(20) NOT NULL CHECK (status IN ('PRESENT', 'ABSENT', 'LATE')),
    marked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(student_id, session_id)
);

CREATE TABLE assignment (
    id SERIAL PRIMARY KEY,
    classroom_id INTEGER REFERENCES classroom(id) ON DELETE CASCADE,
    title VARCHAR(200),
    description TEXT,
    max_score FLOAT,
    due_date DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE assignment_submission (
    id SERIAL PRIMARY KEY,
    assignment_id INTEGER REFERENCES assignment(id) ON DELETE CASCADE,
    user_id INTEGER REFERENCES user_account(id) ON DELETE CASCADE,
    score FLOAT,
    total FLOAT,
    percentage FLOAT,
    feedback TEXT,
    submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(assignment_id, user_id)
);

CREATE TABLE message_logs (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES user_account(id) ON DELETE CASCADE,
    phone_number VARCHAR(20),
    incoming_message TEXT,
    detected_intent VARCHAR(50),
    outgoing_reply TEXT,
    delivery_status VARCHAR(30),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ==================================================
-- INSERT MOCK DATA
-- ==================================================

-- 1. Insert Users
INSERT INTO user_account (id, username, password_hash, full_name, role, school_id, phone_number) VALUES
(1, 'parent1', 'hash', 'Ravi Kumar', 'parent', 1, '6300875092'),
(2, 'parent2', 'hash', 'Sita Devi', 'parent', 1, '9876543210'),
(3, 'aarav', 'hash', 'Aarav Kumar', 'student', 1, '9000000001'),
(4, 'diya', 'hash', 'Diya Sharma', 'student', 1, '9000000002');
-- Adjust sequence due to manual ID inserts
SELECT setval('user_account_id_seq', (SELECT MAX(id) FROM user_account));

-- 2. Insert parent-child links
INSERT INTO parent_student_link (parent_id, student_id) VALUES
(1, 3), -- parent1 linked to aarav
(2, 4); -- parent2 linked to diya

-- 3. Insert classrooms
INSERT INTO classroom (id, name, school_id, grade_level) VALUES
(1, '10th Grade Math', 1, '10th Grade'),
(2, 'Science Section A', 1, '10th Grade');
SELECT setval('classroom_id_seq', (SELECT MAX(id) FROM classroom));

-- 4. Insert memberships
INSERT INTO classroom_membership (classroom_id, user_id, role) VALUES
(1, 3, 'student'), -- aarav in Math
(2, 3, 'student'), -- aarav in Science
(1, 4, 'student'), -- diya in Math
(2, 4, 'student'); -- diya in Science

-- 5. Insert class sessions for last 5 days
INSERT INTO class_session (id, classroom_id, session_date, topic) VALUES
-- Math (id=1)
(1, 1, CURRENT_DATE - INTERVAL '4 days', 'Algebra Basics'),
(2, 1, CURRENT_DATE - INTERVAL '2 days', 'Trigonometry'),
(3, 1, CURRENT_DATE - INTERVAL '1 day', 'Quadratic Equations'),
-- Science (id=2)
(4, 2, CURRENT_DATE - INTERVAL '3 days', 'Newton Laws'),
(5, 2, CURRENT_DATE - INTERVAL '1 day', 'Chemical Reactions');
SELECT setval('class_session_id_seq', (SELECT MAX(id) FROM class_session));

-- 6. Insert attendance records
INSERT INTO attendance (student_id, session_id, status) VALUES
-- Aarav (id=3)
(3, 1, 'PRESENT'),
(3, 2, 'PRESENT'),
(3, 3, 'LATE'),
(3, 4, 'PRESENT'),
(3, 5, 'ABSENT'),
-- Diya (id=4)
(4, 1, 'PRESENT'),
(4, 2, 'PRESENT'),
(4, 3, 'PRESENT'),
(4, 4, 'PRESENT'),
(4, 5, 'LATE');

-- 7. Insert assignments
INSERT INTO assignment (id, classroom_id, title, description, max_score, due_date) VALUES
(1, 1, 'Math Quiz 1', 'Basic algebra quiz', 10.0, CURRENT_DATE - INTERVAL '3 days'),
(2, 2, 'Science Quiz 1', 'Physics quiz', 20.0, CURRENT_DATE - INTERVAL '2 days'),
(3, 1, 'Math Worksheet', 'Trigonometry exercises', 10.0, CURRENT_DATE + INTERVAL '1 day');
SELECT setval('assignment_id_seq', (SELECT MAX(id) FROM assignment));

-- 8. Insert submissions
INSERT INTO assignment_submission (assignment_id, user_id, score, total, percentage) VALUES
-- Aarav (id=3)
(1, 3, 8.0, 10.0, 80.0),
(2, 3, 18.0, 20.0, 90.0),
(3, 3, 9.0, 10.0, 90.0),
-- Diya (id=4)
(1, 4, 9.0, 10.0, 90.0),
(2, 4, 19.0, 20.0, 95.0),
(3, 4, 10.0, 10.0, 100.0);

-- 9. Insert sample message logs
INSERT INTO message_logs (user_id, phone_number, incoming_message, detected_intent, outgoing_reply, delivery_status) VALUES
(1, '6300875092', 'attendance today', 'ATTENDANCE', 'Aarav attended today and currently maintains 80% attendance.', 'delivered'),
(3, '9000000001', 'math result', 'RESULT', 'You scored 8/10 in Math Quiz 1. Great work.', 'delivered');
