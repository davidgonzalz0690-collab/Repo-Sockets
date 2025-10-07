import socket
import threading
import tkinter as tk
from tkinter import scrolledtext, simpledialog, messagebox, filedialog
import os

HOST = 'localhost'
PORT = 6000
BUFFER_SIZE = 1024

def recibir(sock):
    while True:
        try:
            data = sock.recv(BUFFER_SIZE)
            if not data:
                break

            try:
                mensaje = data.decode(errors="ignore")
            except:
                continue  # ignorar si no es texto

            if mensaje.startswith("[ARCHIVO]"):
                mostrar_mensaje(f"📎 {mensaje}")
            else:
                mostrar_mensaje(mensaje)

        except:
            break

def mostrar_mensaje(mensaje):
    chat_area.config(state=tk.NORMAL)
    chat_area.insert(tk.END, mensaje + "\n")
    chat_area.config(state=tk.DISABLED)
    chat_area.see(tk.END)

def enviar_mensaje():
    mensaje = entrada.get()
    if mensaje:
        try:
            s.send(f"{usuario}: {mensaje}".encode())
            entrada.delete(0, tk.END)
        except:
            messagebox.showerror("Error", "No se pudo enviar el mensaje (desconectado)")
            root.quit()

def enviar_archivo():
    archivo = filedialog.askopenfilename(title="Selecciona un archivo")
    if archivo:
        try:
            nombre = os.path.basename(archivo)
            tamaño = os.path.getsize(archivo)

            # Enviar encabezado
            encabezado = f"[ARCHIVO]|{nombre}|{tamaño}"
            s.send(encabezado.encode())

            # Enviar contenido binario
            with open(archivo, "rb") as f:
                while True:
                    chunk = f.read(BUFFER_SIZE)
                    if not chunk:
                        break
                    s.send(chunk)

            mostrar_mensaje(f"📤 Archivo enviado: {nombre}")

        except Exception as e:
            messagebox.showerror("Error", f"No se pudo enviar el archivo: {e}")

# --- Interfaz Tkinter ---
root = tk.Tk()
root.title("Cliente de Chat")
root.geometry("500x400")
root.minsize(400, 300)

chat_area = scrolledtext.ScrolledText(root, state=tk.DISABLED, wrap=tk.WORD)
chat_area.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

entrada_frame = tk.Frame(root)
entrada_frame.pack(fill=tk.X, padx=10, pady=5)

entrada = tk.Entry(entrada_frame)
entrada.pack(side=tk.LEFT, fill=tk.X, expand=True)
entrada.bind("<Return>", lambda event: enviar_mensaje())

boton_enviar = tk.Button(entrada_frame, text="Enviar", command=enviar_mensaje)
boton_enviar.pack(side=tk.LEFT, padx=5)

boton_archivo = tk.Button(root, text="📎 Adjuntar Archivo", command=enviar_archivo)
boton_archivo.pack(pady=5)

# --- Conexión ---
try:
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.connect((HOST, PORT))
except:
    messagebox.showerror("Error", "No se pudo conectar al servidor.")
    root.destroy()
    exit()

usuario = simpledialog.askstring("Usuario", "Ingresa tu nombre:")
if not usuario:
    usuario = "Anónimo"

threading.Thread(target=recibir, args=(s,), daemon=True).start()

root.mainloop()
