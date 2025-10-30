Jarvis AI - Python Voice Assistant

A single-file, offline-first voice assistant for Python, designed for simplicity and robustness. It listens for a wake word ("Jarvis") and can perform a variety of tasks, from opening applications and searching the web to telling jokes and reading the news.

This version features a continuous conversation mode, meaning Jarvis stays "awake" and listens for multiple commands after the wake word is spoken, until you say "stop".

Features

🗣️ Core Controls

Wake Word: "Jarvis", "Hey Jarvis"

Continuous Conversation: Stays active after waking up.

Stop Listening: "stop", "thank you" (returns to sleep/wake-word listening).

🖥️ System & Applications

Smart Open: open [something] or go to [something]

Opens configured apps (e.g., "open chrome").

Opens websites (e.g., "open https://www.google.com/search?q=google.com").

Searches your local PC (Windows) or Google (Mac/Linux) for anything else.

Launch App: launch [app name] or start [app name]

Directly opens an app from your configured list.

Shutdown: shutdown or shut down

Initiates a 1-minute system shutdown.

🌐 Information & Search

Google Search: search [query] or google [query]

News: news or headlines

Time: time

Date: date

Jokes: joke

🎵 Media

YouTube: play [song or artist]

Local Music: play music or play song

❓ Fallback

If a command isn't recognized, Jarvis will automatically search Google for it.

1. Installation

This script requires several third-party Python libraries.

Make sure you have Python 3.7+ installed.

Install all required packages using pip:

pip install SpeechRecognition pyttsx3 pywhatkit feedparser pyjokes pyautogui


Cross-Platform Note: pyautogui may require additional dependencies on Linux (like python3-tk and scrot). pyttsx3 might require espeak or nsss depending on your OS.

2. Configuration

Before running the script (jarvis.py), you must edit the CONFIG section at the top of the file:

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
    "[https://news.google.com/rss](https://news.google.com/rss)",
    "[https://rss.nytimes.com/services/xml/rss/nyt/HomePage.xml](https://rss.nytimes.com/services/xml/rss/nyt/HomePage.xml)",
]
# Use Google Speech Recognition (requires internet).
USE_GOOGLE_ASR = True
# ----------------------------------------------------------------


Key Configuration Steps:

MUSIC_FOLDER: Change this to the absolute path of your local music folder if you want to use the "play music" command. os.path.expanduser("~/Music") is a good default for Mac/Linux.

APPS: This is the most important part. You must add your own applications here.

The key (e.g., 'chrome') is the word you will speak. It must be lowercase.

The value is the full, absolute path to the executable or .app file.

Windows Users: Use raw strings (e.g., r"C:\...") to avoid issues with backslashes.

3. Usage

Once configured, simply run the Python script from your terminal:

python jarvis.py


The script will initialize, and you will hear "Jarvis is online. Say 'Jarvis' to wake me."

Say "Jarvis" to activate the continuous listening mode. You will hear "Yes?".

You can now give any of the commands from the feature list.

Say "stop" or "thank you" to put Jarvis back to sleep.

Press Ctrl+C in the terminal to exit the program.
