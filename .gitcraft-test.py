"""Tests a Redis server one stage at a time.

Run from the folder that contains run.sh:
    python3 test.py            every stage in order, stopping at the first failure
    python3 test.py ping       one stage
"""

import contextlib
import os
import random
import signal
import socket
import string
import subprocess
import sys
import time

# The port is always 6379 for learners. Only selfcheck.py changes it.
ADDRESS = ("127.0.0.1", int(os.environ.get("GITCRAFT_PORT", 6379)))
START_SECONDS = 10
REPLY_SECONDS = 2
STOP_SECONDS = 5


class Failure(Exception):
    pass


# Talking to the server


def command(*words):
    parts = [b"*%d\r\n" % len(words)]
    for word in words:
        data = word.encode()
        parts.append(b"$%d\r\n%s\r\n" % (len(data), data))
    return b"".join(parts)


def bulk(text):
    return b"$%d\r\n%s\r\n" % (len(text.encode()), text.encode())


OK = b"+OK\r\n"
PONG = b"+PONG\r\n"
MISSING = b"$-1\r\n"


def connect():
    try:
        return socket.create_connection(ADDRESS, timeout=REPLY_SECONDS)
    except OSError as error:
        raise Failure(f"Could not connect to port {ADDRESS[1]}: {error}")


def expect(connection, sent, expected):
    """Reads one reply, or several in a row, and compares the exact bytes."""
    received = b""
    problem = ""
    try:
        while len(received) < len(expected):
            chunk = connection.recv(4096)
            if not chunk:
                problem = " and then the connection closed"
                break
            received += chunk
        else:
            # Anything sent beyond the expected reply would corrupt the next one.
            connection.settimeout(0.05)
            with contextlib.suppress(socket.timeout):
                received += connection.recv(4096)
            connection.settimeout(REPLY_SECONDS)
    except socket.timeout:
        problem = f" within {REPLY_SECONDS} seconds"
    except OSError as error:
        problem = f" and then the connection failed: {error}"
    if received != expected:
        raise Failure(f"Sent      {sent!r}\nExpected  {expected!r}\nReceived  {received!r}{problem}")


def send(connection, data):
    try:
        connection.sendall(data)
    except OSError as error:
        raise Failure(f"Could not send {data!r}: {error}")


def ask(words, expected):
    """One command on its own connection, since reusing one is a later stage."""
    with connect() as connection:
        send(connection, command(*words))
        expect(connection, command(*words), expected)


def word(length=10):
    return "".join(random.choices(string.ascii_lowercase, k=length))


# Running the server


def port_in_use():
    with socket.socket() as probe:
        return probe.connect_ex(ADDRESS) == 0


@contextlib.contextmanager
def server():
    if not os.path.isfile("run.sh"):
        raise Failure("There is no run.sh here. The tests use it to start your server.")
    if not os.access("run.sh", os.X_OK):
        raise Failure("run.sh is not executable. Run: git update-index --chmod=+x run.sh")
    # Otherwise a real Redis on this computer could pass the tests instead.
    if port_in_use():
        raise Failure(f"Port {ADDRESS[1]} is already in use. Stop whatever is using it first.")
    process = subprocess.Popen(["./run.sh"], start_new_session=True)
    try:
        deadline = time.monotonic() + START_SECONDS
        while not port_in_use():
            if process.poll() is not None:
                raise Failure(f"run.sh stopped early, with exit code {process.returncode}.")
            if time.monotonic() > deadline:
                raise Failure(f"Nothing listened on port {ADDRESS[1]} within {START_SECONDS} seconds.")
            time.sleep(0.05)
        yield
    finally:
        stop(process)


def stop(process):
    """Asks politely first, so that the server can save its data."""
    for sign, seconds in ((signal.SIGTERM, STOP_SECONDS), (signal.SIGKILL, 1)):
        # run.sh may have started the server as a child, so signal the whole group.
        with contextlib.suppress(ProcessLookupError, PermissionError):
            os.killpg(process.pid, sign)
        deadline = time.monotonic() + seconds
        while time.monotonic() < deadline:
            if process.poll() is not None and not port_in_use():
                return
            time.sleep(0.02)


# Stages, in order


def ping():
    with server():
        ask(["PING"], PONG)


def echo():
    with server():
        for length in (3, 12, 40):
            text = word(length)
            ask(["ECHO", text], bulk(text))


def get():
    with server():
        ask(["GET", word()], MISSING)


def set_():
    with server():
        pairs = [(word(), word(length)) for length in (5, 25)]
        for key, value in pairs:
            ask(["SET", key, value], OK)
        for key, value in pairs:
            ask(["GET", key], bulk(value))
        key = pairs[0][0]
        value = word()
        ask(["SET", key, value], OK)
        ask(["GET", key], bulk(value))


def expiry():
    with server():
        lasting, short, value = word(), word(), word()
        ask(["SET", lasting, value], OK)
        ask(["SET", short, value, "PX", "500"], OK)
        ask(["GET", short], bulk(value))
        time.sleep(0.7)
        ask(["GET", short], MISSING)
        ask(["GET", lasting], bulk(value))


def multiple_commands():
    with server():
        key, value, text = word(), word(), word()
        together = (
            command("PING")
            + command("SET", key, value)
            + command("GET", key)
            + command("ECHO", text)
        )
        with connect() as connection:
            send(connection, together)
            expect(connection, together, PONG + OK + bulk(value) + bulk(text))

        # All stay connected, and the last to arrive speaks first.
        clients = [connect() for _ in range(3)]
        try:
            for _ in range(2):
                for client in reversed(clients):
                    text = word()
                    send(client, command("ECHO", text))
                    expect(client, command("ECHO", text), bulk(text))
        finally:
            for client in clients:
                client.close()


def persistence():
    pairs = [(word(), word()) for _ in range(2)]
    with server():
        for key, value in pairs:
            ask(["SET", key, value], OK)
    with server():
        for key, value in pairs:
            ask(["GET", key], bulk(value))


STAGES = {
    "ping": ping,
    "echo": echo,
    "get": get,
    "set": set_,
    "expiry": expiry,
    "multiple-commands": multiple_commands,
    "persistence": persistence,
}


def main(names):
    unknown = [name for name in names if name not in STAGES]
    if unknown:
        print(f"Unknown stage: {unknown[0]}. Choose from: {', '.join(STAGES)}")
        return 2
    for name in names or STAGES:
        try:
            STAGES[name]()
        except Failure as failure:
            print(f"FAILED  {name}\n{failure}", flush=True)
            return 1
        print(f"passed  {name}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
