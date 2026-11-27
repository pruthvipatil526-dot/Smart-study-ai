def get_response(message):

    message = message.lower().strip()

    responses = {
        "hello": "Hello! Welcome to SmartStudy AI.",
        "hi": "Hi! How can I help you with your studies?",
        "python": "Python is a high-level programming language.",
        "html": "HTML is used to create the structure of webpages.",
        "css": "CSS is used to style webpages.",
        "javascript": "JavaScript makes webpages interactive.",
        "flask": "Flask is a lightweight Python web framework.",
        "database": "A database stores and organizes information.",
        "ai": "AI stands for Artificial Intelligence.",
        "bye": "Goodbye! Keep learning and stay curious."
    }

    for keyword, answer in responses.items():
        if keyword in message:
            return answer

    return "I am still learning! Please ask me about Python, HTML, CSS, JavaScript, Flask or AI."