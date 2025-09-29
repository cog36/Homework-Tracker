import socket
import threading
import tkinter as tk

#sets the IP address and port number for communications
HOST = '127.0.0.1'
PORT = 8000

#creates a new socket object
server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.bind((HOST, PORT))
server_socket.listen(5)
print(f'Server listening on {HOST}:{PORT}')

#creates arrays to store the clients and their nicknames
clients = []
nicknames = []

def broadcast(message):
    #broadcast function to send the messages
    for client in clients:
        try:
            client.send(message)
        except:
            clients.remove(client)

def handle_client(client, nickname):
    #handles incoming messages from clients and displays them, removes clients if there's an error (client leaves the chat)
    while True:
        try:
            message = client.recv(1024)
            broadcast(f"{nickname}: {message.decode('utf-8')}".encode('utf-8'))
        except:
            index = clients.index(client)
            clients.remove(client)
            client.close()
            nickname = nicknames[index]
            broadcast(f"{nickname} left the chat.".encode('utf-8'))
            nicknames.remove(nickname)
            break

def accept_connections():
    #accepts connections from new clients
    while True:
        client, address = server_socket.accept()
        print(f"New connection from {str(address)}")

        client.send("Enter a nickname in the box below: ".encode('utf-8'))
        nickname = client.recv(1024).decode('utf-8')
        nicknames.append(nickname)
        clients.append(client)

        print(f"Nickname of the client is {nickname}")
        broadcast(f"{nickname} joined the chat.".encode('utf-8'))

        thread = threading.Thread(target=handle_client, args=(client, nickname))
        thread.start()

#defines the thread for accepting new connections
accept_thread = threading.Thread(target=accept_connections)
accept_thread.start()
