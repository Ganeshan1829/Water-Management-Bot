import os
from openai import OpenAI

# 1. Setup the Client for OpenRouter
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key="Open Router Api Key"  # Replace with your actual Open Router API key
)

def chat_with_memory():
    # 2. Data Context from allocation files
    # This ensures the bot knows about the specific water results
    water_context = (
        "You are a Water Resource Management Assistant. Base your answers on this data:\n"
        "- Total Requested/Allocated: 1170.0 ML (100% success)\n"
        "- Policy: Emergency Reserve (P01)\n"
        "- Zone Z04 (Hospital): 120 ML allocated, Priority 5, ZERO-CUT PROTECTED\n"
        "- Zone Z01 (Domestic): 220 ML allocated, Priority 4\n"
        "- Zone Z02 (Agriculture): 520 ML allocated, Priority 3\n"
        "- Zone Z03 (Industry): 310 ML allocated, Priority 2. WARNING: High Severity Anomaly. "
        "Demand is 106.7% above average. Possible leakage or illegal tapping.\n"
    )

    messages = [
        {"role": "system", "content": water_context}
    ]

    print("--- Water Management AI Initialized (Type 'quit' to exit) ---")

    while True:
        # 3. Get User Input
        user_input = input("\nYou: ")
        
        if user_input.lower() in ["quit", "exit", "bye"]:
            break

        # 4. Append User Message to Memory
        messages.append({"role": "user", "content": user_input})

        try:
            # 5. Send the conversation history with water context to the LLM
            response = client.chat.completions.create(
                model="openai/gpt-3.5-turbo", 
                messages=messages,
            )

            # 6. Extract the AI's response
            ai_response = response.choices[0].message.content
            print(f"\nAI: {ai_response}")

            # 7. Append AI Response to Memory
            messages.append({"role": "assistant", "content": ai_response})

        except Exception as e:
            print(f"An error occurred: {e}")

if __name__ == "__main__":
    chat_with_memory()