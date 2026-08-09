import asyncio
import os
import time
import edge_tts
import pygame

# Default realistic voice: en-US-ChristopherNeural or en-US-BrianNeural
DEFAULT_VOICE = "en-US-ChristopherNeural"
AUDIO_CACHE_FILE = "jarvis_output.mp3"

def play_audio(file_path: str):
    """Plays an MP3 audio file using pygame and ensures it is properly closed/unloaded."""
    try:
        pygame.mixer.init()
        pygame.mixer.music.load(file_path)
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            time.sleep(0.05)
    except Exception as e:
        print(f"[TTS Error] Failed to play audio: {e}")
    finally:
        try:
            pygame.mixer.music.unload()
            pygame.mixer.quit()
        except Exception:
            pass

async def speak_async(text: str, voice: str = DEFAULT_VOICE, output_file: str = AUDIO_CACHE_FILE):
    """Asynchronously generates speech from text using edge-tts and plays it."""
    if not text.strip():
        return
    print(f"[JARVIS] {text}")
    try:
        # Delete old file if exists to prevent lock/cache issues
        if os.path.exists(output_file):
            try:
                os.remove(output_file)
            except Exception:
                pass
        
        communicate = edge_tts.Communicate(text, voice)
        await communicate.save(output_file)
        
        if os.path.exists(output_file):
            play_audio(output_file)
    except Exception as e:
        print(f"[TTS Error] edge-tts synthesis failed: {e}")

def speak(text: str, voice: str = DEFAULT_VOICE, output_file: str = AUDIO_CACHE_FILE):
    """Synchronous wrapper to run the async speak function."""
    try:
        # Check if an event loop is already running in this thread
        loop = asyncio.get_event_loop()
        if loop.is_running():
            # Run task in the existing loop
            asyncio.create_task(speak_async(text, voice, output_file))
        else:
            loop.run_until_complete(speak_async(text, voice, output_file))
    except RuntimeError:
        # No event loop exists, run complete
        asyncio.run(speak_async(text, voice, output_file))
