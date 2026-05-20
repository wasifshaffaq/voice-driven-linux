#!/usr/bin/env python3
import os
import sys
import json
import re
import argparse
import subprocess
import requests
import speech_recognition as sr

# Path configurations
CONFIG_DIR = os.path.expanduser("~/.config/voice-assistant")
COMMANDS_FILE = os.path.join(CONFIG_DIR, "commands.json")
WAKE_WORD = "computer"

def notify(title, message, urgency="normal"):
    """Sends a desktop notification via notify-send."""
    try:
        subprocess.run(["notify-send", "-u", urgency, title, message], check=False)
    except Exception:
        pass

def play_sound(sound_type):
    """Plays system sound cues as audio feedback."""
    sound_paths = {
        "start": "/usr/share/sounds/freedesktop/stereo/audio-volume-change.oga",
        "success": "/usr/share/sounds/freedesktop/stereo/complete.oga",
        "error": "/usr/share/sounds/freedesktop/stereo/dialog-warning.oga"
    }
    path = sound_paths.get(sound_type)
    if path and os.path.exists(path):
        # Try pipewire/pulseaudio first, fallback to aplay
        for player in [["pw-play", path], ["paplay", path], ["aplay", path]]:
            try:
                subprocess.Popen(player, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                return
            except Exception:
                continue

def speak(text):
    """Speaks text using pyttsx3 or espeak-ng, with desktop notification fallback."""
    print(f"Assistant: {text}")
    notify("Voice Assistant", text)
    
    # Try using pyttsx3 (if installed)
    try:
        import pyttsx3
        engine = pyttsx3.init()
        engine.say(text)
        engine.runAndWait()
        return
    except Exception:
        pass

    # Fallback to espeak-ng via shell
    try:
        subprocess.run(["espeak-ng", text], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
    except Exception:
        # If espeak-ng fails, try espeak
        try:
            subprocess.run(["espeak", text], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
        except Exception:
            pass

def load_commands():
    """Loads matching rules from commands.json."""
    if not os.path.exists(COMMANDS_FILE):
        # Fallback default commands if file doesn't exist
        return []
    try:
        with open(COMMANDS_FILE, 'r') as f:
            data = json.load(f)
            return data.get("commands", [])
    except Exception as e:
        print(f"Error loading commands: {e}")
        return []

def ask_ollama(prompt):
    """Queries local Ollama AI model."""
    url = "http://localhost:11434/api/generate"
    payload = {
        "model": "llama3",
        "prompt": prompt,
        "stream": False
    }
    try:
        speak("Thinking...")
        response = requests.post(url, json=payload, timeout=15)
        if response.status_code == 200:
            result = response.json()
            return result.get("response", "I could not generate an answer.")
        else:
            return "Ollama returned an error status code."
    except requests.exceptions.RequestException:
        return "Failed to connect to local Ollama. Please check if the service is running."

def execute_command(command_str):
    """Executes a shell command after expanding paths."""
    expanded = os.path.expanduser(command_str)
    try:
        # Run command in background using system shell
        subprocess.Popen(expanded, shell=True, start_new_session=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    except Exception as e:
        print(f"Command execution failed: {e}")
        return False

def process_text(text):
    """Matches speech input against command rules or triggers Ollama query."""
    text = text.lower().strip()
    if not text:
        return

    print(f"Recognized Speech: '{text}'")

    # 1. Check for Ollama prompt (e.g. "ask ai ...")
    ai_match = re.match(r"^(ask\s+ai|ask\s+ollama|hey\s+ollama)\s+(.*)$", text)
    if ai_match:
        prompt = ai_match.group(2)
        answer = ask_ollama(prompt)
        speak(answer)
        return

    # 2. Check predefined commands
    commands = load_commands()
    for item in commands:
        pattern = item.get("pattern")
        cmd = item.get("command")
        resp = item.get("response", "Executing command")
        
        if pattern and cmd:
            if re.search(pattern, text):
                speak(resp)
                play_sound("success")
                execute_command(cmd)
                return

    # 3. Default no-match
    speak("Command not recognized.")
    play_sound("error")

def listen_once(recognizer, microphone):
    """Listens for a single voice phrase and processes it."""
    with microphone as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        print("Listening...")
        play_sound("start")
        notify("Voice Assistant", "Listening for command...", urgency="low")
        try:
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=5)
        except sr.WaitTimeoutError:
            print("Listening timed out.")
            return

    try:
        # Use Google Speech Recognition as default fast online API
        text = recognizer.recognize_google(audio)
        process_text(text)
    except sr.UnknownValueError:
        print("Speech could not be understood.")
        speak("I didn't catch that.")
        play_sound("error")
    except sr.RequestError as e:
        print(f"API Request failed: {e}")
        # Try offline vosk/sphinx if available
        try:
            print("Trying offline recognition...")
            text = recognizer.recognize_sphinx(audio)
            process_text(text)
        except Exception as ex:
            speak("Speech recognition service is unavailable.")
            play_sound("error")

def daemon_loop():
    """Runs a background loop listening for the wake word."""
    r = sr.Recognizer()
    mic = sr.Microphone()
    
    print(f"Daemon mode started. Listening for wake word '{WAKE_WORD}'...")
    notify("Voice Assistant Daemon", f"Listening in background for '{WAKE_WORD}'", "low")

    with mic as source:
        r.adjust_for_ambient_noise(source, duration=1.0)

    def callback(recognizer, audio):
        try:
            # Check for wake word
            text = recognizer.recognize_google(audio).lower()
            print(f"Daemon background heard: {text}")
            if WAKE_WORD in text:
                # Play audio cue and listen for command
                listen_once(recognizer, mic)
        except sr.UnknownValueError:
            pass
        except sr.RequestError:
            # Fallback to local sphinx just to check wake word
            try:
                text = recognizer.recognize_sphinx(audio).lower()
                if WAKE_WORD in text:
                    listen_once(recognizer, mic)
            except Exception:
                pass

    # Start listening in background
    stop_listening = r.listen_in_background(mic, callback, phrase_time_limit=3)
    
    # Keep main thread alive
    import time
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("Stopping daemon...")
        stop_listening(wait_for_stop=False)

def main():
    parser = argparse.ArgumentParser(description="Voice-driven Linux Workflow Automation Backend")
    parser.add_argument("--trigger", action="store_true", help="Listen once for a command and exit (default)")
    parser.add_argument("--daemon", action="store_true", help="Run in continuous background mode listening for wake word")
    args = parser.parse_args()

    # Ensure config dir exists
    os.makedirs(CONFIG_DIR, exist_ok=True)

    if args.daemon:
        daemon_loop()
    else:
        r = sr.Recognizer()
        mic = sr.Microphone()
        listen_once(r, mic)

if __name__ == "__main__":
    main()
