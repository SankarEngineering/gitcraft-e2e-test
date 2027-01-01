# Build Your Own Redis

Build a key-value server that speaks the Redis protocol, from a single PING to data that survives a restart.

## Get going

You need Python 3 and nothing else. Your server is `main.py`, and it must listen on port 6379.

```sh
./run.sh
```

In another terminal, send it a command:

```sh
printf '*1\r\n$4\r\nPING\r\n' | nc 127.0.0.1 6379
```

That is how Redis clients write `PING`. The [protocol reference](https://redis.io/docs/latest/develop/reference/protocol-spec/) explains the format.

## Stages

1. **Respond to PING.** Listen on port 6379 and answer PING with the simple string PONG.
2. **Respond to ECHO.** Parse a RESP array and return the argument of ECHO as a bulk string.
3. **Implement GET.** Answer GET for a key that does not exist with a null bulk string.
4. **Implement SET.** Store a value with SET, reply OK, and return it from GET.
5. **Implement expiry.** Support SET with PX so that a key disappears after the given number of milliseconds.
6. **Implement multiple commands.** Handle several commands on one connection, including commands sent together, and several clients at once.
7. **Implement persistence.** Keep stored keys when the server is stopped with SIGTERM and started again. The on-disk format is up to you.

## Testing

Test on your own computer with:

```sh
./test.sh          # every stage in order
./test.sh ping     # one stage
```

It starts your server itself, so stop any copy that is already running.

Each push to `main` tests your server on GitHub Actions, one stage after another, and stops at the first one that fails. So a run stays red until every stage passes. That is normal, and GitHub may email you about it. You can turn those emails off in your GitHub notification settings.

Keep two things in place: `run.sh`, which the tests use to start your server, and `.github/workflows/gitcraft.yml`, which runs them.
