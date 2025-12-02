"""
Quick test for priority color distribution
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.task_prioritizer import TaskPrioritizer
from dotenv import load_dotenv

load_dotenv()

def quick_test():
    prioritizer = TaskPrioritizer()
    
    # Test with the exact example from user
    message = "1- going to gym 2- studying 3- doing homework 4- take a bath 5- eat apple arrange in priority order"
    
    print("="*60)
    print("INPUT:", message)
    print("="*60)
    
    result = prioritizer.detect_and_prioritize_task(message)
    
    if result.get('is_task') and result.get('is_multiple'):
        print(f"\n✅ Multiple tasks detected: {result.get('tasks_count')} tasks\n")
        print("PRIORITIZED ORDER (should show RED, ORANGE, GREEN colors):")
        print("-"*60)
        
        for idx, task in enumerate(result.get('prioritized_tasks', []), 1):
            priority = task['priority'].upper()
            emoji = {'red': '🔴', 'orange': '🟠', 'green': '🟢'}.get(task['priority'], '⚪')
            
            print(f"\n{idx}. {emoji} {priority} - {task['task']}")
            print(f"   Reason: {task['reason']}")
        
        print("\n" + "="*60)
        print("PRIORITY COLOR DISTRIBUTION:")
        print("-"*60)
        
        red_count = sum(1 for t in result.get('prioritized_tasks', []) if t['priority'] == 'red')
        orange_count = sum(1 for t in result.get('prioritized_tasks', []) if t['priority'] == 'orange')
        green_count = sum(1 for t in result.get('prioritized_tasks', []) if t['priority'] == 'green')
        
        print(f"🔴 RED (Urgent):     {red_count} tasks")
        print(f"🟠 ORANGE (Important): {orange_count} tasks")
        print(f"🟢 GREEN (Normal):   {green_count} tasks")
        
        if red_count > 0 and (orange_count > 0 or green_count > 0):
            print("\n✅ SUCCESS! Priorities are properly varied!")
        else:
            print("\n⚠️ WARNING: All tasks have the same priority!")
    else:
        print("❌ Tasks were not detected as multiple tasks")
        print(f"Result: {result}")

if __name__ == "__main__":
    print("\n🧪 Quick Priority Test\n")
    quick_test()
    print("\n✅ Test Complete!\n")
