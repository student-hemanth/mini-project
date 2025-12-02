import re
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
from dotenv import load_dotenv

load_dotenv()

class EmailService:
    def __init__(self):
        self.smtp_server = "smtp.gmail.com"
        self.smtp_port = 587
        self.email = os.getenv('GMAIL_EMAIL')
        self.password = os.getenv('GMAIL_APP_PASSWORD')
        
    def is_configured(self):
        """Check if email credentials are configured"""
        return bool(self.email and self.password)
    
    def detect_and_send_email(self, message):
        """
        Detect if message contains email request and send email
        Returns dict with status and details
        """
        # Patterns to detect email requests - more comprehensive
        email_patterns = [
            r'send\s+(?:an?\s+)?(?:email|mail|gmail|e-mail)\s+to\s+([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})',
            r'(?:email|mail|gmail)\s+(?:to\s+)?([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})',
            r'send\s+(?:to\s+)?([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})',
            r'compose\s+(?:email|mail)\s+to\s+([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})',
            r'write\s+(?:email|mail)\s+to\s+([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})'
        ]
        
        # Check if message contains email request
        email_match = None
        matched_pattern = None
        for pattern in email_patterns:
            match = re.search(pattern, message, re.IGNORECASE)
            if match:
                email_match = match
                matched_pattern = pattern
                break
        
        if not email_match:
            return {
                'is_email_request': False
            }
        
        # Extract email address
        recipient_email = email_match.group(1)
        
        print(f"\n✅ EMAIL REQUEST DETECTED!")
        print(f"   Pattern matched: {matched_pattern}")
        print(f"   Recipient: {recipient_email}")
        print(f"   Full message: '{message}'")
        
        # Extract message content - everything after the email address or common phrases
        message_content = self._extract_message_content(message, recipient_email)
        
        if not message_content or len(message_content) < 2:
            print(f"   ⚠ Empty message detected, using default")
            message_content = "Hello, this is an automated message from ZUNO AI Assistant."
        
        print(f"   📧 Final message to send: '{message_content}'")
        
        # Send the email
        try:
            success = self.send_email(
                to_email=recipient_email,
                subject="Message from ZUNO AI Assistant",
                body=message_content
            )
            
            return {
                'is_email_request': True,
                'success': success,
                'email': recipient_email,
                'message': message_content
            }
        except Exception as e:
            return {
                'is_email_request': True,
                'success': False,
                'email': recipient_email,
                'error': str(e)
            }
    
    def _extract_message_content(self, full_message, email_address):
        """
        Extract the actual message content from the full message using AI
        """
        print(f"\n🔍 Extracting message from: '{full_message}'")
        print(f"   Email address: {email_address}")
        
        # Try AI extraction first
        try:
            import google.generativeai as genai
            api_key = os.getenv('GEMINI_API_KEY')
            
            if api_key:
                print("   Trying AI extraction...")
                genai.configure(api_key=api_key)
                model = genai.GenerativeModel('gemini-pro')
                
                prompt = f"""Extract ONLY the email message content from this voice/text command:
"{full_message}"

The recipient email is: {email_address}

IMPORTANT RULES:
1. Extract ONLY the actual message that should be sent in the email
2. Remove ALL instruction words: "send", "email", "gmail", "to", "saying", "message", "with", etc.
3. Remove the email address from your response
4. Return ONLY the message text that should be in the email body
5. If there's no clear message after the email address, return: "Hello from ZUNO AI Assistant"

Examples:
Input: "send gmail to john@example.com saying please review the document"
Output: please review the document

Input: "email xyz@gmail.com with message urgent meeting at 3pm"
Output: urgent meeting at 3pm

Input: "send email to boss@work.com hey there can we meet tomorrow"
Output: hey there can we meet tomorrow

Input: "gmail to friend@gmail.com this is a test message"
Output: this is a test message

Now extract from the command: "{full_message}"
Message content:"""

                response = model.generate_content(prompt)
                extracted = response.text.strip()
                
                # Remove quotes if AI added them
                extracted = extracted.strip('"\'`')
                
                # Remove any remaining email address references
                extracted = re.sub(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', '', extracted).strip()
                
                if extracted and len(extracted) > 3:
                    print(f"   ✓ AI extracted: '{extracted}'")
                    return extracted
                else:
                    print(f"   ✗ AI returned empty or too short: '{extracted}'")
        except Exception as e:
            print(f"   ✗ AI extraction failed: {e}, using fallback")
        
        # Fallback to pattern-based extraction
        print("   Using fallback pattern extraction...")
        message_lower = full_message.lower()
        
        # Common phrases that separate instruction from content
        separators = [
            'saying ', 'that says ', 'with message ', 'message is ', 'saying that ',
            'with the message ', 'message ', 'with text ', 'text ', 'body ', 'content ',
            'tell them ', 'let them know ', 'send them ', 'write ', 'send ',
            'email is ', 'mail is ', 'gmail is '
        ]
        
        # Try to find separator
        content_start_idx = -1
        used_separator = None
        for separator in separators:
            idx = message_lower.find(separator)
            if idx != -1:
                # Find the position after the separator
                content_start_idx = idx + len(separator)
                used_separator = separator
                break
        
        if content_start_idx != -1:
            # Extract everything after the separator
            content = full_message[content_start_idx:].strip()
            # Clean up common punctuation at the start
            content = re.sub(r'^[:\-,.\s]+', '', content)
            # Remove email address if it appears in the content
            content = re.sub(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', '', content).strip()
            if content and len(content) > 2:
                print(f"   ✓ Pattern extracted (separator: '{used_separator.strip()}'): '{content}'")
                return content
        
        # If no separator found, try to extract everything after the email address
        email_idx = full_message.find(email_address)
        if email_idx != -1:
            content = full_message[email_idx + len(email_address):].strip()
            # Remove common connecting words at the start
            content = re.sub(r'^(that|saying|with|about|regarding|and|to|the)[:\s]+', '', content, flags=re.IGNORECASE)
            content = content.strip()
            if len(content) > 2:  # Accept even short messages
                print(f"   ✓ Extracted after email: '{content}'")
                return content
        
        # Last resort: Try to find anything that looks like a message
        # Remove all email-related keywords from the beginning
        cleaned = re.sub(r'^(send|email|gmail|mail|to|compose|write)\s+', '', message_lower, flags=re.IGNORECASE)
        cleaned = re.sub(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', '', cleaned).strip()
        cleaned = re.sub(r'^(to|saying|with|message|the|that|and)[:\s]+', '', cleaned, flags=re.IGNORECASE).strip()
        
        if len(cleaned) > 2:
            print(f"   ✓ Last resort extraction: '{cleaned}'")
            return cleaned
        
        # Absolute fallback
        print("   ⚠ No message found, using default")
        return "Hello, this is a message from ZUNO AI Assistant."
    
    def send_email(self, to_email, subject, body):
        """
        Send email using SMTP
        """
        if not self.is_configured():
            raise Exception("Email service not configured. Please set GMAIL_EMAIL and GMAIL_APP_PASSWORD in .env file")
        
        try:
            # Create message
            message = MIMEMultipart()
            message['From'] = self.email
            message['To'] = to_email
            message['Subject'] = subject
            
            # Add body
            message.attach(MIMEText(body, 'plain'))
            
            # Connect to Gmail SMTP server
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            
            # Login
            server.login(self.email, self.password)
            
            # Send email
            text = message.as_string()
            server.sendmail(self.email, to_email, text)
            
            # Close connection
            server.quit()
            
            print(f"✓ Email sent successfully to {to_email}")
            return True
            
        except smtplib.SMTPAuthenticationError:
            raise Exception("Failed to authenticate. Please check your Gmail credentials and ensure you're using an App Password.")
        except smtplib.SMTPException as e:
            raise Exception(f"SMTP error occurred: {str(e)}")
        except Exception as e:
            raise Exception(f"Failed to send email: {str(e)}")
