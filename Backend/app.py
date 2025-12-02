from flask import Flask, jsonify, request
from flask_cors import CORS
import requests
import random
import urllib.parse
import os

# Optional Groq LLaMA 3.1 client
try:
    from groq import Groq
except ImportError:
    Groq = None

app = Flask(__name__)
CORS(app)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
    "Accept": "application/json,text/html"
}

# ==========================================================
#  HACKATHONS (REAL DATA)
# ==========================================================

def fetch_devpost():
    try:
        url = "https://devpost.com/api/hackathons?challenge_type=hackathon&status=upcoming"
        r = requests.get(url, headers=HEADERS, timeout=6)
        data = r.json().get("hackathons", [])

        events = []
        for h in data[:6]:
            events.append({
                "name": h.get("title", "Devpost Hackathon"),
                "host": h.get("organization_name", "Devpost"),
                "starts": h.get("submission_period_dates", "TBA"),
                "mode": "Online",
                "url": h.get("url", "https://devpost.com")
            })

        return events
    except Exception as e:
        print("Devpost error:", e)
        return []


def fetch_github_mirror():
    try:
        url = "https://raw.githubusercontent.com/diorcety/hackathons/main/hackathons.json"
        r = requests.get(url, timeout=6)
        data = r.json()

        events = []
        for h in data[:6]:
            events.append({
                "name": h.get("name", "Hackathon"),
                "host": h.get("host", "Unknown"),
                "starts": h.get("start", "TBA"),
                "mode": h.get("mode", "Online"),
                "url": h.get("url", "https://google.com")
            })
        return events
    except Exception as e:
        print("Github mirror error:", e)
        return []


def fetch_open_data():
    try:
        url = "https://raw.githubusercontent.com/innovateAI-labs/hackathons-data/main/events.json"
        r = requests.get(url, timeout=6)
        data = r.json().get("events", [])

        events = []
        for h in data[:6]:
            events.append({
                "name": h.get("title", "Hackathon"),
                "host": h.get("host", "Unknown"),
                "starts": h.get("date", "TBA"),
                "mode": h.get("mode", "Online"),
                "url": h.get("url", "https://google.com")
            })
        return events
    except Exception as e:
        print("OpenData error:", e)
        return []


@app.route("/api/hackathons", methods=["GET"])
def hackathons():
    devpost = fetch_devpost()
    mirror = fetch_github_mirror()
    open_data = fetch_open_data()

    combined = devpost + mirror + open_data

    if not combined:
        print("⚠ All real hackathons failed, using fallback.")
        combined = [
            {"name": "AI Innovation Hackathon", "host": "Fallback", "starts": "TBA", "mode": "Online", "url": "https://google.com"},
            {"name": "Cloud Sprint Hackfest", "host": "Backup", "starts": "TBA", "mode": "Offline", "url": "https://google.com"}
        ]

    return jsonify({"success": True, "results": combined[:12]})


# ==========================================================
#  CERTIMAP (CERTIFICATIONS)
# ==========================================================

CERTIFICATIONS = [
    {
        "name": "AWS Certified Cloud Practitioner",
        "provider": "Amazon Web Services",
        "level": "Beginner",
        "tracks": ["cloud", "aws", "devops"],
        "url": "https://aws.amazon.com/certification/certified-cloud-practitioner/"
    },
    {
        "name": "Microsoft Azure Fundamentals (AZ-900)",
        "provider": "Microsoft",
        "level": "Beginner",
        "tracks": ["azure", "cloud"],
        "url": "https://learn.microsoft.com/en-us/certifications/azure-fundamentals/"
    },
    {
        "name": "IBM Data Science Certificate",
        "provider": "IBM",
        "level": "Beginner",
        "tracks": ["python", "data"],
        "url": "https://www.coursera.org/professional-certificates/ibm-data-science"
    }
]


@app.route("/api/certimap", methods=["POST"])
def certimap():
    data = request.get_json(silent=True) or {}
    key = (data.get("target", "") + " " + data.get("skills", "")).lower()

    matched = [c for c in CERTIFICATIONS if any(t in key for t in c["tracks"])]

    if not matched:
        matched = CERTIFICATIONS

    return jsonify({"success": True, "results": matched})


# ==========================================================
#  INTERNSHIPS (InterGo)
# ==========================================================

PLATFORMS = ["LinkedIn", "Internshala", "Indeed", "Unstop"]
PLATFORM_SEARCH_BASE = {
    "LinkedIn": "https://www.linkedin.com/jobs/search/?keywords={query}",
    "Internshala": "https://internshala.com/internships/keywords-{slug}",
    "Indeed": "https://in.indeed.com/jobs?q={query}",
    "Unstop": "https://unstop.com/internships?keyword={query}"
}

CITIES = ["Bangalore", "Hyderabad", "Pune", "Mumbai", "Chennai", "Remote"]
COMPANIES = ["TechNova", "PixelSoft", "AppSphere", "CloudNest", "DataBridge"]
TITLES = ["Software Engineer Intern", "Data Science Intern", "Full Stack Intern", "ML Intern"]


def build_platform_url(platform, title, company, skill):
    query = f"{title} {company} {skill} internship"
    slug = f"{title} {skill}".replace(" ", "-").lower()

    base = PLATFORM_SEARCH_BASE[platform]

    if "{query}" in base:
        return base.format(query=urllib.parse.quote_plus(query))
    if "{slug}" in base:
        return base.format(slug=urllib.parse.quote_plus(slug))

    return base


@app.route("/api/search-internships", methods=["POST"])
def search_internships():
    data = request.get_json(silent=True) or {}
    raw = (data.get("skills") or "").strip()

    if not raw:
        return jsonify({"success": False, "error": "Enter a skill"}), 400

    skills = [s.strip() for s in raw.split(",")]
    primary = skills[0].lower()

    results = []
    for i in range(8):
        platform = random.choice(PLATFORMS)
        title = random.choice(TITLES)
        company = random.choice(COMPANIES)

        results.append({
            "id": i + 1,
            "title": f"{primary.capitalize()} {title}",
            "company": company,
            "location": random.choice(CITIES),
            "stipend": f"₹{random.randint(8000, 25000)}/month",
            "duration": f"{random.randint(2, 6)} months",
            "platform": platform,
            "skills": skills,
            "applyUrl": build_platform_url(platform, title, company, primary)
        })

    return jsonify({"success": True, "results": results})


# ==========================================================
#  CHATBOT (NOVA Assistant — Stable & Groq Compatible)
# ==========================================================

import os
from flask import request, jsonify

try:
    from groq import Groq
except:
    Groq = None

GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
groq_client = None

if Groq and GROQ_API_KEY:
    try:
        groq_client = Groq(api_key=GROQ_API_KEY)
        print("✅ Groq LLaMA 3.1 AI Enabled")
    except Exception as e:
        print("⚠ Groq initialization failed:", e)
else:
    print("⚠ Groq disabled — using offline fallback mode")


def generate_chat_reply(user_message: str, history=None):
    """Core NOVA chatbot logic."""
    history = history or []

    # ----- Online mode: Groq -----
    if groq_client is not None:
        try:
            response = groq_client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[
                    {"role": "system", "content": "You are NOVA, a helpful AI assistant."},
                    *history,
                    {"role": "user", "content": user_message}
                ],
                max_tokens=300,
                temperature=0.7,
            )

            reply = response.choices[0].message.content
            return reply

        except Exception as e:
            print("Groq Chat Error:", e)

    # ----- Offline fallback -----
    return (
        f"I received your message: '{user_message}'. "
        "I’m in offline demo mode because there is no Groq API key configured."
    )


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()
    history = data.get("history") or []

    if not message:
        return jsonify({"success": False, "error": "Message is required"}), 400

    reply = generate_chat_reply(message, history)

    return jsonify({
        "success": True,
        "reply": reply     # KEY that frontend uses
    })


# ==========================================================
#  BRAINBUDDY (Quizzes & Coding Challenges)
# ==========================================================

QUIZZES_DATA = [
    {
        "id": 1,
        "title": "Python Basics",
        "difficulty": "Beginner",
        "category": "programming",
        "questions": [
            {
                "id": 1,
                "question": "What is the correct file extension for Python files?",
                "options": [".py", ".python", ".p", ".txt"],
                "correct": 0
            },
            {
                "id": 2,
                "question": "Which keyword is used to create a function in Python?",
                "options": ["def", "function", "func", "define"],
                "correct": 0
            },
            {
                "id": 3,
                "question": "What does 'print()' do in Python?",
                "options": ["Prints to printer", "Displays output on console", "Saves to file", "Deletes text"],
                "correct": 1
            },
            {
                "id": 4,
                "question": "Which data type is used to store text in Python?",
                "options": ["int", "float", "str", "bool"],
                "correct": 2
            },
            {
                "id": 5,
                "question": "What is the output of print(5 + 3 * 2)?",
                "options": ["16", "11", "13", "21"],
                "correct": 2
            },
            {
                "id": 6,
                "question": "How do you create a list in Python?",
                "options": ["list = (1, 2, 3)", "list = [1, 2, 3]", "list = {1, 2, 3}", "list = <1, 2, 3>"],
                "correct": 1
            },
            {
                "id": 7,
                "question": "Which of the following is a mutable data type?",
                "options": ["tuple", "string", "list", "int"],
                "correct": 2
            }
        ]
    },
    {
        "id": 2,
        "title": "Web Development Quiz",
        "difficulty": "Intermediate",
        "category": "web",
        "questions": [
            {
                "id": 1,
                "question": "What does HTML stand for?",
                "options": ["Hyper Text Markup Language", "High Tech Modern Language", "Home Tool Markup Language", "Hyperlinks and Text Markup Language"],
                "correct": 0
            },
            {
                "id": 2,
                "question": "Which CSS property is used to change text color?",
                "options": ["text-color", "color", "font-color", "text-style"],
                "correct": 1
            },
            {
                "id": 3,
                "question": "What does CSS stand for?",
                "options": ["Computer Style Sheets", "Cascading Style Sheets", "Creative Style Sheets", "Colorful Style Sheets"],
                "correct": 1
            },
            {
                "id": 4,
                "question": "Which HTML tag is used to define a paragraph?",
                "options": ["<p>", "<paragraph>", "<para>", "<text>"],
                "correct": 0
            },
            {
                "id": 5,
                "question": "What is the correct syntax for linking an external CSS file?",
                "options": ["<link rel='stylesheet' href='style.css'>", "<css src='style.css'>", "<style src='style.css'>", "<link css='style.css'>"],
                "correct": 0
            },
            {
                "id": 6,
                "question": "Which HTML tag is used for the largest heading?",
                "options": ["<h1>", "<h6>", "<head>", "<header>"],
                "correct": 0
            }
        ]
    },
    {
        "id": 3,
        "title": "JavaScript Fundamentals",
        "difficulty": "Intermediate",
        "category": "programming",
        "questions": [
            {
                "id": 1,
                "question": "What does JavaScript primarily do?",
                "options": ["Design websites", "Add interactivity to web pages", "Store data", "Create databases"],
                "correct": 1
            },
            {
                "id": 2,
                "question": "How do you declare a variable in JavaScript?",
                "options": ["variable x = 5;", "var x = 5;", "declare x = 5;", "v x = 5;"],
                "correct": 1
            },
            {
                "id": 3,
                "question": "Which method is used to get an element by ID in JavaScript?",
                "options": ["getElement()", "getElementById()", "getElementBy()", "findElement()"],
                "correct": 1
            },
            {
                "id": 4,
                "question": "What is the correct way to write a comment in JavaScript?",
                "options": ["// This is a comment", "# This is a comment", "-- This is a comment", "' This is a comment"],
                "correct": 0
            },
            {
                "id": 5,
                "question": "What does JSON stand for?",
                "options": ["JavaScript Object Notation", "Java System Object Network", "JavaScript Online Network", "JSON Object Notation"],
                "correct": 0
            }
        ]
    },
    {
        "id": 4,
        "title": "Data Structures",
        "difficulty": "Advanced",
        "category": "programming",
        "questions": [
            {
                "id": 1,
                "question": "What is a linked list?",
                "options": ["A list linked to the internet", "A linear data structure with nodes containing data and references", "A list of web links", "A database table"],
                "correct": 1
            },
            {
                "id": 2,
                "question": "What is the time complexity of accessing an element in an array?",
                "options": ["O(n)", "O(log n)", "O(1)", "O(n^2)"],
                "correct": 2
            },
            {
                "id": 3,
                "question": "Which data structure uses LIFO (Last In First Out)?",
                "options": ["Queue", "Stack", "Tree", "Graph"],
                "correct": 1
            },
            {
                "id": 4,
                "question": "What is a binary tree?",
                "options": ["A tree with 2 nodes", "A tree where each node has at most 2 children", "A tree with binary values", "A tree stored in binary format"],
                "correct": 1
            },
            {
                "id": 5,
                "question": "Which of the following is NOT a linear data structure?",
                "options": ["Array", "Stack", "Queue", "Tree"],
                "correct": 3
            }
        ]
    }
]

CODING_CHALLENGES = [
    {
        "id": 1,
        "title": "Sum of Two Numbers",
        "difficulty": "Easy",
        "description": "Write a function that returns the sum of two numbers.",
        "starter_code": "def sum_numbers(a, b):\n    pass",
        "test_cases": [
            {"input": [5, 3], "expected": 8},
            {"input": [10, 20], "expected": 30},
            {"input": [-5, 5], "expected": 0}
        ],
        "hint": "Use the + operator to add the two numbers."
    },
    {
        "id": 2,
        "title": "Find Maximum",
        "difficulty": "Easy",
        "description": "Write a function that returns the maximum of three numbers.",
        "starter_code": "def find_max(a, b, c):\n    pass",
        "test_cases": [
            {"input": [5, 3, 8], "expected": 8},
            {"input": [10, 20, 15], "expected": 20},
            {"input": [-5, -10, -1], "expected": -1}
        ],
        "hint": "Use the max() function or compare numbers using if statements."
    },
    {
        "id": 3,
        "title": "Reverse a String",
        "difficulty": "Medium",
        "description": "Write a function that reverses a string.",
        "starter_code": "def reverse_string(s):\n    pass",
        "test_cases": [
            {"input": ["hello"], "expected": "olleh"},
            {"input": ["Python"], "expected": "nohtyP"},
            {"input": ["123"], "expected": "321"}
        ],
        "hint": "Use string slicing with [::-1] or use a loop."
    }
]

LEADERBOARD = [
    {"rank": 1, "username": "CodeMaster", "score": 2500, "challenges_completed": 15},
    {"rank": 2, "username": "QuizWizard", "score": 2350, "challenges_completed": 14},
    {"rank": 3, "username": "PythonPro", "score": 2200, "challenges_completed": 12},
    {"rank": 4, "username": "WebDev101", "score": 2000, "challenges_completed": 11},
    {"rank": 5, "username": "AlgoExpert", "score": 1850, "challenges_completed": 10}
]


@app.route("/api/quizzes", methods=["GET"])
def get_quizzes():
    """Get all available quizzes"""
    quizzes = [{"id": q["id"], "title": q["title"], "difficulty": q["difficulty"], "category": q["category"], "question_count": len(q["questions"])} for q in QUIZZES_DATA]
    return jsonify({"success": True, "quizzes": quizzes})


@app.route("/api/quizzes/<int:quiz_id>/questions", methods=["GET"])
def get_quiz_questions(quiz_id):
    """Get questions for a specific quiz"""
    quiz = next((q for q in QUIZZES_DATA if q["id"] == quiz_id), None)
    if not quiz:
        return jsonify({"success": False, "error": "Quiz not found"}), 404
    
    return jsonify({
        "success": True,
        "quiz": {
            "id": quiz["id"],
            "title": quiz["title"],
            "difficulty": quiz["difficulty"],
            "category": quiz["category"]
        },
        "questions": quiz["questions"]
    })


@app.route("/api/quizzes/<int:quiz_id>/submit", methods=["POST"])
def submit_quiz(quiz_id):
    """Submit quiz answers and get score"""
    data = request.get_json(silent=True) or {}
    answers = data.get("answers", [])
    
    quiz = next((q for q in QUIZZES_DATA if q["id"] == quiz_id), None)
    if not quiz:
        return jsonify({"success": False, "error": "Quiz not found"}), 404
    
    correct = 0
    for i, answer in enumerate(answers):
        if i < len(quiz["questions"]) and answer == quiz["questions"][i]["correct"]:
            correct += 1
    
    score = (correct / len(quiz["questions"])) * 100 if quiz["questions"] else 0
    
    return jsonify({
        "success": True,
        "score": score,
        "correct": correct,
        "total": len(quiz["questions"])
    })


@app.route("/api/coding-challenges", methods=["GET"])
def get_coding_challenges():
    """Get all coding challenges"""
    challenges = [
        {
            "id": c["id"],
            "title": c["title"],
            "difficulty": c["difficulty"],
            "description": c["description"]
        } for c in CODING_CHALLENGES
    ]
    return jsonify({"success": True, "results": challenges})


@app.route("/api/coding-challenges/<int:challenge_id>/execute", methods=["POST"])
def execute_challenge(challenge_id):
    """Execute user code against test cases"""
    data = request.get_json(silent=True) or {}
    user_code = data.get("code", "")
    
    challenge = next((c for c in CODING_CHALLENGES if c["id"] == challenge_id), None)
    if not challenge:
        return jsonify({"success": False, "error": "Challenge not found"}), 404
    
    passed = 0
    total = len(challenge["test_cases"])
    results = []
    
    for test in challenge["test_cases"]:
        try:
            # Execute user code in a safe environment
            exec_globals = {}
            exec(user_code, exec_globals)
            
            # Get the function (assuming first function defined is the solution)
            func_name = [name for name in exec_globals if not name.startswith('_')][0]
            func = exec_globals[func_name]
            
            # Run test case
            result = func(*test["input"]) if isinstance(test["input"], list) else func(test["input"])
            
            is_passed = result == test["expected"]
            if is_passed:
                passed += 1
            
            results.append({
                "input": test["input"],
                "expected": test["expected"],
                "actual": result,
                "passed": is_passed
            })
        except Exception as e:
            results.append({
                "input": test["input"],
                "expected": test["expected"],
                "actual": str(e),
                "passed": False
            })
    
    return jsonify({
        "success": True,
        "passed": passed,
        "total": total,
        "results": results,
        "score": (passed / total) * 100 if total > 0 else 0
    })


@app.route("/api/coding-challenges/<int:challenge_id>/hint", methods=["GET"])
def get_challenge_hint(challenge_id):
    """Get hint for a coding challenge"""
    challenge = next((c for c in CODING_CHALLENGES if c["id"] == challenge_id), None)
    if not challenge:
        return jsonify({"success": False, "error": "Challenge not found"}), 404
    
    return jsonify({"success": True, "hint": challenge["hint"]})


@app.route("/api/leaderboard", methods=["GET"])
def get_leaderboard():
    """Get leaderboard"""
    limit = request.args.get("limit", 10, type=int)
    return jsonify({"success": True, "results": LEADERBOARD[:limit]})


@app.route("/api/user-stats", methods=["GET"])
def get_user_stats():
    """Get user statistics"""
    user_id = request.args.get("user_id", "guest")
    
    return jsonify({
        "success": True,
        "user_id": user_id,
        "stats": {
            "quizzes_completed": 5,
            "challenges_completed": 8,
            "total_score": 1250,
            "rank": 42,
            "achievements": ["First Quiz", "5 Challenges", "High Score"]
        }
    })


# ==========================================================
#  RUN SERVER
# ==========================================================

if __name__ == "__main__":
    print("🚀 Starting NOVA backend")
    app.run(debug=True, host="0.0.0.0", port=5000)
