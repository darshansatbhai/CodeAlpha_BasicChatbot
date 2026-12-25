# CodeAlpha_BasicChatbot

Task 4 of the CodeAlpha Python Programming Internship: Basic Chatbot (Advanced Version).

## Features
- Rule-based replies with regex patterns and several reply variants per rule.
- Small talk: hello / hi, how are you, your name, help, thanks, python, time, date,
  day, joke, weather, age, feelings (happy / sad) and bye.
- Remembers the user's name: "my name is Darshan" or "call me Darshan".
- Answers simple math questions safely, for example "what is 12 * 3".
- Ignores capital letters and extra spaces.
- "Did you mean ...?" suggestion for unknown messages.
- Type `bye` (or `exit`, `quit`, `goodbye`) to stop the chat.
- Saves the chat to `chat_log.txt` when the chat ends.

## How to run
```bash
python basic_chatbot.py
```

## Example
```
You: my name is Darshan
Bot: Nice to meet you, Darshan! I will remember your name.

You: what is 12 * 3
Bot: The answer is 36.

You: bye
Bot: Goodbye, Darshan! Have a nice day.
```

No external libraries needed. Uses only the Python standard library
(`re`, `ast`, `difflib`, `random`, `datetime`).
