import socket
import os
import threading

HOST = '172.41.147.128'
PORT = 5000
BUFFER_SIZE = 1024

def buscar_archivo(ruta_inicial: str, nombre_archivo: str):
    print(f"Buscando archivo dentro del servidor {nombre_archivo}...")
    ruta_inicial = ruta_inicial.removesuffix("archivo_servidor.py")
    for raiz, directorios, archivos in os.walk(ruta_inicial):
        if nombre_archivo in archivos:
            ruta_completa = os.path.join(raiz, nombre_archivo)
            return ruta_completa, os.path.getsize(ruta_completa)
    return None, None

def manejar_cliente(conn, addr):
    print(f"[NUEVA CONEXIÓN] {addr}")
    with conn:
        try:
            filename = conn.recv(BUFFER_SIZE).decode().strip()
            filepath, size = buscar_archivo(__file__, filename)

            if filepath:
                conn.send(f"OK:{size}".encode())

                with open(filepath, "rb") as file:
                    while True:
                        chunk = file.read(BUFFER_SIZE)
                        if not chunk:
                            break
                        conn.sendall(chunk)

                print(f"[{addr}] Archivo '{filename}' enviado correctamente.")
            else:
                conn.send("ERROR: Archivo no encontrado".encode())
                print(f"[{addr}] Archivo '{filename}' no encontrado.")
        except Exception as e:
            print(f"[ERROR] con {addr}: {e}")
    print(f"[DESCONECTADO] {addr}")

def iniciar_servidor():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.bind((HOST, PORT))
        server.listen()
        print(f"[ESCUCHANDO] Servidor en {HOST}:{PORT}")

        while True:
            conn, addr = server.accept()
            # Crear un hilo para manejar al cliente
            hilo = threading.Thread(target=manejar_cliente, args=(conn, addr))
            hilo.start()
            print(f"[CONEXIONES ACTIVAS] {threading.active_count() - 1}")

if __name__ == "__main__":
    print("[INICIANDO] Servidor de archivos con hilos...")
    iniciar_servidor()
