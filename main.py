"""A server that passes every stage. Used only to check the tests. Spoilers ahead."""

import json
import os
import socketserver
import threading
import time

DATA = "dump.json"
lock = threading.Lock()
store = {}


def bulk(text):
    return b"$-1\r\n" if text is None else b"$%d\r\n%s\r\n" % (len(text), text.encode())


def execute(name, args):
    if name == "PING":
        return b"+PING\r\n"
    if name == "ECHO":
        return bulk(args[0])
    with lock:
        if name == "SET":
            expires = time.time() + int(args[3]) / 1000 if len(args) > 2 else None
            store[args[0]] = [args[1], expires]
            with open(DATA, "w") as file:
                json.dump(store, file)
            return b"+OK\r\n"
        if name == "GET":
            value, expires = store.get(args[0], (None, None))
            return bulk(None if expires and expires < time.time() else value)
    return b"-ERR unknown command\r\n"


class Handler(socketserver.StreamRequestHandler):
    def handle(self):
        while header := self.rfile.readline():
            words = []
            for _ in range(int(header[1:])):
                length = int(self.rfile.readline()[1:])
                words.append(self.rfile.read(length + 2)[:-2].decode())
            self.wfile.write(execute(words[0].upper(), words[1:]))


class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


if __name__ == "__main__":
    if os.path.exists(DATA):
        with open(DATA) as file:
            store.update(json.load(file))
    Server(("127.0.0.1", 6379), Handler).serve_forever()
