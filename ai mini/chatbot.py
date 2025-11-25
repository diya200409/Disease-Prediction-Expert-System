def simple_chatbot(user_input):
    user_input = user_input.lower()

    if "hello" in user_input or "hi" in user_input:
        return "Hello there!"
    elif "how are you" in user_input:
        return "I'm a bot, so I don't have feelings, but thanks for asking!"
    elif "name" in user_input:
        return "I am a simple chatbot."
    elif "bye" in user_input or "exit" in user_input:
        return "Goodbye! Have a great day."
    else:
        return "I'm sorry, I don't understand that."

print("Chatbot: Hello! Type 'exit' to end the conversation.")
while True:
    user_message = input("You: ")
    if user_message.lower() == "exit":
        print("Chatbot: Goodbye!")
        break
    response = simple_chatbot(user_message)
    print(f"Chatbot: {response}")