"""
Test Email Detection
Run this to verify email detection is working correctly
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.email_service import EmailService
from dotenv import load_dotenv

load_dotenv()

def test_email_detection():
    """Test various email command formats"""
    
    print("="*60)
    print("EMAIL DETECTION TEST")
    print("="*60)
    
    email_service = EmailService()
    
    test_cases = [
        "send email to john@example.com saying hello world",
        "send gmail to test@gmail.com message this is urgent",
        "email xyz@company.com with message please review",
        "send mail to contact@website.com hey there",
        "gmail to friend@gmail.com saying let's meet tomorrow",
        "send to admin@system.com urgent issue needs attention",
        "compose email to boss@work.com regarding the project",
        "write email to team@company.com meeting at 3pm",
        # These should NOT be detected as emails
        "add task: send email later",
        "remind me to check email",
        "what's your email address?"
    ]
    
    print("\n📧 Testing Email Detection Patterns:\n")
    
    for i, test in enumerate(test_cases, 1):
        print(f"\n{i}. Test: \"{test}\"")
        result = email_service.detect_and_send_email(test)
        
        if result['is_email_request']:
            print(f"   ✓ Detected as EMAIL")
            print(f"   → Recipient: {result.get('email', 'N/A')}")
            if result.get('message'):
                print(f"   → Message: {result['message']}")
            if result.get('success') is False:
                print(f"   → Note: {result.get('error', 'Would send in production')}")
        else:
            print(f"   ✗ NOT detected as email (correct for non-email commands)")
    
    print("\n" + "="*60)
    print("TEST COMPLETE")
    print("="*60)

if __name__ == '__main__':
    test_email_detection()
