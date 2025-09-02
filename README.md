# 🤖 AI Workout Assistant

A Python/Django-based AI workout chat assistant that allows users to track workouts using natural language and receive AI-powered analysis and recommendations.

## ✨ Features

- **Natural Language Processing**: Describe workouts in plain English
- **AI-Powered Parsing**: Uses OpenAI GPT to convert text to structured data
- **Progress Analysis**: Track trends and get personalized recommendations
- **Multiple Interfaces**: CLI chat command and modern web interface
- **Persistent Storage**: SQLite database with Django ORM
- **Real-time Updates**: Edit and update previous workout entries

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- OpenAI API key
- Virtual environment (recommended)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd track-gym-progress-app
   ```

2. **Create and activate virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install django openai python-dotenv
   ```

4. **Configure environment variables**
   ```bash
   # Copy the .env file and add your OpenAI API key
   cp .env.example .env
   # Edit .env and add your OPENAI_API_KEY
   ```

5. **Run database migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

6. **Create superuser (optional)**
   ```bash
   python manage.py createsuperuser
   ```

## 🎯 Usage

### CLI Chat Interface

Start an interactive chat session:

```bash
# Start chat
python manage.py chat

# Run demo mode
python manage.py chat --demo
```

**Example CLI session:**
```
🤖 Welcome to the AI Workout Assistant!

👤 You: Bench press 60kg x8, felt easy
🤖 Assistant: ✅ Logged: bench press - 60.0kg x8 on 2024-01-15 10:30:00
Feedback: felt easy

👤 You: How am I doing on bench press?
🤖 Assistant: Your bench press is showing good progress! Over 30 days, you've done 5 workouts with an average of 62.5kg x8 reps. Keep it up!

💡 Recommendations:
1. Great progress! bench press weight is increasing. Keep adding weight gradually when you can complete all sets with good form.
2. Try to do bench press at least 2-3 times per week for consistent progress.
3. Always prioritize proper form over weight. Consider recording your sets to check technique.
```

### Web Interface

1. **Start the development server**
   ```bash
   python manage.py runserver
   ```

2. **Open your browser**
   Navigate to `http://localhost:8000`

3. **Features available:**
   - 💬 **Chat Interface**: Natural language workout logging
   - 📊 **Workout List**: View and filter all workouts
   - 📈 **Exercise Analysis**: Detailed progress analysis
   - ⚙️ **Admin Panel**: Manage data at `/admin`

## 💬 Chat Examples

### Logging Workouts
```
"Bench press 60kg x8, felt easy"
"Deadlift 100kg x5, hard"
"Squat 80kg x6, good form"
"Overhead press 40kg x6, challenging"
```

### Asking for Analysis
```
"How am I doing on bench press?"
"Show me my progress on deadlift"
"Analyze my squat performance"
"What's my trend on overhead press?"
```

### Updating Workouts
```
"Update bench press to 65kg x8"
"Change deadlift to 105kg x5"
"Correct squat to 85kg x6"
```

### Special Commands
```
"help" - Show help information
"history" - Show recent workouts
"summary" - Show exercise summary
"quit" - Exit chat session
```

## 🏗️ Architecture

### Core Components

1. **Models** (`workouts/models.py`)
   - `Workout`: Stores exercise, weight, reps, feedback, and date

2. **AI Parser** (`workouts/ai_parser.py`)
   - `WorkoutAIParser`: Converts natural language to structured data
   - Uses OpenAI GPT for intelligent parsing
   - Handles workout entries, analysis requests, and updates

3. **Analysis Engine** (`workouts/analysis.py`)
   - `WorkoutAnalyzer`: Provides progress analysis and recommendations
   - Calculates trends (increasing, plateaued, decreasing)
   - Generates personalized workout advice

4. **Chat Interface** (`workouts/chat.py`)
   - `WorkoutChatAssistant`: Main coordinator for user interactions
   - Handles message processing and response generation

5. **Web Views** (`workouts/views.py`)
   - Chat interface, workout list, and analysis views
   - RESTful API endpoints for AJAX interactions

### Data Flow

```
User Message → AI Parser → Chat Assistant → Database/Analysis → Response
     ↓              ↓            ↓              ↓           ↓
Natural Text → Structured Data → Processing → Storage → AI Response
```

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the project root:

```env
# OpenAI Configuration
OPENAI_API_KEY=your_openai_api_key_here

# Django Configuration
DEBUG=True
SECRET_KEY=your-secret-key-here
```

### Django Settings

Key settings in `workout_assistant/settings.py`:

- `INSTALLED_APPS`: Includes 'workouts' app
- `OPENAI_API_KEY`: Loaded from environment
- `DATABASES`: SQLite configuration
- `TEMPLATES`: Django template engine setup

## 📊 Database Schema

### Workout Model

```python
class Workout(models.Model):
    exercise = models.CharField(max_length=100)
    weight = models.FloatField(help_text="Weight in kg")
    reps = models.IntegerField()
    feedback = models.TextField(blank=True)
    date = models.DateTimeField(auto_now_add=True)
```

## 🚀 Deployment

### Production Considerations

1. **Environment Variables**
   - Set `DEBUG=False`
   - Use strong `SECRET_KEY`
   - Configure production database

2. **Static Files**
   ```bash
   python manage.py collectstatic
   ```

3. **Database**
   - Consider PostgreSQL for production
   - Set up proper backups

4. **Security**
   - Configure `ALLOWED_HOSTS`
   - Use HTTPS in production
   - Secure API keys

## 🧪 Testing

### Run Tests
```bash
python manage.py test workouts
```

### Manual Testing
1. Start the development server
2. Use the CLI chat interface
3. Test the web interface
4. Verify data persistence

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Built with Django and OpenAI GPT
- Inspired by the need for simple workout tracking
- Uses modern web technologies for responsive design

## 📞 Support

For questions or issues:
1. Check the documentation
2. Review existing issues
3. Create a new issue with details

---

**Happy lifting! 💪**
