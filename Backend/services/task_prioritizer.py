import re
from datetime import datetime
import google.generativeai as genai
import os

class TaskPrioritizer:
    def __init__(self):
        self.tasks = []
        self.task_id_counter = 1
        
        # Priority levels with emojis
        self.priority_levels = {
            'red': {'name': 'URGENT', 'emoji': '🔴', 'value': 3},
            'orange': {'name': 'IMPORTANT', 'emoji': '🟠', 'value': 2},
            'green': {'name': 'NORMAL', 'emoji': '🟢', 'value': 1}
        }
        
        # Keywords for priority detection
        self.urgent_keywords = [
            'urgent', 'asap', 'immediately', 'critical', 'emergency',
            'deadline', 'today', 'now', 'urgent', 'crucial', 'vital'
        ]
        
        self.important_keywords = [
            'important', 'priority', 'soon', 'tomorrow', 'this week',
            'significant', 'essential', 'key', 'major'
        ]
    
    def detect_and_prioritize_task(self, message):
        """
        Detect if message contains a task and prioritize it
        """
        message_lower = message.lower()
        stripped = message_lower.strip()
        
        # QUICK EXIT: Ignore pure greetings or very short chit-chat
        greeting_pattern = r"^(hi|hello|hey|yo|sup|hola|namaste|good\s+(morning|afternoon|evening))[!.\s]*$"
        if re.match(greeting_pattern, stripped):
            return {'is_task': False}
        
        # FIRST: Check if this is an email command - if so, NOT a task
        email_keywords = ['send email', 'send mail', 'send gmail', 'email to', 'mail to', 'gmail to', '@']
        if any(keyword in message_lower for keyword in email_keywords):
            # Check for email pattern
            email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
            if re.search(email_pattern, message):
                return {'is_task': False}
        
        # Check if message contains multiple numbered tasks and priority request
        if self._contains_multiple_tasks(message):
            return self._prioritize_multiple_tasks(message)
        
        # Check for comma/and separated lists with a priority request
        if self._contains_list_tasks(message):
            tasks = self._extract_list_tasks(message)
            if tasks and len(tasks) >= 2:
                return self._prioritize_provided_tasks(tasks)
        
        # Patterns to detect task requests
        task_patterns = [
            r'(?:add|create|new|make)\s+(?:a\s+)?task',
            r'(?:i\s+need\s+to|i\s+have\s+to|i\s+must)',
            r'(?:remind\s+me\s+to|remember\s+to)',
            r'(?:todo|to-do|to\s+do)',
            r'task[:\s]',
        ]
        
        # Only handle single explicit "add task" intents in this method.
        # Otherwise, we do NOT treat arbitrary short phrases as tasks (prevents false positives like "hey").
        is_task = any(re.search(pattern, message_lower) for pattern in task_patterns)
        if not is_task:
            return {'is_task': False}
        
        # Extract task text
        task_text = self._extract_task_text(message)
        
        # Prioritize the task
        task = self.prioritize_task(task_text)
        
        # Get all sorted tasks
        all_tasks = self.get_all_tasks()
        
        return {
            'is_task': True,
            'task': task['task'],
            'priority': task['priority'],
            'priority_emoji': task['priority_emoji'],
            'reason': task['reason'],
            'all_tasks': all_tasks,
            'is_multiple': False
        }
    
    def _extract_task_text(self, message):
        """
        Extract the actual task text from the message
        """
        message_lower = message.lower()
        
        # Remove common task indicators
        task_indicators = [
            'add task', 'create task', 'new task', 'make task',
            'i need to', 'i have to', 'i must',
            'remind me to', 'remember to',
            'todo', 'to-do', 'to do',
            'task:'
        ]
        
        task_text = message
        for indicator in task_indicators:
            if indicator in message_lower:
                # Find the indicator and remove it
                idx = message_lower.find(indicator)
                task_text = message[idx + len(indicator):].strip()
                break
        
        # Clean up
        task_text = re.sub(r'^[:\-,.\s]+', '', task_text)
        
        return task_text if task_text else message
    
    def prioritize_task(self, task_text):
        """
        Analyze task and assign priority (red/orange/green)
        """
        task_lower = task_text.lower()
        
        # Determine priority based on keywords
        priority = 'green'  # default
        reason = "This is a regular task with normal priority."
        
        # Check for urgent keywords
        if any(keyword in task_lower for keyword in self.urgent_keywords):
            priority = 'red'
            reason = "This task is marked as urgent due to time-sensitive keywords detected."
        # Check for important keywords
        elif any(keyword in task_lower for keyword in self.important_keywords):
            priority = 'orange'
            reason = "This task is important and should be prioritized."
        # Check for exam/assignment related (student context)
        elif any(word in task_lower for word in ['exam', 'test', 'assignment', 'project', 'submission', 'presentation']):
            priority = 'orange'
            reason = "Academic tasks are marked as important to ensure timely completion."
        # Check for length and complexity
        elif len(task_text.split()) > 10:
            priority = 'orange'
            reason = "Complex tasks with detailed requirements are marked as important."
        
        # Try to use Gemini AI for better prioritization
        try:
            if os.getenv('GEMINI_API_KEY'):
                priority, reason = self._ai_prioritize(task_text)
        except Exception as e:
            print(f"AI prioritization failed, using keyword-based: {e}")
        
        # Create task object
        task = {
            'id': self.task_id_counter,
            'task': task_text,
            'priority': priority,
            'priority_name': self.priority_levels[priority]['name'],
            'priority_emoji': self.priority_levels[priority]['emoji'],
            'priority_value': self.priority_levels[priority]['value'],
            'reason': reason,
            'created_at': datetime.now().isoformat()
        }
        
        self.tasks.append(task)
        self.task_id_counter += 1
        
        return task
    
    def _ai_prioritize(self, task_text):
        """
        Use Gemini AI to intelligently prioritize tasks
        """
        try:
            model = genai.GenerativeModel('gemini-pro')
            
            prompt = f"""Analyze this task and determine its priority level:

Task: "{task_text}"

Classify it as:
- RED: Urgent, time-sensitive, critical, deadlines, emergencies
- ORANGE: Important, significant, should be done soon, academic work
- GREEN: Normal, routine, can be done anytime

Respond in exactly this format:
PRIORITY: [RED/ORANGE/GREEN]
REASON: [One concise sentence explaining why]

Example:
PRIORITY: RED
REASON: This task involves an immediate deadline and critical action required today."""

            response = model.generate_content(prompt)
            response_text = response.text.strip()
            
            # Parse response
            priority_match = re.search(r'PRIORITY:\s*(RED|ORANGE|GREEN)', response_text, re.IGNORECASE)
            reason_match = re.search(r'REASON:\s*(.+?)(?:\n|$)', response_text, re.IGNORECASE)
            
            if priority_match and reason_match:
                priority = priority_match.group(1).lower()
                reason = reason_match.group(1).strip()
                return priority, reason
            
        except Exception as e:
            print(f"AI prioritization error: {e}")
        
        # Fallback to keyword-based
        return self._keyword_prioritize(task_text)
    
    def _keyword_prioritize(self, task_text):
        """
        Fallback keyword-based prioritization
        """
        task_lower = task_text.lower()
        
        if any(keyword in task_lower for keyword in self.urgent_keywords):
            return 'red', "This task contains urgent keywords indicating immediate action needed."
        elif any(keyword in task_lower for keyword in self.important_keywords):
            return 'orange', "This task is marked important based on its content."
        else:
            return 'green', "This is a regular task with normal priority."
    
    def get_all_tasks(self):
        """
        Get all tasks sorted by priority (red > orange > green)
        """
        # Sort by priority value (descending) and then by creation time
        sorted_tasks = sorted(
            self.tasks,
            key=lambda x: (-x['priority_value'], x['created_at'])
        )
        return sorted_tasks
    
    def delete_task(self, task_id):
        """
        Delete a task by ID
        """
        for i, task in enumerate(self.tasks):
            if task['id'] == task_id:
                self.tasks.pop(i)
                return True
        return False
    
    def clear_all_tasks(self):
        """
        Clear all tasks
        """
        self.tasks = []
        self.task_id_counter = 1
    
    def get_task_by_id(self, task_id):
        """
        Get a specific task by ID
        """
        for task in self.tasks:
            if task['id'] == task_id:
                return task
        return None
    
    def _contains_list_tasks(self, message):
        """
        Detects lists like: "gym, study, homework" with a priority request
        Returns True only if a priority keyword exists AND at least 2 list items are detected
        """
        priority_keywords = ['priority', 'prioritize', 'arrange', 'order', 'organize', 'sort', 'set priority']
        has_priority_request = any(k in message.lower() for k in priority_keywords)
        if not has_priority_request:
            return False
        tasks = self._extract_list_tasks(message)
        return len(tasks) >= 2
    
    def _extract_list_tasks(self, message):
        """
        Extract tasks from comma/and/semi-colon separated lists.
        We try to take the part before the priority directive (e.g., before 'prioritize', 'arrange', etc.).
        """
        msg = message.strip()
        # Split on priority directive to isolate the list part
        split = re.split(r"\b(prioritize|priority|arrange|order|organize|sort|set\s+priority)\b", msg, flags=re.IGNORECASE)
        list_part = split[0] if split else msg
        
        # Replace connectors with commas to normalize
        normalized = re.sub(r"\s+(and|then)\s+", ", ", list_part, flags=re.IGNORECASE)
        normalized = normalized.replace("/", ", ")
        
        # If numbers are present without commas, add separators before numbers
        normalized = re.sub(r"\s*(\d+[\.\-\)])\s*", r", ", normalized)
        
        # Split on commas or semicolons or newlines
        parts = [p.strip(" .-\t\n") for p in re.split(r",|;|\n", normalized) if p.strip()]
        
        # Filter out very short fragments and directive words
        bad = set(['and', 'then'])
        tasks = [p for p in parts if len(p) > 2 and p.lower() not in bad]
        
        return tasks
    
    def _prioritize_provided_tasks(self, tasks):
        """
        Given a list of plain task strings, prioritize them using AI and store them.
        """
        prioritized_tasks = self._ai_prioritize_multiple(tasks)
        added_tasks = []
        for task_data in prioritized_tasks:
            priority_key = task_data['priority']
            # Safety: default to green if unknown
            if priority_key not in self.priority_levels:
                priority_key = 'green'
            task = {
                'id': self.task_id_counter,
                'task': task_data['task'],
                'priority': priority_key,
                'priority_name': self.priority_levels[priority_key]['name'],
                'priority_emoji': self.priority_levels[priority_key]['emoji'],
                'priority_value': self.priority_levels[priority_key]['value'],
                'reason': task_data.get('reason', ''),
                'created_at': datetime.now().isoformat()
            }
            self.tasks.append(task)
            added_tasks.append(task)
            self.task_id_counter += 1
        
        all_tasks = self.get_all_tasks()
        return {
            'is_task': True,
            'is_multiple': True,
            'tasks_count': len(added_tasks),
            'prioritized_tasks': prioritized_tasks,
            'all_tasks': all_tasks
        }
    
    def _contains_multiple_tasks(self, message):
        """
        Check if message contains multiple numbered tasks
        """
        # Look for patterns like "1- task1 2- task2" or "1. task1 2. task2"
        numbered_pattern = r'\d+[\.\-\)]\s*[a-zA-Z]'
        matches = re.findall(numbered_pattern, message)
        
        # Check if asking for prioritization
        priority_keywords = ['priority', 'prioritize', 'arrange', 'order', 'organize', 'sort']
        has_priority_request = any(keyword in message.lower() for keyword in priority_keywords)
        
        return len(matches) >= 2 and has_priority_request
    
    def _prioritize_multiple_tasks(self, message):
        """
        Parse multiple tasks and use Gemini AI to prioritize them for a student
        """
        # Extract tasks from numbered list
        tasks = self._extract_multiple_tasks(message)
        
        if not tasks:
            return {'is_task': False}
        
        # Use Gemini AI to prioritize all tasks together
        try:
            prioritized_tasks = self._ai_prioritize_multiple(tasks)
            
            # Add all tasks to our task list
            added_tasks = []
            for task_data in prioritized_tasks:
                task = {
                    'id': self.task_id_counter,
                    'task': task_data['task'],
                    'priority': task_data['priority'],
                    'priority_name': self.priority_levels[task_data['priority']]['name'],
                    'priority_emoji': self.priority_levels[task_data['priority']]['emoji'],
                    'priority_value': self.priority_levels[task_data['priority']]['value'],
                    'reason': task_data['reason'],
                    'created_at': datetime.now().isoformat()
                }
                self.tasks.append(task)
                added_tasks.append(task)
                self.task_id_counter += 1
            
            # Get all tasks sorted by priority
            all_tasks = self.get_all_tasks()
            
            return {
                'is_task': True,
                'is_multiple': True,
                'tasks_count': len(added_tasks),
                'prioritized_tasks': prioritized_tasks,
                'all_tasks': all_tasks
            }
            
        except Exception as e:
            print(f"Error prioritizing multiple tasks: {e}")
            return {'is_task': False}
    
    def _extract_multiple_tasks(self, message):
        """
        Extract tasks from a numbered list
        """
        # Pattern to match numbered items like "1- task" or "1. task" or "1) task"
        pattern = r'(\d+)[\.\-\)]\s*([^0-9\.\-\)]+?)(?=\d+[\.\-\)]|\s*(?:priority|prioritize|arrange|order|organize|sort)|$)'
        matches = re.findall(pattern, message, re.IGNORECASE)
        
        tasks = []
        for number, task_text in matches:
            task_text = task_text.strip().rstrip('.,;')
            if task_text:
                tasks.append(task_text)
        
        return tasks
    
    def _ai_prioritize_multiple(self, tasks):
        """
        Use Gemini AI to intelligently prioritize multiple tasks for a student
        """
        try:
            model = genai.GenerativeModel('gemini-pro')
            
            tasks_list = "\n".join([f"{i+1}. {task}" for i, task in enumerate(tasks)])
            
            prompt = f"""You are a productivity expert helping a student organize their day for MAXIMUM productivity and success.

STUDENT'S TASKS:
{tasks_list}

PRIORITIZATION RULES - FOLLOW STRICTLY:
1. RED (🔴) Priority = MOST IMPORTANT, DO FIRST
   - Academic work (studying, homework, assignments)
   - Time-critical deadlines
   - Tasks requiring peak mental energy
   
2. ORANGE (🟠) Priority = IMPORTANT, DO SECOND
   - Health activities (exercise, proper meals)
   - Personal development tasks
   - Preparation for upcoming events
   
3. GREEN (🟢) Priority = LEAST URGENT, DO LAST
   - Quick snacks or light meals
   - Personal hygiene (if not urgent)
   - Leisure activities
   - Flexible timing tasks

PRODUCTIVITY ORDER FOR STUDENTS:
- Academic tasks ALWAYS come FIRST (studying, homework = RED)
- Health/wellness activities come SECOND (gym, meals = ORANGE)
- Quick/flexible tasks come LAST (snacks, hygiene = GREEN)

IMPORTANT: You MUST vary the priorities! Use at least 2 different priority levels.

For EACH task, respond in EXACTLY this format:
TASK: [exact task name from list]
PRIORITY: [RED/ORANGE/GREEN]
REASON: [One sentence explaining the priority and order]
ORDER: [1 for most important, higher numbers for less important]
---

EXAMPLE RESPONSE:
TASK: studying
PRIORITY: RED
REASON: Academic work requires peak mental focus and must be done first for best results.
ORDER: 1
---
TASK: homework
PRIORITY: RED
REASON: Academic assignments are time-critical and should be completed while mentally fresh.
ORDER: 2
---
TASK: going to gym
PRIORITY: ORANGE
REASON: Exercise is important for health but can be done after completing urgent academic work.
ORDER: 3
---
TASK: eat apple
PRIORITY: GREEN
REASON: Light snacks are flexible and can be consumed at any convenient time.
ORDER: 4
---
TASK: take a bath
PRIORITY: GREEN
REASON: Personal hygiene can be scheduled flexibly around more important tasks.
ORDER: 5
---

NOW ANALYZE AND PRIORITIZE THE STUDENT'S TASKS:"""

            response = model.generate_content(prompt)
            response_text = response.text.strip()
            
            print(f"AI Response:\n{response_text}\n")  # Debug output
            
            # Parse the response
            task_blocks = response_text.split('---')
            prioritized_tasks = []
            
            for block in task_blocks:
                if not block.strip():
                    continue
                
                task_match = re.search(r'TASK:\s*(.+?)(?=\n|PRIORITY:|$)', block, re.IGNORECASE | re.DOTALL)
                priority_match = re.search(r'PRIORITY:\s*(RED|ORANGE|GREEN)', block, re.IGNORECASE)
                reason_match = re.search(r'REASON:\s*(.+?)(?=\n|ORDER:|$)', block, re.IGNORECASE | re.DOTALL)
                order_match = re.search(r'ORDER:\s*(\d+)', block, re.IGNORECASE)
                
                if task_match and priority_match and reason_match and order_match:
                    task_name = task_match.group(1).strip()
                    # Remove any extra newlines or whitespace
                    task_name = ' '.join(task_name.split())
                    
                    reason_text = reason_match.group(1).strip()
                    reason_text = ' '.join(reason_text.split())
                    
                    prioritized_tasks.append({
                        'task': task_name,
                        'priority': priority_match.group(1).lower(),
                        'reason': reason_text,
                        'order': int(order_match.group(1))
                    })
            
            # If AI didn't return all tasks, add missing ones with default priority
            if len(prioritized_tasks) < len(tasks):
                print("Warning: AI didn't return all tasks, adding missing ones")
                existing_tasks = [t['task'].lower() for t in prioritized_tasks]
                next_order = len(prioritized_tasks) + 1
                for task in tasks:
                    if task.lower() not in existing_tasks:
                        prioritized_tasks.append({
                            'task': task,
                            'priority': 'green',
                            'reason': 'Task added with default priority.',
                            'order': next_order
                        })
                        next_order += 1
            
            # Sort by order number
            prioritized_tasks.sort(key=lambda x: x['order'])
            
            return prioritized_tasks
            
        except Exception as e:
            print(f"AI prioritization error: {e}")
            import traceback
            traceback.print_exc()
            # Fallback: assign varied priorities based on task type
            prioritized_tasks = []
            for i, task in enumerate(tasks):
                task_lower = task.lower()
                # Determine priority based on keywords
                if any(word in task_lower for word in ['study', 'homework', 'assignment', 'exam', 'test', 'project']):
                    priority = 'red'
                    reason = 'Academic tasks require immediate attention and peak mental focus.'
                elif any(word in task_lower for word in ['gym', 'exercise', 'workout', 'meal', 'lunch', 'dinner']):
                    priority = 'orange'
                    reason = 'Health and wellness activities are important but flexible.'
                else:
                    priority = 'green'
                    reason = 'This task can be done at any convenient time.'
                
                prioritized_tasks.append({
                    'task': task,
                    'priority': priority,
                    'reason': reason,
                    'order': i + 1
                })
            return prioritized_tasks
