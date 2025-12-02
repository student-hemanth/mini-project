# ZUNO Backend API

Backend server for ZUNO AI Assistant with email functionality and task prioritization.

## Features

- 🤖 **AI Chat**: Powered by Google Gemini AI for intelligent conversations
- 📧 **Email Service**: Automatically send emails through natural language commands
- 📋 **Task Prioritization**: AI-powered task priority detection (Red/Orange/Green)
- 🎤 **Voice Support**: Process voice commands same as text chat
- 🔄 **Real-time API**: RESTful API for seamless frontend integration

## Setup Instructions

### 1. Install Python Dependencies

```cmd
cd Backend
pip install -r requirements.txt
```

### 2. Configure Environment Variables

1. Copy `.env.example` to `.env`:
   ```cmd
   copy .env.example .env
   ```

2. Edit `.env` file and add your credentials:

#### Get Gemini API Key:
1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy the key and paste it in `.env` as `GEMINI_API_KEY`

#### Setup Gmail App Password:
1. Go to [Google Account Security](https://myaccount.google.com/security)
2. Enable **2-Step Verification** (if not already enabled)
3. Search for "App passwords" in the settings
4. Select **Mail** and your device type
5. Google will generate a 16-character password
6. Copy this password and paste it in `.env` as `GMAIL_APP_PASSWORD`
7. Add your Gmail address as `GMAIL_EMAIL`

### 3. Run the Server

```cmd
python app.py
```

The server will start on `http://localhost:5000`

## API Endpoints

### Chat & Voice
- `POST /api/chat` - Send a chat message
- `POST /api/voice` - Send a voice transcription

**Request Body:**
```json
{
  "message": "send email to xyz@gmail.com saying hello world"
}
```

**Response:**
```json
{
  "success": true,
  "response": "✅ Email sent successfully to xyz@gmail.com!",
  "action": "email_sent"
}
```

### Tasks
- `GET /api/tasks` - Get all prioritized tasks
- `POST /api/tasks` - Add a new task
- `DELETE /api/tasks/<id>` - Delete a task
- `DELETE /api/tasks/clear` - Clear all tasks

### Health Check
- `GET /api/health` - Check service status

## Usage Examples

### Sending Emails

Just tell ZUNO to send an email naturally:

- "Send email to john@example.com saying meeting at 3pm"
- "Email xyz@gmail.com with message please review the document"
- "Send mail to contact@company.com this is a test message"

### Task Prioritization

Add tasks naturally and they'll be automatically prioritized:

- "Add task: Complete assignment by tomorrow" → 🟠 IMPORTANT
- "Urgent: Submit project today" → 🔴 URGENT
- "Buy groceries" → 🟢 NORMAL

### Regular Chat

- "What are good study tips?"
- "How to manage time effectively?"
- "Tell me a joke"

## Priority Levels

- 🔴 **RED (URGENT)**: Time-sensitive, critical tasks with deadlines
- 🟠 **ORANGE (IMPORTANT)**: Significant tasks that should be prioritized
- 🟢 **GREEN (NORMAL)**: Routine tasks that can be done anytime

## Troubleshooting

### Email Not Sending
- Verify Gmail credentials in `.env`
- Ensure you're using **App Password**, not regular password
- Check that 2-Step Verification is enabled on your Google account
- Verify recipient email address is valid

### Gemini API Errors
- Verify API key is correct in `.env`
- Check API quota at [Google AI Studio](https://makersuite.google.com/)
- Ensure internet connection is active

### Server Won't Start
- Check if port 5000 is available
- Verify all dependencies are installed: `pip install -r requirements.txt`
- Check Python version (requires Python 3.7+)

## Project Structure

```
Backend/
├── app.py                    # Main Flask application
├── requirements.txt          # Python dependencies
├── .env.example             # Environment variables template
├── .env                     # Your credentials (create this)
└── services/
    ├── __init__.py          # Package initializer
    ├── email_service.py     # Email sending functionality
    └── task_prioritizer.py  # Task priority detection
```

## Security Notes

- Never commit `.env` file to version control
- Keep your API keys and passwords secure
- Use App Passwords instead of regular Gmail passwords
- The `.env` file is already in `.gitignore`

## Support

For issues or questions:
1. Check the troubleshooting section
2. Verify all environment variables are set correctly
3. Check the console output for detailed error messages

## License

This project is part of the ZUNO AI Assistant system.
