import tkinter as tk
from tkinter import messagebox
from tkinter import ttk
import pyttsx3
import datetime
import speech_recognition as sr
import wikipedia
import smtplib
import pyautogui
import psutil
import pyjokes
import requests
import os
import subprocess  # For running OS commands
import webbrowser
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import time
import threading
from PIL import Image, ImageTk

# Initialize speech engine
engine = pyttsx3.init()
engine.setProperty('rate', 190)
voices = engine.getProperty('voices')
engine.setProperty('voice', voices[1].id)
engine.setProperty('volume', 1)

# Initialize the Tkinter window
root = tk.Tk()
root.title("Assistant buddy!")
root.geometry("600x800")
root.configure(bg="black")

# Adding a header label
header_label = tk.Label(root, text=" Assistant Buddy!", font=("Helvetica", 24, "bold"), fg="green", bg="black")
header_label.pack(pady=20)

# Text box for logs
log_text = tk.Text(root, height=15, width=50, font=("Arial", 12), bd=0, wrap="word", bg="black", fg="green")
log_text.pack(pady=10)
log_text.tag_configure("center", justify="center")

# Function to log messages to the UI
def log_message(message):
    log_text.insert(tk.END, message + "\n")
    log_text.yview(tk.END)

# Function to speak
def speak(audio):
    engine.say(audio)
    engine.runAndWait()

# Function to take voice commands
def takeCommand():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening...")
        r.pause_threshold = 0.5
        audio = r.listen(source)

    try:
        print("Recognizing...")
        query = r.recognize_google(audio, language='en-in')
        print(query)
    except Exception as e:
        print(e)
        speak("Say that again please...")
        return "None"

    return query

# Send email function
SENDER_EMAIL = os.getenv('SENDER_EMAIL')
SENDER_PASSWORD = os.getenv('SENDER_PASSWORD')

def send_email(to, content):
    smtp_server = "smtp.gmail.com"
    smtp_port = 587

    msg = MIMEMultipart()
    msg['From'] = SENDER_EMAIL
    msg['To'] = to
    msg['Subject'] = "Assistant Email"
    msg.attach(MIMEText(content, 'plain'))

    try:
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        server.sendmail(SENDER_EMAIL, to, msg.as_string())
        server.quit()
        log_message("Email sent successfully!")
        speak("Email has been sent successfully.")
    except Exception as e:
        log_message("Error while sending email: " + str(e))
        speak("I couldn't send the email. Please try again.")

# Updated 'send email' command handling in `on_voice_input`


# Get weather function
def get_weather(city):
    api_key = "be086a6f74b82245c462c604f33cac0c"  # Replace with your OpenWeatherMap API key
    base_url = "http://api.openweathermap.org/data/2.5/weather?"
    complete_url = base_url + "q=" + city + "&appid=" + api_key
    response = requests.get(complete_url)
    data = response.json()

    if data["cod"] != "404":
        main_data = data["main"]
        weather_data = data["weather"][0]
        temperature = main_data["temp"] - 273.15
        pressure = main_data["pressure"]
        humidity = main_data["humidity"]
        weather_description = weather_data["description"]

        weather_info = f"The temperature in {city} is {temperature:.2f}°C with {weather_description}. " \
                       f"The pressure is {pressure} hPa and the humidity is {humidity}%."
        log_message(weather_info)
        speak(weather_info)
    else:
        message = f"City {city} not found. Please check the spelling."
        log_message(message)
        speak(message)

def open_website():
    speak("Which website would you like to open?")
    command = takeCommand().lower()
    
    common_sites = {
        "google": "https://www.google.com",
        "youtube": "https://www.youtube.com",
        "facebook": "https://www.facebook.com",
        "github": "https://www.github.com"
    }

    for site, url in common_sites.items():
        if site in command:
            log_message(f"Opening {site}...")
            speak(f"Opening {site}")
            webbrowser.open(url)
            return

def set_reminder():
    speak("What should I remind you about?")
    reminder_message = takeCommand().lower()
    speak("In how many minutes should I remind you?")
    try:
        delay_minutes = int(takeCommand())
        delay_seconds = delay_minutes * 60  # Convert minutes to seconds
        log_message(f"Reminder set for {delay_minutes} minutes: {reminder_message}")
        speak(f"Reminder set for {delay_minutes} minutes. I will remind you shortly.")

        def reminder_task():
            time.sleep(delay_seconds)  # Wait for the specified time
            log_message(f"Reminder: {reminder_message}")
            speak(f"Here is your reminder: {reminder_message}")

        threading.Thread(target=reminder_task).start()  # Start the reminder in a separate thread
    except ValueError:
        speak("Sorry, I couldn't understand the time duration. Please try again.")

# Play song function
def play_song():
    speak("What song would you like me to play?")
    song_name = takeCommand().lower()

    if song_name:
        webbrowser.open(f"https://www.youtube.com/results?search_query={song_name}")
        log_message(f"Searching and playing song: {song_name}")
        speak(f"Playing {song_name} from YouTube")

# Get time and date function
def get_time_date():
    now = datetime.datetime.now()
    current_time = now.strftime("%H:%M:%S")
    current_date = now.strftime("%Y-%m-%d")
    time_date_info = f"The current time is {current_time} and today's date is {current_date}."
    log_message(time_date_info)
    speak(time_date_info)

# Wikipedia search function
def search_wikipedia():
    speak("What topic would you like to search on Wikipedia?")
    topic = takeCommand().lower()
    if topic:
        try:
            summary = wikipedia.summary(topic, sentences=2)
            log_message(f"Found on Wikipedia: {summary}")
            speak(f"According to Wikipedia: {summary}")
        except Exception as e:
            log_message("Error: " + str(e))
            speak("Sorry, I couldn't find anything on Wikipedia.")

# Open OS-specific tools
def open_webcam():
    try:
        log_message("Opening webcam...")
        speak("Opening webcam")
        subprocess.run("start microsoft.windows.camera:", shell=True)
    except Exception as e:
        log_message("Could not open the webcam.")
        speak("Sorry, I couldn't open the webcam.")

# Function to open MS Office applications
def open_office_app():
    speak("Which MS Office application would you like to open? Please say Word, Excel, or PowerPoint.")
    command = takeCommand().lower()

    if "word" in command:
        try:
            log_message("Opening Microsoft Word...")
            speak("Opening Microsoft Word")
            subprocess.run("start winword", shell=True)  # Opens Microsoft Word
        except Exception as e:
            log_message("Could not open Microsoft Word.")
            speak("Sorry, I couldn't open Microsoft Word.")
    
    elif "excel" in command:
        try:
            log_message("Opening Microsoft Excel...")
            speak("Opening Microsoft Excel")
            subprocess.run("start excel", shell=True)  # Opens Microsoft Excel
        except Exception as e:
            log_message("Could not open Microsoft Excel.")
            speak("Sorry, I couldn't open Microsoft Excel.")
    
    elif "powerpoint" in command:
        try:
            log_message("Opening Microsoft PowerPoint...")
            speak("Opening Microsoft PowerPoint")
            subprocess.run("start powerpnt", shell=True)  # Opens Microsoft PowerPoint
        except Exception as e:
            log_message("Could not open Microsoft PowerPoint.")
            speak("Sorry, I couldn't open Microsoft PowerPoint.")
    
    else:
        speak("I didn't understand that. Please say Word, Excel, or PowerPoint.")


def open_settings():
    try:
        log_message("Opening system settings...")
        speak("Opening system settings")
        subprocess.run("start ms-settings:", shell=True)
    except Exception as e:
        log_message("Could not open system settings.")
        speak("Sorry, I couldn't open system settings.")

def open_file_explorer():
    try:
        log_message("Opening file explorer...")
        speak("Opening file explorer")
        subprocess.run("explorer", shell=True)
    except Exception as e:
        log_message("Could not open file explorer.")
        speak("Sorry, I couldn't open file explorer.")

# Open Calculator
def open_calculator():
    try:
        log_message("Opening calculator...")
        speak("Opening calculator")
        subprocess.run("calc", shell=True)  # Windows command to open Calculator
    except Exception as e:
        log_message("Could not open the calculator.")
        speak("Sorry, I couldn't open the calculator.")

# Open Notepad
def open_notepad():
    try:
        log_message("Opening Notepad...")
        speak("Opening Notepad")
        subprocess.run("notepad", shell=True)  # Windows command to open Notepad
    except Exception as e:
        log_message("Could not open Notepad.")
        speak("Sorry, I couldn't open Notepad.")

def get_greeting():
    current_hour = datetime.datetime.now().hour
    if current_hour < 12:
        return "Good Morning"
    elif 12 <= current_hour < 17:
        return "Good Afternoon"
    else:
        return "Good Night"

def on_voice_input():
    greeting = get_greeting()  # Get the greeting based on the time
    speak(greeting + ", finally you remembered me thank you vikit?")
    log_message(greeting + ", how can I help you vikit?")  # Log the greeting in the UI
    
    while True:
        # Get user command
        command = takeCommand()
        
        # Check if command is None or empty (to handle "None" responses)
        if not command or command.strip() == "none":
            continue  # Skip to the next iteration if no valid command

        command = command.lower()

        # If the command is "goodbye", stop the program
        if "good bye" in command or "exit" in command or "i am done" in command or "quit"  in command or "bye" in command:
            speak("Goodbye! Have a great day!")
            log_message("Goodbye! The assistant is shutting down.")
            root.quit()  # This will stop the Tkinter event loop and close the window
            break  # Exit the loop and stop the assistant

        if "send email" in command:
            speak("What is the recipient's email?")
            recipient_email = takeCommand().lower()
            speak("What is the message for the email?")
            email_content = takeCommand()
            if recipient_email and email_content:
                send_email(recipient_email, email_content)
            else:
                speak("Sorry, I need both the recipient's email and the message to send an email.")
        elif "weather" in command:
            speak("Which city do you want the weather for?")
            city = takeCommand().lower()
            get_weather(city)
        elif "play song" in command:
            play_song()
        elif "office" in command:
            open_office_app()

        elif "time" in command or "date" in command:
            get_time_date()
        elif "wikipedia" in command:
            search_wikipedia()
        elif "open webcam" in command:
            open_webcam()
        elif "open settings" in command:
            open_settings()
        elif "open file explorer" in command:
            open_file_explorer()
        elif "calculator" in command:
            open_calculator()
        elif "notepad" in command:
            open_notepad()
        elif "joke" in command:
            joke = pyjokes.get_joke()
            log_message(joke)
            speak(joke)
        elif "shutdown" in command:
            log_message("Shutting down the system...")
            speak("Shutting down...")
            os.system("shutdown /s /t 1")
        elif "restart" in command:
            log_message("Restarting the system...")
            speak("Restarting...")
            os.system("shutdown /r /t 1")
        elif "screenshot" in command:
            img = pyautogui.screenshot()
            img.save("screenshot.png")
            log_message("Screenshot taken!")
            speak("Screenshot taken")
        elif "cpu" in command or "battery" in command:
            usage = str(psutil.cpu_percent())
            battery = psutil.sensors_battery()
            log_message(f"CPU usage is at {usage}%")
            log_message(f"Battery is at {battery.percent}%")
            speak(f"CPU usage is at {usage}% and battery is at {battery.percent}%")
        elif "open" in command:
            site_name = command.replace("open ", "").strip()
            log_message(f"Opening {site_name}...")
            speak(f"Opening {site_name}")
            webbrowser.open(f"https://{site_name}.com")
        elif "set reminder" in command or "remind me" in command:
            set_reminder()

        else:
            speak("Sorry, I didn't understand that. Please try again.")

# Greet the user when the program starts
initial_greeting = get_greeting()  # Get the greeting based on the time
speak(initial_greeting + ", welcome to Assistant Buddy!")
log_message(initial_greeting + ", welcome to Buddy Assistant!")  # Log the greeting in the UI

# Create a button to start voice input
image_path = r"C:\Users\vinod\Desktop\jarvis-1\rmic.png"  # Replace with the path to your microphone image
mic_image = Image.open(image_path)
mic_image = mic_image.resize((100, 100), Image.Resampling.LANCZOS)  # Resize the image if needed
mic_photo = ImageTk.PhotoImage(mic_image)

# Create a label to act as a button with the microphone image
mic_button = tk.Label(root, image=mic_photo, bg="#2C3E50", cursor="hand2")
mic_button.pack(pady=20)

# Bind the click event to the `on_voice_input` function
mic_button.bind("<Button-1>", lambda event: on_voice_input())

# Start the Tkinter event loop
root.mainloop()
