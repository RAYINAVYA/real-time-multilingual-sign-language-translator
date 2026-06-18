import pyttsx3

engine = pyttsx3.init()

text = "My name is Navya."

engine.say(text)

engine.runAndWait()