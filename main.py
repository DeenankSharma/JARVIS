import os
import sys
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, AIMessage

# Ensure the project directory is in the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from voice.stt import listen_microphone
from voice.tts import speak
from agent import initialize_jarvis_agent

# ASCII Art for a futuristic look
JARVIS_ASCII = """
      ██╗ █████╗ ██████╗ ██╗   ██╗██╗███████╗
      ██║██╔══██╗██╔══██╗██║   ██║██║██╔════╝
      ██║███████║██████╔╝██║   ██║██║███████╗
 ██   ██║██╔══██║██╔══██╗╚██╗ ██╔╝██║╚════██║
 ╚█████╔╝██║  ██║██║  ██║ ╚████╔╝ ██║███████║
  ╚════╝ ╚═╝  ╚═╝╚═╝  ╚═╝  ╚═══╝  ╚═╝╚══════╝
      LOCAL AI AUTOMATED VOICE ASSISTANT
"""

def print_welcome():
    print("\033[96m" + JARVIS_ASCII + "\033[0m")
    print("=" * 60)
    print("Initializing Systems...")
    print("  - Text-to-Speech: Microsoft Edge TTS (Realistic Voice)")
    print("  - Speech-to-Text: Google Speech Recognition (Microphone)")
    print("  - Brain: Groq Llama 3.3 via LangChain")
    print("  - Core Tools: Google Search, Spotify, File Writer, App Launcher")
    print("=" * 60)

def main():
    # Load environmental variables
    load_dotenv()
    
    # Print welcome UI
    print_welcome()
    
    # Initialize the Agent
    try:
        agent_executor = initialize_jarvis_agent()
    except Exception as e:
        print(f"\n[Fatal Error] Failed to initialize JARVIS brain: {e}")
        print("Please verify that GROQ_API_KEY is properly set in your .env file.")
        return

    # Say hello!
    startup_msg = "Systems online. Ready for your command, sir."
    speak(startup_msg)
    
    # History buffer (sliding window of last 10 messages)
    chat_history = []
    MAX_HISTORY_LENGTH = 10

    while True:
        try:
            print("\n" + "-" * 50)
            user_choice = input(
                "\033[93m[JARVIS Mode]\033[0m\n"
                "  -> Press \033[92mENTER\033[0m to use Voice (Speak)\n"
                "  -> Or type a \033[94mtext command\033[0m directly\n"
                "  -> Type \033[91m'exit'\033[0m to quit\n"
                "Your Input: "
            ).strip()
            
            # Check for exit commands
            if user_choice.lower() in ["exit", "quit", "shutdown", "goodbye", "stop"]:
                shutdown_msg = "Shutting down systems. Goodbye, sir."
                speak(shutdown_msg)
                print("\n[JARVIS] Offline.")
                break
                
            # Determine source (voice or typed)
            user_text = ""
            if user_choice == "":
                # Voice mode: Listen through mic
                user_text = listen_microphone()
                if not user_text:
                    print("[JARVIS] No voice detected or sound not recognized. Let's try again.")
                    continue
            else:
                # Text mode
                user_text = user_choice
                
            print(f"\n[Thinking...] Sending to brain...")
            
            # Run the agent executor
            response = agent_executor.invoke({
                "input": user_text,
                "chat_history": chat_history
            })
            
            # Extract agent's answer
            jarvis_output = response.get("output", "I encountered an issue processing that, sir.")
            
            # Speak output
            speak(jarvis_output)
            
            # Update rolling chat history
            chat_history.append(HumanMessage(content=user_text))
            chat_history.append(AIMessage(content=jarvis_output))
            
            if len(chat_history) > MAX_HISTORY_LENGTH:
                # Keep history within reasonable window
                chat_history = chat_history[-MAX_HISTORY_LENGTH:]
                
        except KeyboardInterrupt:
            # Handle Ctrl+C gracefully
            speak("Emergency shut down triggered. Goodbye, sir.")
            break
        except Exception as e:
            error_msg = f"An unexpected system exception occurred: {str(e)}"
            print(f"[Error] {error_msg}")
            speak("I encountered an internal error. Please check the logs.")

if __name__ == "__main__":
    main()
