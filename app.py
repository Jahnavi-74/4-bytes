from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_cors import CORS
import sqlite3
import hashlib
import json
from datetime import datetime, timedelta
import os

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-in-production'
CORS(app)

DATABASE = 'elearning.db'

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cursor = conn.cursor()
    
    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'student',
            points INTEGER DEFAULT 0,
            level INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Badges table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS badges (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            icon TEXT,
            points_required INTEGER DEFAULT 0
        )
    ''')
    
    # User badges
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_badges (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            badge_id INTEGER,
            earned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (badge_id) REFERENCES badges(id)
        )
    ''')
    
    # Classes table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS classes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            teacher_id INTEGER,
            code TEXT UNIQUE NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (teacher_id) REFERENCES users(id)
        )
    ''')
    
    # Class enrollments
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS class_enrollments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            class_id INTEGER,
            student_id INTEGER,
            enrolled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (class_id) REFERENCES classes(id),
            FOREIGN KEY (student_id) REFERENCES users(id)
        )
    ''')
    
    # Quizzes table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS quizzes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            class_id INTEGER,
            title TEXT NOT NULL,
            description TEXT,
            created_by INTEGER,
            points INTEGER DEFAULT 10,
            time_limit INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_active INTEGER DEFAULT 0,
            FOREIGN KEY (class_id) REFERENCES classes(id),
            FOREIGN KEY (created_by) REFERENCES users(id)
        )
    ''')
    
    # Quiz questions
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS quiz_questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            quiz_id INTEGER,
            question_text TEXT NOT NULL,
            question_type TEXT DEFAULT 'multiple_choice',
            options TEXT,
            correct_answer TEXT,
            points INTEGER DEFAULT 1,
            FOREIGN KEY (quiz_id) REFERENCES quizzes(id)
        )
    ''')
    
    # Quiz responses
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS quiz_responses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            quiz_id INTEGER,
            student_id INTEGER,
            question_id INTEGER,
            answer TEXT,
            is_correct INTEGER DEFAULT 0,
            points_earned INTEGER DEFAULT 0,
            submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (quiz_id) REFERENCES quizzes(id),
            FOREIGN KEY (student_id) REFERENCES users(id),
            FOREIGN KEY (question_id) REFERENCES quiz_questions(id)
        )
    ''')
    
    # Polls table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS polls (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            class_id INTEGER,
            question TEXT NOT NULL,
            options TEXT,
            created_by INTEGER,
            is_active INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (class_id) REFERENCES classes(id),
            FOREIGN KEY (created_by) REFERENCES users(id)
        )
    ''')
    
    # Poll responses
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS poll_responses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            poll_id INTEGER,
            student_id INTEGER,
            selected_option TEXT,
            submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (poll_id) REFERENCES polls(id),
            FOREIGN KEY (student_id) REFERENCES users(id)
        )
    ''')
    
    # Challenges table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS challenges (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            class_id INTEGER,
            title TEXT NOT NULL,
            description TEXT,
            challenge_type TEXT,
            points INTEGER DEFAULT 5,
            created_by INTEGER,
            is_active INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (class_id) REFERENCES classes(id),
            FOREIGN KEY (created_by) REFERENCES users(id)
        )
    ''')
    
    # Challenge submissions
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS challenge_submissions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            challenge_id INTEGER,
            student_id INTEGER,
            submission_text TEXT,
            points_earned INTEGER DEFAULT 0,
            submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (challenge_id) REFERENCES challenges(id),
            FOREIGN KEY (student_id) REFERENCES users(id)
        )
    ''')
    
    # Attendance table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            class_id INTEGER,
            student_id INTEGER,
            date DATE NOT NULL,
            status TEXT DEFAULT 'present',
            marked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (class_id) REFERENCES classes(id),
            FOREIGN KEY (student_id) REFERENCES users(id)
        )
    ''')
    
    # Discussions table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS discussions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            class_id INTEGER,
            user_id INTEGER,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (class_id) REFERENCES classes(id),
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')
    
    # Discussion replies
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS discussion_replies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            discussion_id INTEGER,
            user_id INTEGER,
            content TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (discussion_id) REFERENCES discussions(id),
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')
    
    # Insert default badges
    default_badges = [
        ('First Steps', 'Complete your first quiz', '🎯', 10),
        ('Quiz Master', 'Score 100% on 5 quizzes', '🏆', 50),
        ('Perfect Attendance', 'Attend 10 classes in a row', '📅', 30),
        ('Discussion Leader', 'Start 5 discussions', '💬', 25),
        ('Challenge Champion', 'Complete 10 challenges', '⚡', 40)
    ]
    
    cursor.execute('SELECT COUNT(*) FROM badges')
    if cursor.fetchone()[0] == 0:
        cursor.executemany('INSERT INTO badges (name, description, icon, points_required) VALUES (?, ?, ?, ?)', default_badges)
    
    # Insert sample data
    cursor.execute('SELECT COUNT(*) FROM users')
    if cursor.fetchone()[0] == 0:
        # Sample users (password is 'password123' for all)
        password_hash = hashlib.sha256('password123'.encode()).hexdigest()
        sample_users = [
            ('teacher1', 'teacher1@example.com', password_hash, 'teacher', 0, 1),
            ('student1', 'student1@example.com', password_hash, 'student', 45, 2),
            ('student2', 'student2@example.com', password_hash, 'student', 32, 1),
            ('student3', 'student3@example.com', password_hash, 'student', 28, 1),
            ('student4', 'student4@example.com', password_hash, 'student', 15, 1)
        ]
        cursor.executemany('INSERT INTO users (username, email, password, role, points, level) VALUES (?, ?, ?, ?, ?, ?)', sample_users)
        
        # Get teacher and student IDs
        cursor.execute('SELECT id FROM users WHERE username = ?', ('teacher1',))
        teacher_id = cursor.fetchone()[0]
        cursor.execute('SELECT id FROM users WHERE username = ?', ('student1',))
        student1_id = cursor.fetchone()[0]
        cursor.execute('SELECT id FROM users WHERE username = ?', ('student2',))
        student2_id = cursor.fetchone()[0]
        cursor.execute('SELECT id FROM users WHERE username = ?', ('student3',))
        student3_id = cursor.fetchone()[0]
        cursor.execute('SELECT id FROM users WHERE username = ?', ('student4',))
        student4_id = cursor.fetchone()[0]
        
        # Sample classes
        sample_classes = [
            ('Mathematics 101', teacher_id, 'MATH101'),
            ('Science Fundamentals', teacher_id, 'SCI101'),
            ('History of Technology', teacher_id, 'HIST101')
        ]
        cursor.executemany('INSERT INTO classes (name, teacher_id, code) VALUES (?, ?, ?)', sample_classes)
        
        # Get class IDs
        cursor.execute('SELECT id FROM classes WHERE code = ?', ('MATH101',))
        math_class_id = cursor.fetchone()[0]
        cursor.execute('SELECT id FROM classes WHERE code = ?', ('SCI101',))
        sci_class_id = cursor.fetchone()[0]
        cursor.execute('SELECT id FROM classes WHERE code = ?', ('HIST101',))
        hist_class_id = cursor.fetchone()[0]
        
        # Enroll students in classes
        enrollments = [
            (math_class_id, student1_id),
            (math_class_id, student2_id),
            (math_class_id, student3_id),
            (sci_class_id, student1_id),
            (sci_class_id, student2_id),
            (sci_class_id, student4_id),
            (hist_class_id, student1_id),
            (hist_class_id, student3_id),
            (hist_class_id, student4_id)
        ]
        cursor.executemany('INSERT INTO class_enrollments (class_id, student_id) VALUES (?, ?)', enrollments)
        
        # Sample quiz for Math class
        cursor.execute('INSERT INTO quizzes (class_id, title, created_by, points, time_limit, is_active) VALUES (?, ?, ?, ?, ?, ?)',
                      (math_class_id, 'Basic Algebra Quiz', teacher_id, 20, 30, 1))
        quiz1_id = cursor.lastrowid
        
        quiz1_questions = [
            (quiz1_id, 'What is 2x + 3 = 11?', 'multiple_choice', json.dumps(['x = 4', 'x = 5', 'x = 6', 'x = 7']), 'x = 4', 5),
            (quiz1_id, 'Solve: 3y - 5 = 10', 'multiple_choice', json.dumps(['y = 3', 'y = 5', 'y = 7', 'y = 9']), 'y = 5', 5),
            (quiz1_id, 'What is the value of 5²?', 'multiple_choice', json.dumps(['10', '15', '20', '25']), '25', 5),
            (quiz1_id, 'Simplify: 2(x + 3)', 'multiple_choice', json.dumps(['2x + 3', '2x + 6', 'x + 6', '2x + 5']), '2x + 6', 5)
        ]
        cursor.executemany('INSERT INTO quiz_questions (quiz_id, question_text, question_type, options, correct_answer, points) VALUES (?, ?, ?, ?, ?, ?)', quiz1_questions)
        
        # Sample quiz responses (student1 completed quiz)
        cursor.execute('SELECT id FROM quiz_questions WHERE quiz_id = ? ORDER BY id', (quiz1_id,))
        questions = cursor.fetchall()
        quiz_responses = [
            (quiz1_id, student1_id, questions[0][0], 'x = 4', 1, 5),
            (quiz1_id, student1_id, questions[1][0], 'y = 5', 1, 5),
            (quiz1_id, student1_id, questions[2][0], '25', 1, 5),
            (quiz1_id, student1_id, questions[3][0], '2x + 6', 1, 5)
        ]
        cursor.executemany('INSERT INTO quiz_responses (quiz_id, student_id, question_id, answer, is_correct, points_earned) VALUES (?, ?, ?, ?, ?, ?)', quiz_responses)
        
        # Sample quiz for Science class
        cursor.execute('INSERT INTO quizzes (class_id, title, created_by, points, time_limit, is_active) VALUES (?, ?, ?, ?, ?, ?)',
                      (sci_class_id, 'Biology Basics', teacher_id, 15, 20, 1))
        quiz2_id = cursor.lastrowid
        
        quiz2_questions = [
            (quiz2_id, 'What is the powerhouse of the cell?', 'multiple_choice', json.dumps(['Nucleus', 'Mitochondria', 'Ribosome', 'Golgi']), 'Mitochondria', 5),
            (quiz2_id, 'How many chambers does a human heart have?', 'multiple_choice', json.dumps(['2', '3', '4', '5']), '4', 5),
            (quiz2_id, 'What is the process by which plants make food?', 'multiple_choice', json.dumps(['Respiration', 'Photosynthesis', 'Digestion', 'Circulation']), 'Photosynthesis', 5)
        ]
        cursor.executemany('INSERT INTO quiz_questions (quiz_id, question_text, question_type, options, correct_answer, points) VALUES (?, ?, ?, ?, ?, ?)', quiz2_questions)
        
        # Sample polls
        cursor.execute('INSERT INTO polls (class_id, question, options, created_by, is_active) VALUES (?, ?, ?, ?, ?)',
                      (math_class_id, 'How confident do you feel with algebra?', json.dumps(['Very Confident', 'Somewhat Confident', 'Not Confident', 'Need Help']), teacher_id, 1))
        poll1_id = cursor.lastrowid
        
        cursor.execute('INSERT INTO polls (class_id, question, options, created_by, is_active) VALUES (?, ?, ?, ?, ?)',
                      (sci_class_id, 'Which topic interests you most?', json.dumps(['Biology', 'Chemistry', 'Physics', 'Astronomy']), teacher_id, 1))
        poll2_id = cursor.lastrowid
        
        # Sample poll responses
        poll_responses = [
            (poll1_id, student1_id, 'Very Confident'),
            (poll1_id, student2_id, 'Somewhat Confident'),
            (poll1_id, student3_id, 'Somewhat Confident'),
            (poll2_id, student1_id, 'Biology'),
            (poll2_id, student2_id, 'Chemistry'),
            (poll2_id, student4_id, 'Physics')
        ]
        cursor.executemany('INSERT INTO poll_responses (poll_id, student_id, selected_option) VALUES (?, ?, ?)', poll_responses)
        
        # Sample challenges
        challenges = [
            (math_class_id, 'Solve 5 Algebra Problems', 'Create and solve 5 algebra problems of your choice. Show your work!', 'homework', 10, teacher_id, 1),
            (sci_class_id, 'Science Experiment Report', 'Conduct a simple experiment at home and write a one-page report.', 'project', 15, teacher_id, 1),
            (hist_class_id, 'Historical Timeline', 'Create a timeline of 10 important historical events from this week\'s lesson.', 'creative', 8, teacher_id, 1)
        ]
        cursor.executemany('INSERT INTO challenges (class_id, title, description, challenge_type, points, created_by, is_active) VALUES (?, ?, ?, ?, ?, ?, ?)', challenges)
        
        cursor.execute('SELECT id FROM challenges WHERE title = ?', ('Solve 5 Algebra Problems',))
        challenge1_id = cursor.fetchone()[0]
        
        # Sample challenge submissions
        cursor.execute('INSERT INTO challenge_submissions (challenge_id, student_id, submission_text, points_earned) VALUES (?, ?, ?, ?)',
                      (challenge1_id, student1_id, 'I solved 5 problems: 2x+3=11, 3y-5=10, etc.', 10))
        
        # Sample attendance records
        today = datetime.now().date()
        yesterday = today - timedelta(days=1)
        attendance_records = [
            (math_class_id, student1_id, today, 'present'),
            (math_class_id, student2_id, today, 'present'),
            (math_class_id, student3_id, today, 'present'),
            (math_class_id, student1_id, yesterday, 'present'),
            (math_class_id, student2_id, yesterday, 'present'),
            (sci_class_id, student1_id, today, 'present'),
            (sci_class_id, student2_id, today, 'present'),
            (sci_class_id, student4_id, today, 'present')
        ]
        cursor.executemany('INSERT INTO attendance (class_id, student_id, date, status) VALUES (?, ?, ?, ?)', attendance_records)
        
        # Sample discussions
        discussions = [
            (math_class_id, student1_id, 'Help with Quadratic Equations', 'Can someone explain how to solve quadratic equations? I\'m having trouble with the formula.'),
            (sci_class_id, student2_id, 'Interesting Science Facts', 'Did you know that honey never spoils? Share your favorite science facts!'),
            (hist_class_id, student3_id, 'Historical Events Discussion', 'What historical event do you think had the biggest impact on modern technology?')
        ]
        cursor.executemany('INSERT INTO discussions (class_id, user_id, title, content) VALUES (?, ?, ?, ?)', discussions)
        
        cursor.execute('SELECT id FROM discussions WHERE title = ?', ('Help with Quadratic Equations',))
        discussion1_id = cursor.fetchone()[0]
        
        # Sample discussion replies
        cursor.execute('INSERT INTO discussion_replies (discussion_id, user_id, content) VALUES (?, ?, ?)',
                      (discussion1_id, student2_id, 'I can help! The quadratic formula is x = (-b ± √(b²-4ac)) / 2a'))
        
        # Award some badges
        cursor.execute('SELECT id FROM badges WHERE name = ?', ('First Steps',))
        first_steps_badge_id = cursor.fetchone()[0]
        cursor.execute('INSERT INTO user_badges (user_id, badge_id) VALUES (?, ?)', (student1_id, first_steps_badge_id))
    
    conn.commit()
    conn.close()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/register', methods=['POST'])
def register():
    data = request.json
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')
    role = data.get('role', 'student')
    
    if not username or not email or not password:
        return jsonify({'error': 'Missing required fields'}), 400
    
    password_hash = hashlib.sha256(password.encode()).hexdigest()
    
    conn = get_db()
    cursor = conn.cursor()
    
    try:
        cursor.execute('INSERT INTO users (username, email, password, role) VALUES (?, ?, ?, ?)',
                      (username, email, password_hash, role))
        user_id = cursor.lastrowid
        conn.commit()
        session['user_id'] = user_id
        session['username'] = username
        session['role'] = role
        return jsonify({'success': True, 'user_id': user_id, 'username': username, 'role': role})
    except sqlite3.IntegrityError:
        return jsonify({'error': 'Username or email already exists'}), 400
    finally:
        conn.close()

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    
    password_hash = hashlib.sha256(password.encode()).hexdigest()
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM users WHERE username = ? AND password = ?', (username, password_hash))
    user = cursor.fetchone()
    conn.close()
    
    if user:
        session['user_id'] = user['id']
        session['username'] = user['username']
        session['role'] = user['role']
        return jsonify({'success': True, 'user_id': user['id'], 'username': user['username'], 'role': user['role']})
    else:
        return jsonify({'error': 'Invalid credentials'}), 401

@app.route('/api/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'success': True})

@app.route('/api/user', methods=['GET'])
def get_user():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT id, username, email, role, points, level FROM users WHERE id = ?', (session['user_id'],))
    user = cursor.fetchone()
    
    # Get user badges
    cursor.execute('''
        SELECT b.name, b.icon, b.description, ub.earned_at 
        FROM user_badges ub
        JOIN badges b ON ub.badge_id = b.id
        WHERE ub.user_id = ?
    ''', (session['user_id'],))
    badges = [dict(row) for row in cursor.fetchall()]
    
    conn.close()
    
    if user:
        return jsonify({
            'id': user['id'],
            'username': user['username'],
            'email': user['email'],
            'role': user['role'],
            'points': user['points'],
            'level': user['level'],
            'badges': badges
        })
    return jsonify({'error': 'User not found'}), 404

@app.route('/api/classes', methods=['GET'])
def get_classes():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    conn = get_db()
    cursor = conn.cursor()
    
    if session['role'] == 'teacher':
        cursor.execute('SELECT * FROM classes WHERE teacher_id = ?', (session['user_id'],))
    else:
        cursor.execute('''
            SELECT c.* FROM classes c
            JOIN class_enrollments ce ON c.id = ce.class_id
            WHERE ce.student_id = ?
        ''', (session['user_id'],))
    
    classes = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(classes)

@app.route('/api/classes', methods=['POST'])
def create_class():
    if 'user_id' not in session or session['role'] != 'teacher':
        return jsonify({'error': 'Unauthorized'}), 403
    
    data = request.json
    name = data.get('name')
    code = data.get('code')
    
    if not name or not code:
        return jsonify({'error': 'Missing required fields'}), 400
    
    conn = get_db()
    cursor = conn.cursor()
    
    try:
        cursor.execute('INSERT INTO classes (name, teacher_id, code) VALUES (?, ?, ?)',
                      (name, session['user_id'], code))
        class_id = cursor.lastrowid
        conn.commit()
        return jsonify({'success': True, 'class_id': class_id})
    except sqlite3.IntegrityError:
        return jsonify({'error': 'Class code already exists'}), 400
    finally:
        conn.close()

@app.route('/api/classes/<int:class_id>/enroll', methods=['POST'])
def enroll_class(class_id):
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    conn = get_db()
    cursor = conn.cursor()
    
    try:
        cursor.execute('INSERT INTO class_enrollments (class_id, student_id) VALUES (?, ?)',
                      (class_id, session['user_id']))
        conn.commit()
        return jsonify({'success': True})
    except sqlite3.IntegrityError:
        return jsonify({'error': 'Already enrolled'}), 400
    finally:
        conn.close()

@app.route('/api/quizzes', methods=['GET'])
def get_quizzes():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    class_id = request.args.get('class_id', type=int)
    
    conn = get_db()
    cursor = conn.cursor()
    
    if class_id:
        cursor.execute('SELECT * FROM quizzes WHERE class_id = ?', (class_id,))
    else:
        cursor.execute('''
            SELECT q.* FROM quizzes q
            JOIN class_enrollments ce ON q.class_id = ce.class_id
            WHERE ce.student_id = ?
        ''', (session['user_id'],))
    
    quizzes = [dict(row) for row in cursor.fetchall()]
    
    for quiz in quizzes:
        cursor.execute('SELECT * FROM quiz_questions WHERE quiz_id = ?', (quiz['id'],))
        quiz['questions'] = [dict(row) for row in cursor.fetchall()]
        for q in quiz['questions']:
            if q['options']:
                q['options'] = json.loads(q['options'])
    
    conn.close()
    return jsonify(quizzes)

@app.route('/api/quizzes', methods=['POST'])
def create_quiz():
    if 'user_id' not in session or session['role'] != 'teacher':
        return jsonify({'error': 'Unauthorized'}), 403
    
    data = request.json
    class_id = data.get('class_id')
    title = data.get('title')
    questions = data.get('questions', [])
    points = data.get('points', 10)
    time_limit = data.get('time_limit')
    
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('INSERT INTO quizzes (class_id, title, created_by, points, time_limit) VALUES (?, ?, ?, ?, ?)',
                  (class_id, title, session['user_id'], points, time_limit))
    quiz_id = cursor.lastrowid
    
    for q in questions:
        options_json = json.dumps(q.get('options', []))
        cursor.execute('''
            INSERT INTO quiz_questions (quiz_id, question_text, question_type, options, correct_answer, points)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (quiz_id, q['question_text'], q.get('question_type', 'multiple_choice'), 
              options_json, q['correct_answer'], q.get('points', 1)))
    
    conn.commit()
    conn.close()
    return jsonify({'success': True, 'quiz_id': quiz_id})

@app.route('/api/quizzes/<int:quiz_id>/submit', methods=['POST'])
def submit_quiz(quiz_id):
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    data = request.json
    answers = data.get('answers', {})
    
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM quiz_questions WHERE quiz_id = ?', (quiz_id,))
    questions = cursor.fetchall()
    
    total_points = 0
    correct_count = 0
    
    for question in questions:
        question_id = question['id']
        user_answer = answers.get(str(question_id))
        is_correct = 0
        points_earned = 0
        
        if user_answer == question['correct_answer']:
            is_correct = 1
            points_earned = question['points']
            total_points += points_earned
            correct_count += 1
        
        cursor.execute('''
            INSERT INTO quiz_responses (quiz_id, student_id, question_id, answer, is_correct, points_earned)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (quiz_id, session['user_id'], question_id, user_answer, is_correct, points_earned))
    
    # Update user points
    cursor.execute('UPDATE users SET points = points + ? WHERE id = ?', (total_points, session['user_id']))
    
    # Check for badges
    check_badges(session['user_id'], conn, cursor)
    
    conn.commit()
    conn.close()
    
    return jsonify({
        'success': True,
        'score': correct_count,
        'total': len(questions),
        'points_earned': total_points
    })

@app.route('/api/polls', methods=['GET'])
def get_polls():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    class_id = request.args.get('class_id', type=int)
    
    conn = get_db()
    cursor = conn.cursor()
    
    if class_id:
        cursor.execute('SELECT * FROM polls WHERE class_id = ? AND is_active = 1', (class_id,))
    else:
        cursor.execute('''
            SELECT p.* FROM polls p
            JOIN class_enrollments ce ON p.class_id = ce.class_id
            WHERE ce.student_id = ? AND p.is_active = 1
        ''', (session['user_id'],))
    
    polls = [dict(row) for row in cursor.fetchall()]
    
    for poll in polls:
        if poll['options']:
            poll['options'] = json.loads(poll['options'])
        cursor.execute('SELECT selected_option, COUNT(*) as count FROM poll_responses WHERE poll_id = ? GROUP BY selected_option',
                      (poll['id'],))
        poll['results'] = {row['selected_option']: row['count'] for row in cursor.fetchall()}
    
    conn.close()
    return jsonify(polls)

@app.route('/api/polls', methods=['POST'])
def create_poll():
    if 'user_id' not in session or session['role'] != 'teacher':
        return jsonify({'error': 'Unauthorized'}), 403
    
    data = request.json
    class_id = data.get('class_id')
    question = data.get('question')
    options = data.get('options', [])
    
    conn = get_db()
    cursor = conn.cursor()
    
    options_json = json.dumps(options)
    cursor.execute('INSERT INTO polls (class_id, question, options, created_by) VALUES (?, ?, ?, ?)',
                  (class_id, question, options_json, session['user_id']))
    poll_id = cursor.lastrowid
    
    conn.commit()
    conn.close()
    return jsonify({'success': True, 'poll_id': poll_id})

@app.route('/api/polls/<int:poll_id>/vote', methods=['POST'])
def vote_poll(poll_id):
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    data = request.json
    selected_option = data.get('selected_option')
    
    conn = get_db()
    cursor = conn.cursor()
    
    # Check if already voted
    cursor.execute('SELECT * FROM poll_responses WHERE poll_id = ? AND student_id = ?', (poll_id, session['user_id']))
    if cursor.fetchone():
        return jsonify({'error': 'Already voted'}), 400
    
    cursor.execute('INSERT INTO poll_responses (poll_id, student_id, selected_option) VALUES (?, ?, ?)',
                  (poll_id, session['user_id'], selected_option))
    
    # Award points for participation
    cursor.execute('UPDATE users SET points = points + 2 WHERE id = ?', (session['user_id'],))
    check_badges(session['user_id'], conn, cursor)
    
    conn.commit()
    conn.close()
    return jsonify({'success': True})

@app.route('/api/challenges', methods=['GET'])
def get_challenges():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    class_id = request.args.get('class_id', type=int)
    
    conn = get_db()
    cursor = conn.cursor()
    
    if class_id:
        cursor.execute('SELECT * FROM challenges WHERE class_id = ? AND is_active = 1', (class_id,))
    else:
        cursor.execute('''
            SELECT ch.* FROM challenges ch
            JOIN class_enrollments ce ON ch.class_id = ce.class_id
            WHERE ce.student_id = ? AND ch.is_active = 1
        ''', (session['user_id'],))
    
    challenges = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(challenges)

@app.route('/api/challenges', methods=['POST'])
def create_challenge():
    if 'user_id' not in session or session['role'] != 'teacher':
        return jsonify({'error': 'Unauthorized'}), 403
    
    data = request.json
    class_id = data.get('class_id')
    title = data.get('title')
    description = data.get('description')
    challenge_type = data.get('challenge_type', 'general')
    points = data.get('points', 5)
    
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO challenges (class_id, title, description, challenge_type, points, created_by)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (class_id, title, description, challenge_type, points, session['user_id']))
    challenge_id = cursor.lastrowid
    
    conn.commit()
    conn.close()
    return jsonify({'success': True, 'challenge_id': challenge_id})

@app.route('/api/challenges/<int:challenge_id>/submit', methods=['POST'])
def submit_challenge(challenge_id):
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    data = request.json
    submission_text = data.get('submission_text')
    
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('SELECT points FROM challenges WHERE id = ?', (challenge_id,))
    challenge = cursor.fetchone()
    points_earned = challenge['points'] if challenge else 5
    
    cursor.execute('''
        INSERT INTO challenge_submissions (challenge_id, student_id, submission_text, points_earned)
        VALUES (?, ?, ?, ?)
    ''', (challenge_id, session['user_id'], submission_text, points_earned))
    
    cursor.execute('UPDATE users SET points = points + ? WHERE id = ?', (points_earned, session['user_id']))
    check_badges(session['user_id'], conn, cursor)
    
    conn.commit()
    conn.close()
    return jsonify({'success': True, 'points_earned': points_earned})

@app.route('/api/attendance', methods=['POST'])
def mark_attendance():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    data = request.json
    class_id = data.get('class_id')
    status = data.get('status', 'present')
    
    conn = get_db()
    cursor = conn.cursor()
    
    today = datetime.now().date()
    cursor.execute('''
        INSERT INTO attendance (class_id, student_id, date, status)
        VALUES (?, ?, ?, ?)
    ''', (class_id, session['user_id'], today, status))
    
    if status == 'present':
        cursor.execute('UPDATE users SET points = points + 1 WHERE id = ?', (session['user_id'],))
        check_badges(session['user_id'], conn, cursor)
    
    conn.commit()
    conn.close()
    return jsonify({'success': True})

@app.route('/api/attendance/<int:class_id>', methods=['GET'])
def get_attendance(class_id):
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    conn = get_db()
    cursor = conn.cursor()
    
    if session['role'] == 'teacher':
        cursor.execute('''
            SELECT u.username, a.date, a.status FROM attendance a
            JOIN users u ON a.student_id = u.id
            WHERE a.class_id = ?
            ORDER BY a.date DESC
        ''', (class_id,))
    else:
        cursor.execute('''
            SELECT date, status FROM attendance
            WHERE class_id = ? AND student_id = ?
            ORDER BY date DESC
        ''', (class_id, session['user_id']))
    
    attendance = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(attendance)

@app.route('/api/discussions', methods=['GET'])
def get_discussions():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    class_id = request.args.get('class_id', type=int)
    
    conn = get_db()
    cursor = conn.cursor()
    
    if class_id:
        cursor.execute('''
            SELECT d.*, u.username FROM discussions d
            JOIN users u ON d.user_id = u.id
            WHERE d.class_id = ?
            ORDER BY d.created_at DESC
        ''', (class_id,))
    else:
        cursor.execute('''
            SELECT d.*, u.username FROM discussions d
            JOIN users u ON d.user_id = u.id
            JOIN class_enrollments ce ON d.class_id = ce.class_id
            WHERE ce.student_id = ?
            ORDER BY d.created_at DESC
        ''', (session['user_id'],))
    
    discussions = [dict(row) for row in cursor.fetchall()]
    
    for discussion in discussions:
        cursor.execute('''
            SELECT dr.*, u.username FROM discussion_replies dr
            JOIN users u ON dr.user_id = u.id
            WHERE dr.discussion_id = ?
            ORDER BY dr.created_at ASC
        ''', (discussion['id'],))
        discussion['replies'] = [dict(row) for row in cursor.fetchall()]
    
    conn.close()
    return jsonify(discussions)

@app.route('/api/discussions', methods=['POST'])
def create_discussion():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    data = request.json
    class_id = data.get('class_id')
    title = data.get('title')
    content = data.get('content')
    
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('INSERT INTO discussions (class_id, user_id, title, content) VALUES (?, ?, ?, ?)',
                  (class_id, session['user_id'], title, content))
    discussion_id = cursor.lastrowid
    
    cursor.execute('UPDATE users SET points = points + 3 WHERE id = ?', (session['user_id'],))
    check_badges(session['user_id'], conn, cursor)
    
    conn.commit()
    conn.close()
    return jsonify({'success': True, 'discussion_id': discussion_id})

@app.route('/api/discussions/<int:discussion_id>/replies', methods=['POST'])
def add_reply(discussion_id):
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    data = request.json
    content = data.get('content')
    
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('INSERT INTO discussion_replies (discussion_id, user_id, content) VALUES (?, ?, ?)',
                  (discussion_id, session['user_id'], content))
    
    cursor.execute('UPDATE users SET points = points + 1 WHERE id = ?', (session['user_id'],))
    
    conn.commit()
    conn.close()
    return jsonify({'success': True})

@app.route('/api/leaderboard', methods=['GET'])
def get_leaderboard():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    class_id = request.args.get('class_id', type=int)
    
    conn = get_db()
    cursor = conn.cursor()
    
    if class_id:
        cursor.execute('''
            SELECT u.id, u.username, u.points, u.level
            FROM users u
            JOIN class_enrollments ce ON u.id = ce.student_id
            WHERE ce.class_id = ? AND u.role = 'student'
            ORDER BY u.points DESC
            LIMIT 20
        ''', (class_id,))
    else:
        cursor.execute('''
            SELECT id, username, points, level
            FROM users
            WHERE role = 'student'
            ORDER BY points DESC
            LIMIT 20
        ''')
    
    leaderboard = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(leaderboard)

@app.route('/api/analytics/<int:class_id>', methods=['GET'])
def get_analytics(class_id):
    if 'user_id' not in session or session['role'] != 'teacher':
        return jsonify({'error': 'Unauthorized'}), 403
    
    conn = get_db()
    cursor = conn.cursor()
    
    # Student count
    cursor.execute('SELECT COUNT(*) as count FROM class_enrollments WHERE class_id = ?', (class_id,))
    student_count = cursor.fetchone()['count']
    
    # Average quiz scores
    cursor.execute('''
        SELECT AVG(CASE WHEN qr.is_correct = 1 THEN 1 ELSE 0 END) * 100 as avg_score
        FROM quiz_responses qr
        JOIN quizzes q ON qr.quiz_id = q.id
        WHERE q.class_id = ?
    ''', (class_id,))
    avg_score = cursor.fetchone()['avg_score'] or 0
    
    # Participation rate
    cursor.execute('''
        SELECT COUNT(DISTINCT student_id) as participants
        FROM (
            SELECT student_id FROM quiz_responses qr JOIN quizzes q ON qr.quiz_id = q.id WHERE q.class_id = ?
            UNION
            SELECT student_id FROM poll_responses pr JOIN polls p ON pr.poll_id = p.id WHERE p.class_id = ?
        )
    ''', (class_id, class_id))
    participants = cursor.fetchone()['participants']
    participation_rate = (participants / student_count * 100) if student_count > 0 else 0
    
    # Top performers
    cursor.execute('''
        SELECT u.username, u.points
        FROM users u
        JOIN class_enrollments ce ON u.id = ce.student_id
        WHERE ce.class_id = ?
        ORDER BY u.points DESC
        LIMIT 5
    ''', (class_id,))
    top_performers = [dict(row) for row in cursor.fetchall()]
    
    conn.close()
    
    return jsonify({
        'student_count': student_count,
        'avg_score': round(avg_score, 2),
        'participation_rate': round(participation_rate, 2),
        'top_performers': top_performers
    })

@app.route('/api/recommendations', methods=['GET'])
def get_recommendations():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    conn = get_db()
    cursor = conn.cursor()
    
    # Get user's weak areas based on quiz performance
    cursor.execute('''
        SELECT qq.question_text, COUNT(*) as incorrect_count
        FROM quiz_responses qr
        JOIN quiz_questions qq ON qr.question_id = qq.id
        WHERE qr.student_id = ? AND qr.is_correct = 0
        GROUP BY qq.question_text
        ORDER BY incorrect_count DESC
        LIMIT 3
    ''', (session['user_id'],))
    weak_areas = [dict(row) for row in cursor.fetchall()]
    
    # Get recommended quizzes
    cursor.execute('''
        SELECT q.* FROM quizzes q
        JOIN class_enrollments ce ON q.class_id = ce.class_id
        WHERE ce.student_id = ? AND q.id NOT IN (
            SELECT DISTINCT quiz_id FROM quiz_responses WHERE student_id = ?
        )
        LIMIT 5
    ''', (session['user_id'], session['user_id']))
    recommended_quizzes = [dict(row) for row in cursor.fetchall()]
    
    conn.close()
    
    return jsonify({
        'weak_areas': weak_areas,
        'recommended_quizzes': recommended_quizzes
    })

def check_badges(user_id, conn, cursor):
    cursor.execute('SELECT points FROM users WHERE id = ?', (user_id,))
    user_points = cursor.fetchone()['points']
    
    # Check quiz completion badge
    cursor.execute('SELECT COUNT(*) as count FROM quiz_responses WHERE student_id = ?', (user_id,))
    quiz_count = cursor.fetchone()['count']
    
    # Check perfect quiz scores
    cursor.execute('''
        SELECT quiz_id, COUNT(*) as total, SUM(is_correct) as correct
        FROM quiz_responses
        WHERE student_id = ?
        GROUP BY quiz_id
        HAVING total = correct AND total > 0
    ''', (user_id,))
    perfect_quizzes = len(cursor.fetchall())
    
    # Check attendance streak
    cursor.execute('''
        SELECT date FROM attendance
        WHERE student_id = ? AND status = 'present'
        ORDER BY date DESC
        LIMIT 10
    ''', (user_id,))
    attendance_dates = [row['date'] for row in cursor.fetchall()]
    
    # Check discussion count
    cursor.execute('SELECT COUNT(*) as count FROM discussions WHERE user_id = ?', (user_id,))
    discussion_count = cursor.fetchone()['count']
    
    # Check challenge completions
    cursor.execute('SELECT COUNT(*) as count FROM challenge_submissions WHERE student_id = ?', (user_id,))
    challenge_count = cursor.fetchone()['count']
    
    # Award badges
    badges_to_check = [
        (1, quiz_count >= 1),  # First Steps
        (2, perfect_quizzes >= 5),  # Quiz Master
        (3, len(attendance_dates) >= 10),  # Perfect Attendance
        (4, discussion_count >= 5),  # Discussion Leader
        (5, challenge_count >= 10)  # Challenge Champion
    ]
    
    for badge_id, condition in badges_to_check:
        if condition:
            cursor.execute('SELECT * FROM user_badges WHERE user_id = ? AND badge_id = ?', (user_id, badge_id))
            if not cursor.fetchone():
                cursor.execute('INSERT INTO user_badges (user_id, badge_id) VALUES (?, ?)', (user_id, badge_id))
                conn.commit()

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)

