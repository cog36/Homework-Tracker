import socket
import threading
import tkinter as tk
import requests
from tkinter import messagebox

HOST = '127.0.0.1'
PORT = 8000

client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

def receive():
    #recieves new messages, displays them on the screen
    while True:
        try:
            message = client_socket.recv(1024).decode('utf-8')
            if message:
                message_box.insert(tk.END, message + "\n")
        except:
            print("An error occurred while receiving messages from the server.")
            client_socket.close()
            break

def send_message(message):
    #sends message to server
    message = str(message)
    if message:
        message_entry.delete(0, tk.END)
        client_socket.send(message.encode('utf-8'))

def profanity_check(event=None):
    #checks message for profanity
    message = message_entry.get()
    api_url = 'https://api.api-ninjas.com/v1/profanityfilter?text={}'.format(message)
    response = requests.get(api_url, headers={'X-Api-Key': 'C4suSl6Wne/meK93wusmZA==xPcTIzoJQcTzXG8m'})
    if response.status_code == requests.codes.ok:
        text = response.json()
        message = text["original"]
        profanity = text["has_profanity"]
        if profanity == True:
            messagebox.showerror("Error", "Profanity is not permitted")
        else:
            send_message(message)
    else:
        print("Error:", response.status_code, response.message)


#attempts to connect to the server
try:
    client_socket.connect((HOST, PORT))
    print(f"Connected to the server at {HOST}:{PORT}")
except:
    print("Unable to connect to the server.")

#creates the chatbox window, textboxes and entries
root = tk.Tk()
root.title("Chatbox")

message_box = tk.Text(root, height=20, width=50)
message_box.pack(padx=10, pady=10)

message_label = tk.Label(root, text = "Type Here:").pack()

message_entry = tk.Entry(root, width=50)
message_entry.pack(padx=10, pady=10)
message_entry.bind('<Return>', profanity_check)

#defines threads
receive_thread = threading.Thread(target=receive)
receive_thread.start()

root.mainloop()
