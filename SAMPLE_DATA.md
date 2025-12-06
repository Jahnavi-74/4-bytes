# Sample Database Data

This document describes the sample data that is automatically inserted when you first run the application.

## Sample Users

All sample users have the password: **password123**

### Teachers
- **teacher1** (teacher1@example.com)
  - Role: Teacher
  - Points: 0
  - Level: 1

### Students
- **student1** (student1@example.com)
  - Role: Student
  - Points: 45
  - Level: 2
  - Badges: First Steps 🎯

- **student2** (student2@example.com)
  - Role: Student
  - Points: 32
  - Level: 1

- **student3** (student3@example.com)
  - Role: Student
  - Points: 28
  - Level: 1

- **student4** (student4@example.com)
  - Role: Student
  - Points: 15
  - Level: 1

## Sample Classes

1. **Mathematics 101** (Code: MATH101)
   - Teacher: teacher1
   - Enrolled Students: student1, student2, student3

2. **Science Fundamentals** (Code: SCI101)
   - Teacher: teacher1
   - Enrolled Students: student1, student2, student4

3. **History of Technology** (Code: HIST101)
   - Teacher: teacher1
   - Enrolled Students: student1, student3, student4

## Sample Quizzes

### Mathematics 101 - Basic Algebra Quiz
- Points: 20
- Time Limit: 30 minutes
- Questions:
  1. What is 2x + 3 = 11? (Answer: x = 4)
  2. Solve: 3y - 5 = 10 (Answer: y = 5)
  3. What is the value of 5²? (Answer: 25)
  4. Simplify: 2(x + 3) (Answer: 2x + 6)
- **student1** has completed this quiz (100% score, earned 20 points)

### Science Fundamentals - Biology Basics
- Points: 15
- Time Limit: 20 minutes
- Questions:
  1. What is the powerhouse of the cell? (Answer: Mitochondria)
  2. How many chambers does a human heart have? (Answer: 4)
  3. What is the process by which plants make food? (Answer: Photosynthesis)

## Sample Polls

### Mathematics 101 - Confidence Poll
- Question: "How confident do you feel with algebra?"
- Options: Very Confident, Somewhat Confident, Not Confident, Need Help
- Votes:
  - student1: Very Confident
  - student2: Somewhat Confident
  - student3: Somewhat Confident

### Science Fundamentals - Interest Poll
- Question: "Which topic interests you most?"
- Options: Biology, Chemistry, Physics, Astronomy
- Votes:
  - student1: Biology
  - student2: Chemistry
  - student4: Physics

## Sample Challenges

1. **Solve 5 Algebra Problems** (Mathematics 101)
   - Type: Homework
   - Points: 10
   - Description: Create and solve 5 algebra problems of your choice. Show your work!
   - **student1** has submitted this challenge

2. **Science Experiment Report** (Science Fundamentals)
   - Type: Project
   - Points: 15
   - Description: Conduct a simple experiment at home and write a one-page report.

3. **Historical Timeline** (History of Technology)
   - Type: Creative
   - Points: 8
   - Description: Create a timeline of 10 important historical events from this week's lesson.

## Sample Attendance Records

### Today's Attendance
- **Mathematics 101**: student1, student2, student3 (all present)
- **Science Fundamentals**: student1, student2, student4 (all present)

### Yesterday's Attendance
- **Mathematics 101**: student1, student2 (both present)

## Sample Discussions

1. **Help with Quadratic Equations** (Mathematics 101)
   - Author: student1
   - Content: "Can someone explain how to solve quadratic equations? I'm having trouble with the formula."
   - Replies:
     - student2: "I can help! The quadratic formula is x = (-b ± √(b²-4ac)) / 2a"

2. **Interesting Science Facts** (Science Fundamentals)
   - Author: student2
   - Content: "Did you know that honey never spoils? Share your favorite science facts!"

3. **Historical Events Discussion** (History of Technology)
   - Author: student3
   - Content: "What historical event do you think had the biggest impact on modern technology?"

## Quick Login Guide

To test the application, you can login with:

**Teacher Account:**
- Username: `teacher1`
- Password: `password123`

**Student Accounts:**
- Username: `student1` (most active, has completed quiz and challenge)
- Username: `student2`
- Username: `student3`
- Username: `student4`
- Password for all: `password123`

## Notes

- All sample data is only inserted if the database is empty (no users exist)
- You can create new accounts and they will work alongside the sample data
- Sample data demonstrates all features: quizzes, polls, challenges, discussions, attendance, and badges

