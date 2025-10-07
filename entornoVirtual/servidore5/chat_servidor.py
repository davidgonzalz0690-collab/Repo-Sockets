import socket
import threading
import os

HOST = 'localhost'
PORT = 6000
BUFFER_SIZE = 1024
clientes = []

def manejar_cliente(conn, addr):
    print(f"Cliente conectado: {addr}")
    while True:
        try:
            data = conn.recv(BUFFER_SIZE)
            if not data:
                break

            mensaje = data.decode(errors="ignore")

            # Si es archivo
            if mensaje.startswith("[ARCHIVO]"):
                _, nombre, tamaño = mensaje.split("|")
                tamaño = int(tamaño)
                recibido = b""

                # Recibir archivo completo
                while len(recibido) < tamaño:
                    chunk = conn.recv(BUFFER_SIZE)
                    if not chunk:
                        break
                    recibido += chunk

                # Guardar archivo en servidor
                with open(f"recibido_{nombre}", "wb") as f:
                    f.write(recibido)

                print(f"📥 Archivo recibido: {nombre} ({tamaño} bytes)")

                # Notificar a otros clientes (solo texto, no binario)
                for c in clientes:
                    if c != conn:
                        c.sendall(f"[ARCHIVO] {nombre} ({tamaño} bytes)".encode())

            else:
                print(f"{addr}: {mensaje}")
                for c in clientes:
                    if c != conn:
                        c.sendall(f"{addr}: {mensaje}".encode())

        except Exception as e:
            print(f"Error con {addr}: {e}")
            break

    clientes.remove(conn)
    conn.close()
    print(f"Cliente desconectado: {addr}")

def iniciar_servidor():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((HOST, PORT))
        s.listen()
        print(f"Servidor de chat en {HOST}:{PORT}")

        while True:
            conn, addr = s.accept()
            clientes.append(conn)
            threading.Thread(target=manejar_cliente, args=(conn, addr), daemon=True).start()

if __name__ == "__main__":
    iniciar_servidor()
