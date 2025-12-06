# Interactive E-Learning & Engagement Platform

A comprehensive web/mobile application designed to boost student focus and participation during online classes through gamification and interactive features.

## Features

### 🎮 Gamification
- **Points System**: Students earn points for completing activities
- **Badges**: Unlock achievements for various accomplishments
- **Leaderboards**: Compete with classmates and see rankings
- **Levels**: Progress through levels based on points earned

### 📚 Core Features
- **Real-time Quizzes**: Teachers create quizzes, students take them instantly
- **Live Polls**: Quick polls for instant feedback and engagement
- **Mini Challenges**: Fun challenges to keep students engaged
- **Attendance Tracking**: Automatic attendance marking with points
- **Discussion Boards**: Interactive forums for class discussions
- **Progress Analytics**: Teachers can view detailed analytics
- **Personalized Recommendations**: AI-powered learning recommendations based on performance

## Tech Stack

- **Frontend**: HTML, CSS, JavaScript
- **Backend**: Python Flask
- **Database**: SQLite

## Installation

1. **Clone or download the project**

2. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**:
   ```bash
   python app.py
   ```

4. **Open your browser** and navigate to:
   ```
   http://localhost:5000
   ```

## Usage

### For Students

1. **Register/Login**: Create an account or login with your credentials
2. **Join Classes**: Use class codes provided by your teacher
3. **Participate**: 
   - Take quizzes and earn points
   - Vote in polls
   - Complete challenges
   - Join discussions
   - Track your progress on the leaderboard
4. **Earn Badges**: Complete various achievements to unlock badges
5. **View Recommendations**: Get personalized learning suggestions

### For Teachers

1. **Register/Login**: Create a teacher account
2. **Create Classes**: Set up classes and share class codes with students
3. **Create Content**:
   - Create quizzes with multiple choice questions
   - Create polls for instant feedback
   - Create challenges for students
4. **Monitor Analytics**: View class performance, participation rates, and top performers
5. **Track Attendance**: Monitor student attendance

## Database Schema

The application uses SQLite with the following main tables:
- `users` - User accounts (students and teachers)
- `classes` - Class information
- `quizzes` - Quiz data
- `quiz_questions` - Quiz questions
- `quiz_responses` - Student quiz answers
- `polls` - Poll data
- `poll_responses` - Poll votes
- `challenges` - Challenge information
- `challenge_submissions` - Challenge submissions
- `attendance` - Attendance records
- `discussions` - Discussion threads
- `discussion_replies` - Discussion replies
- `badges` - Available badges
- `user_badges` - User badge achievements

## API Endpoints

### Authentication
- `POST /api/register` - Register new user
- `POST /api/login` - Login user
- `POST /api/logout` - Logout user
- `GET /api/user` - Get current user info

### Classes
- `GET /api/classes` - Get user's classes
- `POST /api/classes` - Create new class (teacher only)
- `POST /api/classes/<id>/enroll` - Enroll in class

### Quizzes
- `GET /api/quizzes` - Get quizzes
- `POST /api/quizzes` - Create quiz (teacher only)
- `POST /api/quizzes/<id>/submit` - Submit quiz answers

### Polls
- `GET /api/polls` - Get active polls
- `POST /api/polls` - Create poll (teacher only)
- `POST /api/polls/<id>/vote` - Vote in poll

### Challenges
- `GET /api/challenges` - Get challenges
- `POST /api/challenges` - Create challenge (teacher only)
- `POST /api/challenges/<id>/submit` - Submit challenge

### Attendance
- `POST /api/attendance` - Mark attendance
- `GET /api/attendance/<class_id>` - Get attendance records

### Discussions
- `GET /api/discussions` - Get discussions
- `POST /api/discussions` - Create discussion
- `POST /api/discussions/<id>/replies` - Add reply

### Leaderboard
- `GET /api/leaderboard` - Get leaderboard

### Analytics
- `GET /api/analytics/<class_id>` - Get class analytics (teacher only)

### Recommendations
- `GET /api/recommendations` - Get personalized recommendations

## Points System

- Quiz completion: Points based on quiz difficulty
- Poll participation: +2 points
- Challenge completion: Points based on challenge
- Attendance: +1 point per class
- Discussion creation: +3 points
- Discussion reply: +1 point

## Badges

1. **First Steps** 🎯 - Complete your first quiz
2. **Quiz Master** 🏆 - Score 100% on 5 quizzes
3. **Perfect Attendance** 📅 - Attend 10 classes in a row
4. **Discussion Leader** 💬 - Start 5 discussions
5. **Challenge Champion** ⚡ - Complete 10 challenges

## Development

The application structure:
```
.
├── app.py                 # Flask backend application
├── templates/
│   └── index.html        # Main HTML template
├── static/
│   ├── css/
│   │   └── style.css    # Stylesheet
│   └── js/
│       └── app.js        # Frontend JavaScript
├── requirements.txt       # Python dependencies
├── README.md             # This file
└── elearning.db          # SQLite database (created on first run)
```

## Notes

- The database is automatically initialized on first run
- Default badges are created automatically
- Session-based authentication is used
- All passwords are hashed using SHA-256 (consider upgrading to bcrypt for production)

## Future Enhancements

- Real-time updates using WebSockets
- Mobile app version
- Video integration
- Advanced analytics and reporting
- Email notifications
- File uploads for assignments
- Calendar integration

## License

This project is open source and available for educational purposes.

