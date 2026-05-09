import socket
import threading
import tkinter as tk
from tkinter import filedialog
from PIL import Image
import io
from datetime import datetime

SERVER_HOST = 'turntable.proxy.rlwy.net'
SERVER_PORT = 47357

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

hd_mode = False
y_offset = 20


# ---------------- UI ----------------
def add_bubble(msg, side):
    global y_offset

    bg_color = "#DCF8C6" if side == "me" else "#FFFFFF"
    align_x = 380 if side == "me" else 10
    anchor = "e" if side == "me" else "w"

    text_id = chat_canvas.create_text(
        align_x, y_offset + 10,
        text=msg,
        fill="black",
        font=("Arial", 11),
        width=260,
        anchor=anchor
    )

    bbox = chat_canvas.bbox(text_id)

    rect_id = chat_canvas.create_rectangle(
        bbox[0] - 10, bbox[1] - 5,
        bbox[2] + 10, bbox[3] + 5,
        fill=bg_color, outline="#E0E0E0"
    )

    chat_canvas.tag_lower(rect_id, text_id)

    time = datetime.now().strftime("%H:%M")
    chat_canvas.create_text(
        bbox[2] if side == "me" else bbox[0],
        bbox[3] + 10,
        text=time,
        font=("Arial", 7),
        fill="gray"
    )

    y_offset = bbox[3] + 40
    chat_canvas.config(scrollregion=chat_canvas.bbox("all"))
    chat_canvas.yview_moveto(1.0)


# ---------------- HD ----------------
def toggle_hd():
    global hd_mode
    hd_mode = not hd_mode
    hd_btn.config(bg="#075E54" if hd_mode else "#ccc")


# ---------------- IMAGE ----------------
def compress_image(path):
    img = Image.open(path)
    if img.mode != "RGB":
        img = img.convert("RGB")

    output = io.BytesIO()
    img.save(output, format="JPEG", quality=30)
    return output.getvalue()


def send_image():
    path = filedialog.askopenfilename(filetypes=[("Images", "*.jpg *.png *.jpeg")])
    if not path:
        return

    def run():
        try:
            data = compress_image(path) if not hd_mode else open(path, "rb").read()
            client.sendall(b"IMG:" + data + b"###END###")
            window.after(0, lambda: add_bubble("Image sent 📷", "me"))
        except:
            pass

    threading.Thread(target=run, daemon=True).start()


# ---------------- FILE ----------------
def send_file():
    path = filedialog.askopenfilename()
    if not path:
        return

    def run():
        try:
            with open(path, "rb") as f:
                data = f.read()

            client.sendall(b"FILE:" + data + b"###END###")
            window.after(0, lambda: add_bubble("File sent 📁", "me"))

        except:
            pass

    threading.Thread(target=run, daemon=True).start()


# ---------------- VIDEO ----------------
def send_video():
    path = filedialog.askopenfilename(
        filetypes=[("Videos", "*.mp4 *.avi *.mov")]
    )
    if not path:
        return

    def run():
        try:
            with open(path, "rb") as f:
                data = f.read()

            client.sendall(b"VID:" + data + b"###END###")
            window.after(0, lambda: add_bubble("Video sent 🎬", "me"))

        except:
            pass

    threading.Thread(target=run, daemon=True).start()


# ---------------- TEXT ----------------
def send_text(event=None):
    msg = entry.get()
    if msg:
        client.sendall(msg.encode() + b"###END###")
        add_bubble(msg, "me")
        entry.delete(0, tk.END)


# ---------------- RECEIVE ----------------
def receive_loop():
    buffer = b""

    while True:
        try:
            chunk = client.recv(16384)
            if not chunk:
                break

            buffer += chunk

            while b"###END###" in buffer:
                msg, buffer = buffer.split(b"###END###", 1)

                if msg.startswith(b"IMG:"):
                    window.after(0, lambda: add_bubble("Image received 📷", "other"))

                elif msg.startswith(b"FILE:"):
                    window.after(0, lambda: add_bubble("File received 📁", "other"))

                elif msg.startswith(b"VID:"):
                    window.after(0, lambda: add_bubble("Video received 🎬", "other"))

                else:
                    window.after(0, lambda m=msg: add_bubble(m.decode(), "other"))

        except:
            break


# ---------------- UI ----------------
window = tk.Tk()
window.title("Deboo Chat")
window.geometry("420x600")
window.configure(bg="#E5DDD5")

chat_frame = tk.Frame(window)
chat_frame.pack(fill=tk.BOTH, expand=True)

chat_canvas = tk.Canvas(chat_frame, bg="#E5DDD5")
chat_canvas.pack(fill=tk.BOTH, expand=True)

entry = tk.Entry(window, font=("Arial", 12))
entry.pack(side=tk.LEFT, padx=5, pady=5, fill=tk.X, expand=True)
entry.bind("<Return>", send_text)

hd_btn = tk.Button(window, text="HD", command=toggle_hd, bg="#ccc")
hd_btn.pack(side=tk.LEFT)

img_btn = tk.Button(window, text="📷", command=send_image)
img_btn.pack(side=tk.LEFT)

file_btn = tk.Button(window, text="📁", command=send_file)
file_btn.pack(side=tk.LEFT)

vid_btn = tk.Button(window, text="🎬", command=send_video)
vid_btn.pack(side=tk.LEFT)

send_btn = tk.Button(window, text="Send", command=send_text, bg="#075E54", fg="white")
send_btn.pack(side=tk.LEFT)


# ---------------- CONNECT ----------------
try:
    client.connect((SERVER_HOST, SERVER_PORT))
    threading.Thread(target=receive_loop, daemon=True).start()
except:
    add_bubble("Server offline!", "other")

window.mainloop()