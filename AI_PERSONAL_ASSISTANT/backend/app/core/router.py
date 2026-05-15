import json

from app.core.ai_router import ai_detect_intent
from app.core.brain import get_ai_response

from app.tools.reminder_tool import handle_reminder
from app.tools.email_tool import handle_email
from app.tools.lms_tool import handle_lms
from app.tools.task_tool import handle_task


def route_request(user_input: str):

    result = ai_detect_intent(user_input)

    try:
        data = json.loads(result)
    except:
        return get_ai_response(user_input)

    intent = data.get("intent", "chat")
    message = data.get("message", user_input)

    if intent == "chat":
        return get_ai_response(message)

    if intent == "reminder":
        return handle_reminder(message)

    if intent == "email":
        return handle_email(message)

    if intent == "lms":
        return handle_lms(message)

    if intent == "task":
        return handle_task(message)

    return get_ai_response(message)