import tkinter as tk
from tkinter import scrolledtext, messagebox, Toplevel, Label
import speech_recognition as sr
import threading
import pyttsx3
import webbrowser
import pywhatkit
import os
import subprocess
import pyautogui
import requests
import base64
from PIL import Image, ImageTk
import io

# --- Gemini API Configuration ---
# IMPORTANT: Replace with your actual Gemini API key
GEMINI_API_KEY = "AIzaSyDXOiq5ptHdBTv5KUrbyFrLv-kdSeXtqGk"
GEMINI_API_URL_TEXT = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.0-pro:generateContent?key={GEMINI_API_KEY}"
GEMINI_API_URL_VISION = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.0-pro-vision:generateContent?key={GEMINI_API_KEY}"

class AIAssistant:
    def __init__(self, root):
        self.root = root
        self.root.title("AI Assistant")
        self.root.geometry("400x600")
        self.root.configure(bg="#2c3e50")

        self.chat_history = scrolledtext.ScrolledText(root, wrap=tk.WORD, bg="#34495e", fg="#ecf0f1", font=("Helvetica", 10))
        self.chat_history.pack(padx=10, pady=10, expand=True, fill=tk.BOTH)
        self.chat_history.config(state=tk.DISABLED)

        self.input_entry = tk.Entry(root, bg="#ecf0f1", fg="#2c3e50", font=("Helvetica", 12))
        self.input_entry.pack(padx=10, pady=5, fill=tk.X)
        self.input_entry.bind("<Return>", self.process_input)

        button_frame = tk.Frame(root, bg="#2c3e50")
        button_frame.pack(pady=5)

        self.send_button = tk.Button(button_frame, text="Send", command=self.process_input, bg="#2980b9", fg="white", font=("Helvetica", 10, "bold"))
        self.send_button.pack(side=tk.LEFT, padx=5)

        self.listen_button = tk.Button(button_frame, text="Listen", command=self.listen, bg="#27ae60", fg="white", font=("Helvetica", 10, "bold"))
        self.listen_button.pack(side=tk.LEFT, padx=5)
        
        self.screenshot_button = tk.Button(button_frame, text="Screenshot", command=self.handle_screenshot, bg="#f39c12", fg="white", font=("Helvetica", 10, "bold"))
        self.screenshot_button.pack(side=tk.LEFT, padx=5)

        self.engine = pyttsx3.init()
        self.recognizer = sr.Recognizer()

        self.add_message("Assistant: Hello! How can I help you today?")

    def add_message(self, message, sender="assistant"):
        self.chat_history.config(state=tk.NORMAL)
        if sender == "user":
            self.chat_history.insert(tk.END, f"You: {message}\n", "user_message")
        else:
            self.chat_history.insert(tk.END, f"Assistant: {message}\n", "assistant_message")
        self.chat_history.config(state=tk.DISABLED)
        self.chat_history.yview(tk.END)
        self.chat_history.tag_config("user_message", foreground="#3498db")
        self.chat_history.tag_config("assistant_message", foreground="#ecf0f1")

    def speak(self, text):
        self.engine.say(text)
        self.engine.runAndWait()

    def listen(self):
        threading.Thread(target=self._listen_thread).start()

    def _listen_thread(self):
        with sr.Microphone() as source:
            self.add_message("Assistant: Listening...")
            self.recognizer.adjust_for_ambient_noise(source)
            audio = self.recognizer.listen(source)

        try:
            command = self.recognizer.recognize_google(audio)
            self.add_message(command, sender="user")
            self.process_command(command)
        except sr.UnknownValueError:
            self.add_message("Assistant: Sorry, I did not understand that.")
            self.speak("Sorry, I did not understand that.")
        except sr.RequestError:
            self.add_message("Assistant: Could not request results; check your network connection.")
            self.speak("Could not request results; check your network connection.")

    def process_input(self, event=None):
        user_input = self.input_entry.get()
        if user_input:
            self.add_message(user_input, sender="user")
            self.input_entry.delete(0, tk.END)
            self.process_command(user_input)

    def process_command(self, command):
        command = command.lower()
        if "open website" in command:
            website = command.replace("open website", "").strip()
            webbrowser.open(f"https://{website}.com")
            self.add_message(f"Assistant: Opening {website}.com")
            self.speak(f"Opening {website}.com")
        elif "play on spotify" in command:
            song = command.replace("play on spotify", "").strip()
            pywhatkit.playonyt(song) # Uses YouTube to play, as direct Spotify control is complex
            self.add_message(f"Assistant: Playing {song} on YouTube Music.")
            self.speak(f"Playing {song} on YouTube Music.")
        elif "play on youtube" in command:
            video = command.replace("play on youtube", "").strip()
            pywhatkit.playonyt(video)
            self.add_message(f"Assistant: Playing {video} on YouTube.")
            self.speak(f"Playing {video} on YouTube.")
        elif "search on youtube for" in command:
            query = command.replace("search on youtube for", "").strip()
            webbrowser.open(f"https://www.youtube.com/results?search_query={query}")
            self.add_message(f"Assistant: Searching for {query} on YouTube.")
            self.speak(f"Searching for {query} on YouTube.")
        elif "search for file" in command:
            filename = command.replace("search for file", "").strip()
            self.search_file(filename)
        elif "open app" in command:
            app_name = command.replace("open app", "").strip()
            self.open_app(app_name)
        elif "turn on bluetooth" in command:
            self.toggle_bluetooth("on")
        elif "turn off bluetooth" in command:
            self.toggle_bluetooth("off")
        elif "turn on wifi" in command:
            self.toggle_wifi("on")
        elif "turn off wifi" in command:
            self.toggle_wifi("off")
        else:
            self.chat_with_gemini(command)

    def search_file(self, filename):
        # Searches the desktop for the file
        desktop = os.path.join(os.path.join(os.environ['USERPROFILE']), 'Desktop')
        for root, dirs, files in os.walk(desktop):
            if filename in files:
                file_path = os.path.join(root, filename)
                self.add_message(f"Assistant: Found {filename} at {file_path}")
                self.speak(f"Found {filename}")
                os.startfile(file_path)
                return
        self.add_message(f"Assistant: Could not find {filename} on your desktop.")
        self.speak(f"Could not find {filename} on your desktop.")

    def open_app(self, app_name):
        try:
            subprocess.Popen(f"start {app_name}", shell=True)
            self.add_message(f"Assistant: Opening {app_name}")
            self.speak(f"Opening {app_name}")
        except Exception as e:
            self.add_message(f"Assistant: Could not open {app_name}. Error: {e}")
            self.speak(f"Could not open {app_name}.")

    def toggle_bluetooth(self, state):
        # This is a placeholder. Actual implementation depends on the OS and hardware.
        # For Windows, you might need to use a third-party library or a complex script.
        self.add_message(f"Assistant: Turning Bluetooth {state} is not yet supported on this system.")
        self.speak(f"Turning Bluetooth {state} is not yet supported on this system.")

    def toggle_wifi(self, state):
        try:
            if state == "on":
                subprocess.run(["netsh", "interface", "set", "interface", "Wi-Fi", "admin=enable"], check=True)
                self.add_message("Assistant: Wi-Fi turned on.")
                self.speak("Wi-Fi turned on.")
            elif state == "off":
                subprocess.run(["netsh", "interface", "set", "interface", "Wi-Fi", "admin=disable"], check=True)
                self.add_message("Assistant: Wi-Fi turned off.")
                self.speak("Wi-Fi turned off.")
        except Exception as e:
            self.add_message(f"Assistant: Could not change Wi-Fi state. Error: {e}")
            self.speak("Could not change Wi-Fi state.")

    def chat_with_gemini(self, prompt):
        headers = {"Content-Type": "application/json"}
        data = {
            "contents": [{
                "parts": [{"text": prompt}]
            }]
        }
        try:
            response = requests.post(GEMINI_API_URL_TEXT, headers=headers, json=data)
            response.raise_for_status()
            result = response.json()
            answer = result['candidates'][0]['content']['parts'][0]['text']
            self.add_message(f"Assistant: {answer}")
            self.speak(answer)
        except requests.exceptions.RequestException as e:
            self.add_message(f"Assistant: Error communicating with Gemini: {e}")
            self.speak("Sorry, I'm having trouble connecting to the AI service.")

    def handle_screenshot(self):
        self.root.iconify() # Minimize the window
        screenshot = pyautogui.screenshot()
        self.root.deiconify() # Restore the window

        screenshot_window = Toplevel(self.root)
        screenshot_window.title("Screenshot")
        
        img_byte_arr = io.BytesIO()
        screenshot.save(img_byte_arr, format='PNG')
        img_byte_arr = img_byte_arr.getvalue()
        
        img = Image.open(io.BytesIO(img_byte_arr))
        img.thumbnail((400, 300))
        photo = ImageTk.PhotoImage(img)
        
        label = Label(screenshot_window, image=photo)
        label.image = photo
        label.pack()

        prompt_entry = tk.Entry(screenshot_window, width=50)
        prompt_entry.pack(pady=5)
        
        def process_screenshot_prompt():
            prompt = prompt_entry.get()
            if prompt:
                self.process_screenshot(img_byte_arr, prompt)
                screenshot_window.destroy()

        process_button = tk.Button(screenshot_window, text="Process", command=process_screenshot_prompt)
        process_button.pack(pady=5)

    def process_screenshot(self, image_data, prompt):
        encoded_image = base64.b64encode(image_data).decode('utf-8')
        
        headers = {"Content-Type": "application/json"}
        data = {
            "contents": [{
                "parts": [
                    {"text": prompt},
                    {
                        "inline_data": {
                            "mime_type": "image/png",
                            "data": encoded_image
                        }
                    }
                ]
            }]
        }

        try:
            response = requests.post(GEMINI_API_URL_VISION, headers=headers, json=data)
            response.raise_for_status()
            result = response.json()
            answer = result['candidates'][0]['content']['parts'][0]['text']
            self.add_message(f"Assistant: {answer}")
            self.speak(answer)
        except requests.exceptions.RequestException as e:
            self.add_message(f"Assistant: Error processing screenshot: {e}")
            self.speak("Sorry, I had trouble analyzing the screenshot.")

if __name__ == "__main__":
    root = tk.Tk()
    app = AIAssistant(root)
    root.mainloop()
