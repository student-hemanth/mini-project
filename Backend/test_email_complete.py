"""
Complete Email System Test
Tests email detection and message extraction with detailed output
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.email_service import EmailService
from dotenv import load_dotenv

load_dotenv()

def test_email_with_details():
    """Test email detection with detailed logging"""
    
    print("\n" + "="*70)
    print("           🧪 ZUNO EMAIL SYSTEM - COMPLETE TEST")
    print("="*70)
    
    email_service = EmailService()
    
    # Check configuration
    print("\n📋 System Configuration:")
    print(f"   Email Configured: {email_service.is_configured()}")
    print(f"   Gmail Account: {os.getenv('GMAIL_EMAIL', 'NOT SET')}")
    print(f"   Gemini API: {'SET' if os.getenv('GEMINI_API_KEY') else 'NOT SET'}")
    
    # Test cases - typical voice commands
    test_cases = [
        {
            "input": "send gmail to test@example.com saying hello world",
            "expected_email": "test@example.com",
            "expected_message": "hello world"
        },
        {
            "input": "send email to john@company.com urgent meeting at 3pm",
            "expected_email": "john@company.com",
            "expected_message": "urgent meeting at 3pm"
        },
        {
            "input": "email xyz@gmail.com with message please review the document",
            "expected_email": "xyz@gmail.com",
            "expected_message": "please review the document"
        },
        {
            "input": "gmail to friend@example.com hey there let's catch up",
            "expected_email": "friend@example.com",
            "expected_message": "hey there let's catch up"
        },
        {
            "input": "send mail to boss@work.com can we schedule a meeting tomorrow",
            "expected_email": "boss@work.com",
            "expected_message": "can we schedule a meeting tomorrow"
        },
        {
            "input": "send gmail to support@website.com this is a test message from zuno",
            "expected_email": "support@website.com",
            "expected_message": "this is a test message from zuno"
        }
    ]
    
    print("\n" + "="*70)
    print("🧪 RUNNING TESTS")
    print("="*70)
    
    passed = 0
    failed = 0
    
    for i, test in enumerate(test_cases, 1):
        print(f"\n{'─'*70}")
        print(f"TEST {i}/{len(test_cases)}")
        print(f"{'─'*70}")
        print(f"Input: \"{test['input']}\"")
        print(f"\nExpected:")
        print(f"  • Email: {test['expected_email']}")
        print(f"  • Message: {test['expected_message']}")
        
        # Run detection
        result = email_service.detect_and_send_email(test['input'])
        
        print(f"\nActual Result:")
        if result['is_email_request']:
            print(f"  ✓ Detected as EMAIL")
            print(f"  • Recipient: {result.get('email', 'N/A')}")
            print(f"  • Message: {result.get('message', 'N/A')}")
            
            # Check if correct
            email_correct = result.get('email') == test['expected_email']
            message_extracted = result.get('message') and len(result.get('message', '')) > 2
            
            print(f"\n Verification:")
            print(f"  Email Match: {'✅ PASS' if email_correct else '❌ FAIL'}")
            print(f"  Message Extracted: {'✅ PASS' if message_extracted else '❌ FAIL'}")
            
            if result.get('success') is False:
                print(f"  Note: Would send email (SMTP may not be configured)")
            
            if email_correct and message_extracted:
                passed += 1
                print(f"\n✅ TEST {i} PASSED")
            else:
                failed += 1
                print(f"\n❌ TEST {i} FAILED")
        else:
            print(f"  ✗ NOT detected as email")
            failed += 1
            print(f"\n❌ TEST {i} FAILED")
    
    # Summary
    print(f"\n{'='*70}")
    print("📊 TEST SUMMARY")
    print(f"{'='*70}")
    print(f"Total Tests: {len(test_cases)}")
    print(f"✅ Passed: {passed}")
    print(f"❌ Failed: {failed}")
    print(f"Success Rate: {(passed/len(test_cases)*100):.1f}%")
    
    if passed == len(test_cases):
        print(f"\n🎉 ALL TESTS PASSED! Email system is working correctly!")
    elif passed > 0:
        print(f"\n⚠️  Some tests failed. Check the logs above for details.")
    else:
        print(f"\n❌ All tests failed. Check your configuration.")
    
    print(f"{'='*70}\n")
    
    return passed == len(test_cases)

def test_live_email():
    """Test sending an actual email"""
    
    print("\n" + "="*70)
    print("           📧 LIVE EMAIL TEST")
    print("="*70)
    
    email_service = EmailService()
    
    if not email_service.is_configured():
        print("\n❌ Email service not configured!")
        print("   Please set GMAIL_EMAIL and GMAIL_APP_PASSWORD in .env file")
        return False
    
    print("\nEmail service is configured. Testing with a real email...")
    print("\n⚠️  WARNING: This will attempt to send an actual email!")
    
    response = input("\nDo you want to send a test email? (yes/no): ").lower().strip()
    
    if response == 'yes':
        test_email = input("Enter recipient email address: ").strip()
        test_message = input("Enter test message (or press Enter for default): ").strip()
        
        if not test_message:
            test_message = "This is a test email from ZUNO AI Assistant"
        
        command = f"send email to {test_email} saying {test_message}"
        
        print(f"\nProcessing command: '{command}'")
        result = email_service.detect_and_send_email(command)
        
        if result.get('success'):
            print(f"\n✅ Email sent successfully to {result['email']}!")
            print(f"   Message: {result['message']}")
            return True
        else:
            print(f"\n❌ Failed to send email")
            print(f"   Error: {result.get('error', 'Unknown error')}")
            return False
    else:
        print("\n⏭️  Skipped live email test")
        return True

if __name__ == '__main__':
    print("\n🚀 Starting ZUNO Email System Tests...\n")
    
    # Run detection tests
    detection_passed = test_email_with_details()
    
    # Ask about live test
    if detection_passed:
        print("\n" + "="*70)
        print("Detection tests passed! You can now test sending a real email.")
        print("="*70)
        test_live_email()
    
    print("\n✅ Testing complete!\n")
