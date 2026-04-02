import speech_recognition as sr
import pyttsx3
import ollama
import os, sys, time, webbrowser, threading, subprocess
import pyautogui # Volume control ke liye zaroori hai
from flask import Flask
from flask_socketio import SocketIO
from flask_cors import CORS

# settings
WAKE_WORD = "hey jarvis"

app = Flask(__name__)
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*", async_mode="threading")

_state = {"status": "Standby", "is_listening": False, "query": "", "response": ""}

def push(status, listening=False, query="", response=""):
    _state.update(status=status, is_listening=listening, query=query, response=response)
    socketio.emit("status_change", _state)

def speak(text):
    print(f"JARVIS: {text}")
    push("Speaking", response=text)
    engine = pyttsx3.init()
    engine.setProperty("rate", 175)
    engine.say(text)
    engine.runAndWait()
    push("Standby")

# ── UPDATED COMMAND HANDLER (SYSTEM & SOCIAL) ──
def handle_command(query):
    q = query.lower()
    
    # 1. Introduction (Apna intro)
    if "who are you" in q or "introduce yourself" in q or "intro" in q:
        speak("I am Jarvis, your personal AI assistant. I am developed by Kamran Ali to manage system tasks and professional workflows. How can I help you today, sir?")
        return True

    # 2. LinkedIn
    if "linkedin" in q:
        speak("Opening your LinkedIn profile, sir.")
        webbrowser.open("https://www.linkedin.com")
        return True

    # 3. CMD (Command Prompt)
    if "terminal" in q or "cmd" in q or "command prompt" in q:
        speak("Opening Command Prompt.")
        os.system("start cmd")
        return True

    # 4. Volume Controls (Using PyAutoGUI)
    if "volume up" in q or "increase volume" in q:
        speak("Increasing volume.")
        for _ in range(5): pyautogui.press("volumeup")
        return True
    
    if "volume down" in q or "decrease volume" in q:
        speak("Decreasing volume.")
        for _ in range(5): pyautogui.press("volumedown")
        return True

    if "mute" in q:
        speak("Muting audio.")
        pyautogui.press("volumemute")
        return True

    # 5. Open Folders (File Explorer)
    if "open folder" in q or "explorer" in q or "this pc" in q:
        speak("Opening File Explorer.")
        subprocess.Popen("explorer")
        return True
    
    if "downloads" in q:
        speak("Opening your downloads folder.")
        os.startfile(os.path.expanduser("~/Downloads"))
        return True

    # 6. Basic Apps (Jo pehle se thay)
    if "chrome" in q:
        speak("Opening Chrome.")
        os.system("start chrome")
        return True

    if "youtube" in q:
        speak("Opening YouTube.")
        webbrowser.open("https://www.youtube.com")
        return True

    return False

# ── AI LOGIC ──
def ask_ai(query):
    try:
        # Prompt ko thora guide kiya taake Jarvis ki tarah reply kare
        res = ollama.chat(model="llama3.2:1b", messages=[
            {"role":"system", "content":"You are Jarvis, a helpful and polite AI assistant for Kamran Ali. Keep your replies short."},
            {"role":"user","content":query}
        ])
        return res["message"]["content"].strip()
    except: return "I'm having trouble connecting to my brain, sir."

# ── MAIN ENGINE ──
def jarvis_engine():
    r = sr.Recognizer()
    r.energy_threshold = 300
    r.dynamic_energy_threshold = True
    
    with sr.Microphone() as source:
        print(">>> JARVIS READY. Say 'Hey Jarvis'...")
        r.adjust_for_ambient_noise(source, duration=1)
        
        while True:
            push("Sleeping")
            try:
                audio = r.listen(source, timeout=None, phrase_time_limit=4)
                text = r.recognize_google(audio).lower()
                print(f"Heard: {text}")

                if WAKE_WORD in text:
                    speak("Yes sir?")
                    
                    push("Listening", listening=True)
                    audio_cmd = r.listen(source, timeout=5, phrase_time_limit=8)
                    query = r.recognize_google(audio_cmd).lower()
                    print(f"Command: {query}")
                    push("Processing", query=query)

                    if not handle_command(query):
                        reply = ask_ai(query)
                        speak(reply)

            except sr.UnknownValueError:
                continue
            except Exception as e:
                print(f"Error: {e}")
                continue

if __name__ == "__main__":
    # Pehle pip install pyautogui kar lena agar nahi kiya
    threading.Thread(target=jarvis_engine, daemon=True).start()
    socketio.run(app, host="0.0.0.0", port=5000, debug=False)