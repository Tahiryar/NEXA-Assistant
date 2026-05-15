"""
MAIN BRAIN - Decision & Flow Control
Yeh sochta hai, decide karta hai, aur baaki modules ko call karta hai
Memory, Tools ko use karta hai, but khud unka code nahi rakhta
"""

import json
from groq import Groq
from app.config import GROQ_API_KEY, GROQ_MODEL, MAX_TOKENS, TEMPERATURE

# Import memory module
from app.memory.memory_store import (
    get_recent_conversations,
    search_similar_memories,
    save_conversation,
    get_pending_tasks,
    save_task,
    complete_task
)

# Import tools
from app.tools.email_tool import handle_email
from app.tools.whatsapp_tool import handle_whatsapp
from app.tools.lms_tool import handle_lms

client = Groq(api_key=GROQ_API_KEY)

# =========================
# DECISION FUNCTION (Brain sochta hai)
# =========================
def decide(user_input: str, memories: list, tasks: list) -> dict:
    """Brain decides: kya karna hai?"""
    
    memories_text = "\n".join([f"Past: {m['user']}" for m in memories[:3]])
    tasks_text = "\n".join([f"- {t['name']}" for t in tasks[:3]])
    
    prompt = f"""
Analyze and decide (return JSON only):

User: "{user_input}"

Past similar: {memories_text if memories_text else 'None'}
Pending tasks: {tasks_text if tasks_text else 'None'}

Return: {{"intent": "chat/email/whatsapp/lms/task", "needs_action": true/false, "action_type": "none/email/whatsapp/lms"}}
"""
    
    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
        max_tokens=150
    )
    
    try:
        return json.loads(response.choices[0].message.content)
    except:
        return {"intent": "chat", "needs_action": False, "action_type": "none"}

# =========================
# ACTION FUNCTION (Brain kaam karwata hai)
# =========================
def take_action(action_type: str, user_input: str) -> str:
    """Brain calls appropriate tool"""
    
    if action_type == "email":
        return handle_email(user_input)
    elif action_type == "whatsapp":
        return handle_whatsapp(user_input)
    elif action_type == "lms":
        return handle_lms(user_input)
    else:
        return None

# =========================
# RESPONSE FUNCTION (Brain jawab deta hai)
# =========================
def respond(user_input: str, decision: dict, action_result: str = None) -> str:
    """Brain generates final response"""
    
    context = get_recent_conversations(limit=3)
    tasks = get_pending_tasks()
    
    prompt = f"""
You are a personal AI assistant. Respond naturally.

User: {user_input}
Intent: {decision['intent']}
Action result: {action_result if action_result else 'None'}
Recent chats: {context}
Pending tasks: {', '.join([t['name'] for t in tasks[:3]]) if tasks else 'None'}

Be concise and helpful. If there are relevant tasks, mention them.
"""
    
    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=TEMPERATURE,
        max_tokens=MAX_TOKENS
    )
    
    return response.choices[0].message.content

# =========================
# MAIN BRAIN FUNCTION (Entry point)
# =========================
def process(user_input: str) -> str:
    """
    MAIN FUNCTION - Brain ka kaam:
    1. Yaad karo (memory se)
    2. Socho (decide)
    3. Kaam karo (action)
    4. Jawab do (respond)
    """
    
    # Step 1: Recall memories
    memories = search_similar_memories(user_input, limit=3)
    tasks = get_pending_tasks()
    
    # Step 2: Check if user asking about tasks
    if any(word in user_input.lower() for word in ["task", "pending", "todo"]):
        if tasks:
            task_list = "\n".join([f"• {t['name']} ({t['priority']})" for t in tasks])
            response = f"📋 Pending tasks:\n{task_list}"
        else:
            response = "✅ No pending tasks!"
        save_conversation(user_input, response, "task")
        return response
    
    # Step 3: Brain decides
    decision = decide(user_input, memories, tasks)
    
    # Step 4: Take action if needed
    action_result = None
    if decision.get('needs_action'):
        action_result = take_action(decision.get('action_type'), user_input)
    
    # Step 5: Generate response
    response = respond(user_input, decision, action_result)
    
    # Step 6: Save to memory
    save_conversation(user_input, response, decision.get('intent', 'chat'))
    
    # Step 7: Save task if needed
    if decision.get('intent') == 'task':
        save_task(user_input[:100], priority="medium")
    
    return response