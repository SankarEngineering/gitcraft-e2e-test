import socket


def main():
    server = socket.create_server(("127.0.0.1", 6379))
    while True:
        connection, _ = server.accept()
        # Stage 1 starts here: read the command, then reply to PING with +PONG\r\n
        connection.close()


if __name__ == "__main__":
    main()
