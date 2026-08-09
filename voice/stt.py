import speech_recognition as sr

def listen_microphone(timeout: int = 8, phrase_time_limit: int = 10) -> str:
    """Listens to microphone input and converts it to text using Google Speech Recognition."""
    r = sr.Recognizer()
    
    # Configure speech recognition settings for dynamic environment noise
    r.dynamic_energy_threshold = True
    r.energy_threshold = 300  # Default base sensitivity
    
    with sr.Microphone() as source:
        print("\n[JARVIS] Listening... (Go ahead and speak)")
        try:
            # Adjusts the energy threshold dynamically based on surrounding noise
            r.adjust_for_ambient_noise(source, duration=0.5)
            audio = r.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
        except sr.WaitTimeoutError:
            return ""
        except Exception as e:
            print(f"[STT Error] Microphone error: {e}")
            return ""

    print("[JARVIS] Processing audio...")
    try:
        text = r.recognize_google(audio)
        print(f"[YOU] {text}")
        return text
    except sr.UnknownValueError:
        # Voice was heard, but not recognized
        return ""
    except sr.RequestError as e:
        print(f"[STT Error] Could not request results from Google Speech Recognition service; {e}")
        return ""
    except Exception as e:
        print(f"[STT Error] Speech recognition failed: {e}")
        return ""
