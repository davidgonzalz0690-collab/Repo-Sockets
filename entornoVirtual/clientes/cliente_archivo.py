import socket

HOST = '172.41.147.128'
PORT = 5000
BUFFER_SIZE = 1024

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.connect((HOST, PORT))
    filename = input("Escribe el nombre del archivo que deseas descargar del servidor: ")
    s.send(filename.encode())

    # Recibir respuesta del servidor
    response = s.recv(BUFFER_SIZE).decode()
    print(response)

    if response.startswith("OK:"):
        filesize = int(response.split(":")[1])
        bytes_recibidos = 0

        with open("recibido_" + filename, "wb") as f:
            while bytes_recibidos < filesize:
                data = s.recv(BUFFER_SIZE)
                if not data:
                    break
                f.write(data)
                bytes_recibidos += len(data)

        print(f"Archivo recibido y guardado como recibido_{filename}")
    else:
        print("El archivo no existe en el servidor.")
