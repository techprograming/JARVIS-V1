"""
Here are all the commands your Jarvis assistant understands:

### 🗣️ Activating & Deactivating

* "Jarvis" (or "Hey Jarvis"): Wakes Jarvis up. It will then listen continuously for the commands below.
* "stop" or "thank you": Makes Jarvis stop listening for commands and go back to sleep (waiting for the wake word again).

### 🖥️ System & Applications

* "open [something]" or "go to [something]": This is a smart command.
    * If you say an app name in your APPS list (e.g., "open chrome"), it launches the app.
    * If you say a website (e.g., "open google.com"), it opens the browser.
    * If you say anything else (e.g., "open control panel"), it will search your PC (on Windows) or search Google (on Mac/Linux).
* "launch [app name]" or "start [app name]": Specifically opens an app from your configured APPS list (e.g., "launch vscode").
* "shutdown" or "shut down": Initiates a one-minute countdown to shut down your computer.

### 🎵 Media

* "play [song name or artist]": Searches for and plays the song on YouTube (e.g., "play imagine dragons").
* "play music" or "play song": Plays a random song from your local MUSIC_FOLDER.

### 🌐 Information & Search

* "search [your query]" or "google [your query]": Searches Google for your query.
* "news" or "headlines": Reads the top news headlines.
* "time": Tells you the current time.
* "date": Tells you the current date.
* "joke": Tells a random programming joke.

### ❓ Fallback Command

* If you say anything else that isn't on this list, Jarvis will automatically search Google for whatever you said.

"""

import os
import sys
import time
import subprocess
import webbrowser
import random
import threading
import urllib.parse  # <-- FIX 1: Added for URL quoting
from datetime import datetime

# Third-party libraries (ensure these are installed)
try:
    import speech_recognition as sr
    import pyttsx3
    import pywhatkit
    import feedparser
    import pyjokes
    import pyautogui
except ImportError as e:
    print(f"Error: Missing required library: {e.name}. Please install all requirements.")
    sys.exit(1)


# --------------------------- CONFIG ---------------------------
# Change these to suit your environment
WAKE_WORDS = ["jarvis", "hey jarvis", "ok jarvis"]
# NOTE: Use an absolute path for maximum reliability
MUSIC_FOLDER = os.path.expanduser("~/Music")  # Local music folder (optional)
APPS = {
    # Add your local applications here. Keys must be lowercased.
    # Example:
    # 'chrome': r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    # 'terminal': "/Applications/Utilities/Terminal.app/Contents/MacOS/Terminal",
    # 'vscode': r"C:\Users\YourName\AppData\Local\Programs\Microsoft VS Code\Code.exe", 
}
# RSS sources for headlines
NEWS_FEEDS = [
    "https://news.google.com/rss",
    "https://rss.nytimes.com/services/xml/rss/nyt/HomePage.xml",
]
# Use Google Speech Recognition (requires internet).
USE_GOOGLE_ASR = True
# ----------------------------------------------------------------

# --------------------------- INITIALIZATION ---------------------------

engine = pyttsx3.init()
engine.setProperty('rate', 160)
voices = engine.getProperty('voices')
if voices:
    engine.setProperty('voice', voices[0].id)
else:
    print("Warning: No TTS voices found. TTS may not work.")

recognizer = sr.Recognizer()
mic = sr.Microphone()

# FIX 2: Add a lock for the TTS engine
tts_lock = threading.Lock()

# --------------------------- UTILITIES ---------------------------

def speak(text: str, block: bool = True):
    """Speak text using pyttsx3, optionally in a non-blocking thread."""
    if not text:
        return
    
    def _s():
        # FIX 2: Use the lock to prevent concurrency errors
        with tts_lock:
            clean_text = text.replace('\n', ' ').strip()
            engine.say(clean_text)
            try:
                # Blocks until the speech is complete
                engine.runAndWait() 
            except Exception as e:
                # Catch "run loop already started" and other TTS errors
                print(f"TTS Engine Error: {e}")

    if block:
        # Executes runAndWait in the calling thread (blocks command execution)
        _s() 
    else:
        # Runs in a separate thread (does not block command execution)
        t = threading.Thread(target=_s, daemon=True)
        t.start()

def listen(timeout: int = 6, phrase_time_limit: int = 7) -> str:
    """Capture audio and return recognized text (lowercase). Returns empty string on failure."""
    with mic as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.8)
        print("Say something...")
        try:
            audio = recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
        except sr.WaitTimeoutError:
            return ""

    try:
        if USE_GOOGLE_ASR:
            text = recognizer.recognize_google(audio)
        else:
            # Fallback to Google ASR anyway, as Sphinx (offline) is not configured
            text = recognizer.recognize_google(audio) 
        print(f"Recognized: {text}")
        return text.lower()
    except sr.UnknownValueError:
        print("Could not understand audio.")
        return ""
    except sr.RequestError as e:
        print(f"ASR request failed (check internet connection): {e}")
        return ""

def contains_wake_word(text: str) -> bool:
    """Check if the recognized text contains any of the defined wake words."""
    if not text:
        return False
    return any(w in text.split() or w == text for w in WAKE_WORDS)

# --------------------------- COMMAND HANDLERS ---------------------------

def open_website(url: str):
    """Opens a URL in the default web browser. Speaks first as a BLOCKING action."""
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    
    # CRITICAL FIX: Speak must block here to ensure the browser successfully launches
    clean_url = url.split('//')[-1].split('/')[0]
    speak(f"Opening {clean_url}", block=True) 
    
    try:
        webbrowser.open(url)
    except Exception as e:
        speak(f"Couldn't open website: {e}")

def search_google(query: str):
    """Searches Google for the given query."""
    # FIX 1: Use urllib.parse.quote instead of webbrowser.quote
    q = urllib.parse.quote(query)
    url = f"https://www.google.com/search?q={q}"
    speak(f"Here are the search results for {query}", block=True) # Blocked speak
    try:
        webbrowser.open(url)
    except Exception as e:
        speak(f"Couldn't perform web search: {e}")

def open_app(name: str):
    """Opens a configured local application."""
    name = name.lower()
    if name in APPS:
        path = APPS[name]
        speak(f"Opening {name}", block=True) # Blocked speak
        try:
            if sys.platform.startswith('win'):
                os.startfile(path)
            elif sys.platform.startswith('darwin'): # macOS
                subprocess.Popen(['open', path])
            else: # Linux/Other Unix
                subprocess.Popen(['xdg-open', path]) 
        except Exception as e:
            speak(f"Couldn't open {name}. Check the path in the configuration: {e}")
    else:
        speak(f"I don't have a path for {name} configured. Please add it to the APPS dictionary.")

def play_music_local():
    """Plays a random music file from the configured folder."""
    if not os.path.isdir(MUSIC_FOLDER):
        speak("I couldn't find your music folder. Check the MUSIC_FOLDER path in the configuration.", block=True)
        return
    
    audio_extensions = ('.mp3', '.wav', '.m4a', '.flac', '.ogg')
    files = [f for f in os.listdir(MUSIC_FOLDER) if f.lower().endswith(audio_extensions)]

    if not files:
        speak("No music files found in the configured music folder.", block=True)
        return
    
    choice = random.choice(files)
    path = os.path.join(MUSIC_FOLDER, choice)
    speak(f"Playing {choice.split('.')[0]}", block=True) # Blocked speak
    
    try:
        if sys.platform.startswith('win'):
            os.startfile(path)
        elif sys.platform.startswith('darwin'):
            subprocess.Popen(['open', path])
        else:
            subprocess.Popen(['xdg-open', path])
    except Exception as e:
        speak(f"Couldn't play music: {e}")

def play_music_youtube(query: str):
    """Plays a search query on YouTube via pywhatkit."""
    speak(f"Playing {query} on YouTube", block=True) # Blocked speak
    try:
        # pywhatkit.playonyt is blocking, run in a non-blocking thread to not block the main loop indefinitely
        threading.Thread(target=pywhatkit.playonyt, args=(query,), daemon=True).start()
    except Exception as e:
        speak(f"Couldn't play on YouTube: {e}")

def tell_time():
    """Speaks the current time."""
    now = datetime.now().strftime('%I:%M %p')
    speak(f"It's {now}", block=True)

def tell_date():
    """Speaks the current date."""
    today = datetime.now().strftime('%A, %B %d, %Y')
    speak(f"Today is {today}", block=True)

def tell_joke():
    """Tells a random joke."""
    try:
        joke = pyjokes.get_joke()
        speak(joke, block=True)
    except Exception:
        speak("I seem to have run out of jokes!", block=True)

def get_news_headlines(max_items: int = 5):
    """Fetches and returns news headlines from configured RSS feeds."""
    headlines = []
    for feed in NEWS_FEEDS:
        try:
            parsed = feedparser.parse(feed, request_headers={'Accept': 'application/xml'})
            for entry in parsed.entries[:max_items]:
                headlines.append(entry.title)
        except Exception:
            continue
    return list(dict.fromkeys(headlines))[:max_items]

def speak_news():
    """Fetches and speaks news headlines."""
    headlines = get_news_headlines(5)
    if not headlines:
        speak("Sorry, I couldn't fetch news right now. The feeds might be unreachable.", block=True)
        return
    
    speak("Here are the top headlines:", block=True) # Block the intro
    for i, h in enumerate(headlines, 1):
        # Speak non-blocking for flow, but use time.sleep to pace it
        speak(f"Headline {i}: {h}", block=False)
        time.sleep(1.5)

def shutdown_pc():
    """Initiates a system shutdown after a warning."""
    speak("Initiating system shutdown in one minute. Goodbye.", block=True) # Blocked speak
    time.sleep(1)
    try:
        if sys.platform.startswith('win'):
            subprocess.call(["shutdown", "/s", "/t", "60"])
        elif sys.platform.startswith('darwin'): 
            subprocess.call(["sudo", "shutdown", "-h", "+1"]) 
        elif sys.platform.startswith('linux'):
            subprocess.call(["sudo", "shutdown", "-h", "+1"]) 
        else:
            speak("I can't reliably shut down this operating system.")
    except Exception as e:
        speak(f"Shutdown failed. Do you have permission? Error: {e}")


def process_command(cmd: str):
    """Process a text command (already lowercased)."""
    if not cmd:
        speak("I didn't catch that. Please repeat.")
        return
    print(f"Command: {cmd}")

    # --- Core Commands ---
    if cmd.startswith(('open ', 'go to ')):
        target = cmd.split(' ', 2)[-1].strip()
        if not target:
            speak("What should I open?")
            return
        
        target_name = target.replace(' website', '').replace(' site', '').strip()

        # --- LOGIC 1: Forced Website Opening ---
        if 'website' in target or 'site' in target:
            open_website(target_name)
            return

        # --- LOGIC 2: Known Local Application Check ---
        if target_name in APPS:
            open_app(target_name)
            return

        # --- LOGIC 3: Check for Obvious URL/Website ---
        website_keywords = ['.com', '.in', '.org', '.net', 'http', 'www']
        is_obvious_website = any(key in target for key in website_keywords)
        
        if is_obvious_website:
            open_website(target_name)
            return

        # --- LOGIC 4: Local Application Search / Windows Search (Default) ---
        if sys.platform.startswith('win'):
            speak(f"Searching for {target_name} on your PC", block=True)
            
            def run_win_search(app_name):
                try:
                    pyautogui.press('win')
                    time.sleep(0.5)
                    pyautogui.write(app_name)
                except Exception as e:
                    print(f"PyAutoGUI error: {e}")
                    speak("I had trouble accessing Windows search.")

            # Run in a separate thread to prevent blocking the main loop
            threading.Thread(target=run_win_search, args=(target_name,), daemon=True).start()
            return
        else:
            # Fallback for Mac/Linux: Search the web 
            speak(f"I don't have a path for {target_name} configured and I cannot perform a local search on this OS. Searching the web instead.", block=True)
            search_google(target_name)
            return
            

    # --- Media Commands ---
    if cmd.startswith('play '):
        query = cmd.replace('play ', '').strip()
        play_music_youtube(query) 
        return
    
    if 'play music' in cmd or 'play song' in cmd:
        play_music_local()
        return

    # --- Information Commands ---
    if 'news' in cmd or 'headlines' in cmd:
        speak_news()
        return

    if 'time' in cmd:
        tell_time()
        return
    
    if 'date' in cmd:
        tell_date()
        return

    if cmd.startswith(('search ', 'google ')):
        q = cmd.split(' ', 1)[-1]
        search_google(q)
        return

    if 'joke' in cmd:
        tell_joke()
        return

    # --- System Commands ---
    if cmd.startswith('launch ') or cmd.startswith('start '):
        app = cmd.split(' ', 1)[-1]
        open_app(app)
        return

    # --- Fallback ---
    # "stop" and "shutdown" are now handled in the main_loop
    speak(f"I didn't recognize that command. Searching the web for {cmd}", block=True)
    search_google(cmd)


# --------------------------- MAIN LOOP ---------------------------

def main_loop():
    """The core loop: listens for wake word, then processes commands continuously."""
    time.sleep(0.5) 
    speak("Jarvis is online. Say 'Jarvis' to wake me.")
    
    try:
        while True:
            print("\nListening for wake word...")
            text = listen(timeout=4, phrase_time_limit=3)
            
            if contains_wake_word(text):
                # NOTE: We make the "Yes?" blocking (block=True)
                # This is safer with the new lock and makes the flow more natural.
                speak('Yes?', block=True) 
                print("Wake word detected. Entering active command mode...")
                
                # -------------------------------------------------
                # NEW: This is the inner "continuous conversation" loop
                # -------------------------------------------------
                while True:
                    print("Listening for command...")
                    cmd = listen(timeout=8, phrase_time_limit=12)
                    
                    if not cmd:
                        speak('I did not hear anything. Returning to silent mode.')
                        break # Exit inner loop on silence/timeout

                    # --- Loop Control Commands ---
                    if 'stop' in cmd or 'thank you' in cmd:
                        speak("You're welcome. Returning to silent listening mode.")
                        break # Exit inner loop, go back to listening for wake word

                    if 'shutdown' in cmd or 'shut down' in cmd:
                        shutdown_pc() # This function will speak
                        break # Exit inner loop
                    
                    # --- Action Commands ---
                    # If it's not a stop command, process it
                    process_command(cmd)
                    # The loop will now repeat, listening for the next command
                # -------------------------------------------------
            
            time.sleep(0.5) 
            
    except KeyboardInterrupt:
        speak('Goodbye')
        print('\nExiting Jarvis...')
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        speak("An unexpected error occurred. Exiting the assistant.")
        sys.exit(1)


if __name__ == '__main__':
    main_loop()
