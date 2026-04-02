                                                                """
JARVIS MIC DIAGNOSTIC
=====================
Pehle yeh script chalao — pata chalega mic ka kya masla hai
Run: python mic_test.py
"""

import speech_recognition as sr
import pyaudio
import sys

print("=" * 55)
print("  JARVIS MIC DIAGNOSTIC TOOL")
print("=" * 55)

# Step 1: PyAudio check
print("\n[1] PyAudio devices check...")
p = pyaudio.PyAudio()
device_count = p.get_device_count()
print(f"    Total devices found: {device_count}")

default_input = None
for i in range(device_count):
    info = p.get_device_info_by_index(i)
    if info["maxInputChannels"] > 0:
        marker = " <-- DEFAULT INPUT" if i == p.get_default_input_device_info()["index"] else ""
        print(f"    [{i}] {info['name']}  (inputs: {info['maxInputChannels']}){marker}")
        if i == p.get_default_input_device_info()["index"]:
            default_input = i

print(f"\n    Default input device index: {default_input}")
p.terminate()

# Step 2: SpeechRecognition mic list
print("\n[2] SpeechRecognition mic list...")
mics = sr.Microphone.list_microphone_names()
for i, name in enumerate(mics):
    print(f"    [{i}] {name}")

if not mics:
    print("    ERROR: Koi bhi mic nahi mila! PyAudio install check karo.")
    sys.exit(1)

# Step 3: Test actual listening
print("\n[3] Mic listen test — 5 seconds bolo kuch bhi...")
r = sr.Recognizer()
r.energy_threshold = 100          # bahut low rakha — zaroor pick up karega
r.dynamic_energy_threshold = False # dynamic band karo test ke liye

try:
    with sr.Microphone() as source:
        print("    Ambient noise adjust kar raha hai (1 sec)...")
        r.adjust_for_ambient_noise(source, duration=1)
        print(f"    Energy threshold after adjustment: {r.energy_threshold:.1f}")
        print("    >>> AB BOLO kuch bhi (5 seconds) <<<")
        audio = r.listen(source, timeout=5, phrase_time_limit=5)
        print(f"    Audio captured! Size: {len(audio.get_raw_data())} bytes")

        print("    Google STT se recognize kar raha hai...")
        text = r.recognize_google(audio, language="en-US")
        print(f"\n    ✓ RECOGNIZED: '{text}'")
        print("\n    Mic WORKING hai! Backend mein koi aur masla hai.")

except sr.WaitTimeoutError:
    print("\n    ✗ TIMEOUT — Koi awaaz nahi aayi!")
    print("    Possible causes:")
    print("      - Mic muted hai Windows mein")
    print("      - Energy threshold bahut high hai")
    print("      - Wrong mic device select ho raha hai")

except sr.UnknownValueError:
    print("\n    Audio mila lekin samajh nahi aaya.")
    print("    Mic physically kaam kar raha hai. Internet check karo (Google STT needs internet).")

except Exception as e:
    print(f"\n    ERROR: {e}")

# Step 4: Specific device test
print("\n[4] Specific device index test...")
print("    Upar wali list mein apna mic ka number dekho.")
print("    Backend mein yeh line change karo:")
print()
print("    with sr.Microphone() as source:")
print("    -->")
print("    with sr.Microphone(device_index=N) as source:   # N = aapka mic number")
print()

print("=" * 55)
print("  NEXT STEPS:")
print("  1. Agar 'RECOGNIZED' aaya   → backend issue hai")
print("  2. Agar 'TIMEOUT' aaya      → mic/Windows issue hai")
print("  3. Agar 'ERROR' aaya        → PyAudio/driver issue hai")
print("=" * 55)