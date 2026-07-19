"""
MAIN ENTRY POINT

This will eventually tie together all lessons into one working
Customer Support Agent. For now, it just runs Lesson 1 as a demo.
As we add more lessons, this file will grow into the full agent.
"""

from lessons.lesson_01_tool_calling import run_customer_support_turn

if __name__ == "__main__":
    answer = run_customer_support_turn(
        "Hey, can you tell me the status of my order ORD1001?"
    )
    print(answer)
