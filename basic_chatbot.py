"""CodeAlpha Python Internship - Task 4: Basic Chatbot (Advanced Version).

A simple rule-based chatbot.
It checks what the user types and gives a fixed reply for each rule.
Type 'bye' to stop the chat.

Extra features:
- Regex-based rules with several reply variants per rule.
- Remembers the user's name ("my name is ...").
- Small talk: hello, how are you, thanks, jokes, time, date, weather and more.
- Safe calculator for simple math like "what is 12 * 3".
- "Did you mean ...?" suggestion for unknown messages.
- Saves the chat to chat_log.txt when the chat ends.
"""

import ast
import difflib
import operator
import random
import re
from datetime import datetime

LOG_FILE = "chat_log.txt"

SAD_WORDS = ["sad", "tired", "upset", "angry", "stressed", "not good", "not fine", "bored"]
HAPPY_WORDS = ["fine", "good", "great", "awesome", "happy", "excellent", "wonderful"]

JOKES = [
    "Why do programmers prefer dark mode? Because light attracts bugs!",
    "Why did the Python developer need glasses? Because they could not C!",
    "What is a programmer's favourite hangout place? The Foo Bar!",
    "Why do Java developers wear glasses? Because they do not C#!",
    "I told my computer I needed a break... and it said 'No problem, I will go to sleep.'",
]

# Each rule: (name, patterns, replies, is_exit)
RULES = [
    (
        "greeting",
        [r"\b(hello|hi|hey|hii|hlo|namaste|good morning|good afternoon|good evening)\b"],
        ["Hello! How can I help you today?", "Hi there! Nice to talk to you.", "Hey! What can I do for you?"],
        False,
    ),
    (
        "how_are_you",
        [r"\bhow (are you|r u|are u|you doing)\b", r"\bhow('?s| is) it going\b", r"\bhow do you do\b"],
        ["I am fine, thank you! How are you?", "I am doing great! How about you?"],
        False,
    ),
    (
        "user_feeling_positive",
        [r"\bi(?:'m| am|m)?\s+(?:doing\s+)?(?:very\s+)?(" + "|".join(HAPPY_WORDS) + r")\b", r"^\s*(fine|good|great|ok|okay)\s*$"],
        ["Great to hear that!", "That is wonderful! Keep smiling.", "Nice! I am happy for you."],
        False,
    ),
    (
        "user_feeling_negative",
        [r"\bi(?:'m| am|m)?\s+(?:feeling\s+)?(?:very\s+)?(" + "|".join(SAD_WORDS) + r")\b", r"^\s*(sad|tired|upset)\s*$"],
        ["I am sorry to hear that. Take a short break, you deserve it.", "That is okay. Bad days pass. I am here to chat with you."],
        False,
    ),
    (
        "bot_name",
        [r"\b(your name|who are you|what are you|what should i call you)\b"],
        ["I am PyBot, a simple rule-based chatbot made with Python.", "My name is PyBot. I run on if-else rules and a little bit of regex."],
        False,
    ),
    (
        "user_name_question",
        [r"\b(what is my name|my name|who am i|do you know me)\b"],
        [],  # handled in get_reply
        False,
    ),
    (
        "help",
        [r"\b(what can you do|help|features|commands)\b"],
        [
            "I can reply to simple messages. Try: hello, how are you, my name is <name>, "
            "what is 12 * 3, tell me a joke, time, date, weather, thanks, bye."
        ],
        False,
    ),
    (
        "thanks",
        [r"\b(thank|thanks|thank you|thnx|thx)\b"],
        ["You are welcome!", "No problem at all!", "Anytime! Happy to help."],
        False,
    ),
    (
        "python",
        [r"\bpython\b"],
        ["Python is a popular programming language. I am written in Python!", "Python is great for beginners and experts. Keep coding!"],
        False,
    ),
    (
        "time",
        [r"\b(time|clock)\b"],
        [],  # handled in get_reply
        False,
    ),
    (
        "date",
        [r"\b(date|today)\b"],
        [],  # handled in get_reply
        False,
    ),
    (
        "day",
        [r"\b(day is it|weekday|what day)\b"],
        [],  # handled in get_reply
        False,
    ),
    (
        "joke",
        [r"\b(joke|funny|laugh|make me laugh)\b"],
        JOKES,
        False,
    ),
    (
        "weather",
        [r"\b(weather|temperature|rain|sunny)\b"],
        ["I cannot check the weather. Please look outside the window!"],
        False,
    ),
    (
        "age",
        [r"\b(how old are you|your age)\b"],
        ["I was born the moment this program started. So I am very young!"],
        False,
    ),
    (
        "bye",
        [r"\b(bye|goodbye|good bye|exit|quit|see you|see ya)\b"],
        ["Goodbye! Have a nice day.", "Bye! Come back soon.", "See you later!"],
        False,
    ),
]

# Exit rule is checked separately so an exit word inside a question does not close the chat.
EXIT_PATTERN = r"^\s*(bye|goodbye|good bye|exit|quit|see you|see ya)[\s!.]*$"

# Words we use to suggest a correction for unknown messages.
FALLBACK_SUGGESTIONS = ["hello", "how are you", "my name is", "what is 12 * 3", "tell me a joke", "time", "date", "weather", "thanks", "help", "bye"]

SAFE_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
    ast.FloorDiv: operator.floordiv,
    ast.Pow: operator.pow,
}


# ---------------------------------------------------------------- helpers

def get_clean_text(message):
    """Make the message lowercase and remove extra spaces."""
    return re.sub(r"\s+", " ", message.lower().strip())


def extract_name(text):
    """Return the name from 'my name is X' or 'call me X', else None."""
    match = re.search(r"\b(?:my name is|call me|i am called)\s+([a-z][a-z'\-]{1,19})\b", text)
    if match:
        return match.group(1).capitalize()
    return None


def safe_calculate(expression):
    """Safely evaluate a simple math expression. Return a number or None."""
    expression = expression.replace("^", "**")
    if len(expression) > 60:
        return None

    def _eval(node):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            value = _eval(node.operand)
            return value if isinstance(node.op, ast.UAdd) else -value
        if isinstance(node, ast.BinOp) and type(node.op) in SAFE_OPS:
            left = _eval(node.left)
            right = _eval(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 100:
                raise ValueError("Exponent too large")
            return SAFE_OPS[type(node.op)](left, right)
        raise ValueError("Not allowed")

    try:
        tree = ast.parse(expression, mode="eval")
        result = _eval(tree.body)
    except (SyntaxError, ValueError, ZeroDivisionError, TypeError, OverflowError):
        return None

    if isinstance(result, float):
        result = round(result, 4)
        if result == int(result):
            result = int(result)
    return result


def get_math_answer(text):
    """If the text is a simple math question, return the reply, else None."""
    match = re.match(r"^(?:what is |what's |calculate |compute |solve )?([-+*/%^().\d\s]+?)(?:\?|=)?$", text)
    if not match:
        return None
    expression = match.group(1).strip()
    if not expression or not re.search(r"\d", expression) or not re.search(r"[-+*/%^]", expression):
        return None
    result = safe_calculate(expression)
    if result is None:
        return "Sorry, I could not calculate that. Try something like 'what is 12 * 3'."
    return f"The answer is {result}."


def get_suggestion(text):
    """Return a close known phrase for an unknown message, or None."""
    words = text.split()
    for size in range(min(3, len(words)), 0, -1):
        for start in range(0, len(words) - size + 1):
            phrase = " ".join(words[start:start + size])
            match = difflib.get_close_matches(phrase, FALLBACK_SUGGESTIONS, n=1, cutoff=0.75)
            if match:
                return match[0]
    return None


# ---------------------------------------------------------------- reply logic

def get_reply(message, memory):
    """Return (reply, should_exit) for the user message."""
    text = get_clean_text(message)

    if text == "":
        return "Please type a message.", False

    # 1. Exit words
    if re.match(EXIT_PATTERN, text):
        name_part = f", {memory['name']}" if memory.get("name") else ""
        return random.choice(RULES[-1][2]) .replace("!", f"{name_part}!") if name_part else random.choice(RULES[-1][2]), True

    # 2. Remember the user's name
    name = extract_name(text)
    if name:
        memory["name"] = name
        return f"Nice to meet you, {name}! I will remember your name.", False

    # 3. Simple math
    math_answer = get_math_answer(text)
    if math_answer is not None:
        return math_answer, False

    # 4. Rule matching
    for rule_name, patterns, replies, is_exit in RULES:
        if any(re.search(pattern, text) for pattern in patterns):
            if rule_name == "user_name_question":
                if memory.get("name"):
                    return f"Your name is {memory['name']}.", False
                return "I do not know your name yet. Tell me like this: my name is Darshan.", False
            if rule_name == "time":
                return f"The current time is {datetime.now().strftime('%I:%M %p')}.", False
            if rule_name == "date":
                return f"Today's date is {datetime.now().strftime('%d %B %Y')}.", False
            if rule_name == "day":
                return f"Today is {datetime.now().strftime('%A')}.", False
            if rule_name == "how_are_you" and memory.get("name"):
                return f"I am fine, thank you, {memory['name']}! How are you?", False
            return random.choice(replies), False

    # 5. Unknown message
    suggestion = get_suggestion(text)
    if suggestion:
        return f"Sorry, I do not understand that. Did you mean '{suggestion}'? Type 'help' to see what I can do.", False
    return "Sorry, I do not understand that. Type 'help' to see what I can do.", False


# ---------------------------------------------------------------- chat loop

def write_log(log_lines):
    """Save the chat to chat_log.txt. Never crash the program."""
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as file:
            file.write("\n" + "=" * 50 + "\n")
            file.write(f"Chat session: {datetime.now().strftime('%d %B %Y, %I:%M %p')}\n")
            file.write("=" * 50 + "\n")
            for line in log_lines:
                file.write(line + "\n")
    except OSError:
        print("(Could not save the chat log.)")


def start_chat():
    """Run the chat loop."""
    print("=" * 52)
    print("BASIC CHATBOT - ADVANCED EDITION (PyBot)")
    print("=" * 52)
    print("Type 'help' to see what I can do. Type 'bye' to end the chat.")

    memory = {"name": None}
    log_lines = []

    while True:
        try:
            message = input("\nYou: ")
        except (EOFError, KeyboardInterrupt):
            print("\nBot: Goodbye! Have a nice day.")
            break

        reply, should_exit = get_reply(message, memory)
        print(f"Bot: {reply}")

        log_lines.append(f"You: {message.strip()}")
        log_lines.append(f"Bot: {reply}")

        if should_exit:
            break

    if log_lines:
        write_log(log_lines)
        print("(Chat saved to chat_log.txt)")


if __name__ == "__main__":
    start_chat()
