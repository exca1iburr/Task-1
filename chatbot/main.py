"""Terminal CLI entry point for the rule-based chatbot."""

from chatbot.conversation import ChatBot


def run_cli() -> None:
    """Run an interactive terminal chat session."""
    bot = ChatBot()
    print("Rule-Based Chatbot (Predefined Pattern Matcher)")
    print("Note: I match predefined rules rather than using generative AI.")
    print("Type 'help' for supported commands, 'reset' to clear context, or 'bye' to exit.\n")

    while True:
        try:
            user_input = input("You: ")
        except (EOFError, KeyboardInterrupt):
            print("\nBot: Goodbye! Have a great day.")
            break

        result = bot.handle_message(user_input)
        print(f"Bot: {result['reply']}")

        if result["intent"] == "goodbye":
            break


if __name__ == "__main__":
    run_cli()
