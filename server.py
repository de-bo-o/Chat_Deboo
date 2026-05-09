import socket
import threading
import os

clients = []

def broadcast(msg, sender):
    for c in clients:
        if c != sender:
            try:
                c.send(msg)
            except:
                if c in clients:
                    clients.remove(c)

def handle_client(client):
    buffer = b""

    while True:
        try:
            data = client.recv(16384)
            if not data:
                break

            buffer += data

            while b"###END###" in buffer:
                msg, buffer = buffer.split(b"###END###", 1)
                broadcast(msg + b"###END###", client)

        except:
            break

    if client in clients:
        clients.remove(client)
    client.close()


server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
PORT = int(os.environ.get("PORT", 5555))
server.bind(("0.0.0.0", PORT))
server.listen()

print("Server running...")

while True:
    c, addr = server.accept()
    clients.append(c)
    threading.Thread(target=handle_client, args=(c,)).start()