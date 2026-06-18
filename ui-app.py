import tkinter as tk
import pyttsx3
from googletrans import Translator
from shared_data import shared
import subprocess
import sys
from gtts import gTTS
from playsound import playsound
import os

translator = Translator()

root = tk.Tk()
root.title("Sign Language Translator")
root.geometry("500x500")
tk.Label(
    root,
    text="Real-Time Multilingual\nSign Language Translator",
    font=("Arial", 16, "bold")
).pack(pady=15)

tk.Label(root, text="Select Language").pack(pady=5)

language_var = tk.StringVar()
language_var.set("en")

tk.OptionMenu(root, language_var, "en", "hi", "te").pack(pady=5)


def start_camera():
    subprocess.Popen([sys.executable, "real-sentence.py"])


# ✅ FIXED CLEAR FUNCTION
def clear_sentence():
    with open("signal.txt", "w") as f:
        f.write("clear")
    print("clear requested")

def clear_history():
    history_box.delete("1.0", tk.END)

def speak_test():

    try:
        with open("sentence.txt", "r") as f:
            text = f.read().strip()

    except:
        text = ""

    if not text:
        print("No sentence detected")
        return

    lang = language_var.get()

    try:
        if lang != "en":
            text = translator.translate(text, dest=lang).text

        print("Speaking:", text)
        history_box.insert(tk.END, text + "\n")

        history_box.see(tk.END)

        filename = "voice.mp3"

        tts = gTTS(text=text, lang=lang)

        tts.save(filename)

        playsound(filename)

        os.remove(filename)

    except Exception as e:
        print("Speech error:", e)

tk.Button(root, text="Start Camera", command=start_camera, height=2, width=20).pack(pady=10)
tk.Button(root, text="Clear Sentence", command=clear_sentence, height=2, width=20).pack(pady=10)
tk.Button(root, text="Speak Test", command=speak_test, height=2, width=20).pack(pady=10)
tk.Button(
    root,
    text="Clear History",
    command=clear_history,
    height=2,
    width=20
).pack(pady=5)
tk.Label(
    root,
    text="History",
    font=("Arial", 12, "bold")
).pack(pady=10)

history_box = tk.Text(
    root,
    height=8,
    width=45
)

history_box.pack(pady=5)
root.mainloop()