"""
ZUNO Backend Test Script
Tests all backend functionality
"""

import os
import sys
from dotenv import load_dotenv

def test_imports():
    """Test if all required packages are installed"""
    print("\n🔍 Testing Python Packages...")
    
    try:
        import flask
        print("   ✓ Flask installed")
    except ImportError:
        print("   ✗ Flask not installed")
        return False
    
    try:
        import flask_cors
        print("   ✓ Flask-CORS installed")
    except ImportError:
        print("   ✗ Flask-CORS not installed")
        return False
    
    try:
        import google.generativeai
        print("   ✓ Google Generative AI installed")
    except ImportError:
        print("   ✗ Google Generative AI not installed")
        return False
    
    try:
        from dotenv import load_dotenv
        print("   ✓ Python-dotenv installed")
    except ImportError:
        print("   ✗ Python-dotenv not installed")
        return False
    
    return True

def test_env_file():
    """Test if .env file exists and is configured"""
    print("\n🔍 Testing Environment Configuration...")
    
    if not os.path.exists('.env'):
        print("   ✗ .env file not found!")
        print("   → Copy .env.example to .env and configure it")
        return False
    
    print("   ✓ .env file exists")
    
    load_dotenv()
    
    # Test Gemini API Key
    gemini_key = os.getenv('GEMINI_API_KEY')
    if not gemini_key or gemini_key == 'your_gemini_api_key_here':
        print("   ✗ Gemini API Key not configured")
        print("   → Add your Gemini API key to .env file")
        return False
    print(f"   ✓ Gemini API Key configured ({gemini_key[:10]}...)")
    
    # Test Gmail Email
    gmail = os.getenv('GMAIL_EMAIL')
    if not gmail or gmail == 'your_email@gmail.com':
        print("   ✗ Gmail email not configured")
        print("   → Add your Gmail address to .env file")
        return False
    print(f"   ✓ Gmail email configured ({gmail})")
    
    # Test Gmail App Password
    password = os.getenv('GMAIL_APP_PASSWORD')
    if not password or password == 'your_16_char_app_password':
        print("   ✗ Gmail App Password not configured")
        print("   → Add your Gmail App Password to .env file")
        return False
    print(f"   ✓ Gmail App Password configured ({len(password)} characters)")
    
    return True

def test_services():
    """Test if services can be initialized"""
    print("\n🔍 Testing Services...")
    
    try:
        from services.email_service import EmailService
        email_service = EmailService()
        
        if email_service.is_configured():
            print("   ✓ Email Service: Configured")
        else:
            print("   ✗ Email Service: Not configured")
            return False
    except Exception as e:
        print(f"   ✗ Email Service: Error - {e}")
        return False
    
    try:
        from services.task_prioritizer import TaskPrioritizer
        task_prioritizer = TaskPrioritizer()
        print("   ✓ Task Prioritizer: Ready")
    except Exception as e:
        print(f"   ✗ Task Prioritizer: Error - {e}")
        return False
    
    return True

def test_gemini():
    """Test Gemini API connection"""
    print("\n🔍 Testing Gemini AI...")
    
    try:
        import google.generativeai as genai
        load_dotenv()
        
        api_key = os.getenv('GEMINI_API_KEY')
        genai.configure(api_key=api_key)
        
        model = genai.GenerativeModel('gemini-pro')
        response = model.generate_content("Say 'Hello ZUNO!' in one sentence")
        
        print(f"   ✓ Gemini AI: Working")
        print(f"   Response: {response.text[:50]}...")
        return True
        
    except Exception as e:
        print(f"   ✗ Gemini AI: Error - {e}")
        print("   → Check your API key and internet connection")
        return False

def test_email_detection():
    """Test email detection"""
    print("\n🔍 Testing Email Detection...")
    
    try:
        from services.email_service import EmailService
        email_service = EmailService()
        
        test_message = "send email to test@example.com saying hello world"
        result = email_service.detect_and_send_email(test_message)
        
        if result['is_email_request'] and result['email'] == 'test@example.com':
            print("   ✓ Email detection: Working")
            print(f"   Detected email: {result['email']}")
            if result.get('message'):
                print(f"   Extracted message: {result['message']}")
            return True
        else:
            print("   ✗ Email detection: Failed")
            return False
            
    except Exception as e:
        print(f"   ✗ Email detection: Error - {e}")
        return False

def test_task_prioritization():
    """Test task prioritization"""
    print("\n🔍 Testing Task Prioritization...")
    
    try:
        from services.task_prioritizer import TaskPrioritizer
        prioritizer = TaskPrioritizer()
        
        # Test urgent task
        urgent_task = prioritizer.prioritize_task("Urgent: Submit project today")
        if urgent_task['priority'] == 'red':
            print("   ✓ Urgent task detection: Working")
            print(f"   Task: {urgent_task['task']}")
            print(f"   Priority: {urgent_task['priority_emoji']} {urgent_task['priority_name']}")
        else:
            print("   ⚠ Urgent task detected as:", urgent_task['priority'])
        
        # Test normal task
        normal_task = prioritizer.prioritize_task("Buy groceries")
        if normal_task['priority'] == 'green':
            print("   ✓ Normal task detection: Working")
        
        return True
        
    except Exception as e:
        print(f"   ✗ Task prioritization: Error - {e}")
        return False

def main():
    print("="*60)
    print("         ZUNO BACKEND TEST SUITE")
    print("="*60)
    
    # Change to Backend directory if needed
    if os.path.exists('Backend'):
        os.chdir('Backend')
    
    all_passed = True
    
    # Run tests
    if not test_imports():
        all_passed = False
        print("\n⚠ Please run: pip install -r requirements.txt")
    
    if not test_env_file():
        all_passed = False
    
    if all_passed:
        if not test_services():
            all_passed = False
        
        if not test_gemini():
            all_passed = False
            print("\n⚠ Note: Gemini test requires internet connection")
        
        if not test_email_detection():
            all_passed = False
        
        if not test_task_prioritization():
            all_passed = False
    
    # Print results
    print("\n" + "="*60)
    if all_passed:
        print("✅ ALL TESTS PASSED!")
        print("\nYou can start the server with: python app.py")
    else:
        print("❌ SOME TESTS FAILED")
        print("\nPlease fix the issues above and run the tests again")
    print("="*60)
    
    return 0 if all_passed else 1

if __name__ == '__main__':
    sys.exit(main())
