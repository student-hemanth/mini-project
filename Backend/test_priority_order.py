"""
Test script for multiple task prioritization feature
"""
from services.task_prioritizer import TaskPrioritizer

def test_multiple_task_detection():
    """Test if multiple tasks are detected correctly"""
    prioritizer = TaskPrioritizer()
    
    # Test case 1: Student daily tasks
    message1 = "1- going to gym 2- studying 3- doing homework 4- take a bath 5-eat apple arrange in priority order"
    result1 = prioritizer.detect_and_prioritize_task(message1)
    
    print("="*60)
    print("TEST 1: Student Daily Tasks")
    print("="*60)
    print(f"Input: {message1}")
    print(f"\nIs Task: {result1.get('is_task')}")
    print(f"Is Multiple: {result1.get('is_multiple')}")
    
    if result1.get('is_task') and result1.get('is_multiple'):
        print(f"\nTotal Tasks Added: {result1.get('tasks_count')}")
        print("\nPrioritized Order:")
        for idx, task in enumerate(result1.get('prioritized_tasks', []), 1):
            print(f"{idx}. {task['priority'].upper()} - {task['task']}")
            print(f"   Reason: {task['reason']}\n")
    
    # Test case 2: Another pattern
    message2 = "1. study for exam 2. call mom 3. buy groceries 4. workout prioritize these tasks"
    result2 = prioritizer.detect_and_prioritize_task(message2)
    
    print("\n" + "="*60)
    print("TEST 2: Mixed Tasks")
    print("="*60)
    print(f"Input: {message2}")
    print(f"\nIs Task: {result2.get('is_task')}")
    print(f"Is Multiple: {result2.get('is_multiple')}")
    
    if result2.get('is_task') and result2.get('is_multiple'):
        print(f"\nTotal Tasks Added: {result2.get('tasks_count')}")
        print("\nPrioritized Order:")
        for idx, task in enumerate(result2.get('prioritized_tasks', []), 1):
            print(f"{idx}. {task['priority'].upper()} - {task['task']}")
            print(f"   Reason: {task['reason']}\n")
    
    print("="*60)
    print("All Tasks in System (Sorted by Priority):")
    print("="*60)
    all_tasks = prioritizer.get_all_tasks()
    for idx, task in enumerate(all_tasks, 1):
        print(f"{idx}. {task['priority_emoji']} [{task['priority'].upper()}] {task['task']}")

if __name__ == "__main__":
    print("\n🧪 Testing Multiple Task Prioritization Feature\n")
    
    # Check if Gemini API key is configured
    import os
    from dotenv import load_dotenv
    load_dotenv()
    
    if os.getenv('GEMINI_API_KEY'):
        print("✅ Gemini API Key is configured\n")
    else:
        print("⚠️  Warning: Gemini API Key not found. Fallback prioritization will be used.\n")
    
    test_multiple_task_detection()
    print("\n✅ Tests completed!\n")
