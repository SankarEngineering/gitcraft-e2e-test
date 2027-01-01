# Build Your Own Shell

Build a command line that runs programs, understands quotes and connects programs with pipes.

## Get going

You need Node.js 20 or newer, and Python 3 to run the tests. Your program is `main.js`.

Your shell reads commands from standard input and prints to standard output. Start it:

```sh
./run.sh
```

It should show a prompt and wait for a command. The tests type one command at a time and wait for the next prompt, so print the prompt even when the input is not a terminal.

Do not hand commands to `sh` or another shell. Splitting them up and starting programs yourself is the whole point.

## Stages

1. **[Show a prompt](https://github.com/SankarEngineering/gitcraft/blob/main/challenges/shell/stages/prompt.md).** Print a prompt, read a command, say that it was not found, and repeat.
2. **[Implement exit](https://github.com/SankarEngineering/gitcraft/blob/main/challenges/shell/stages/exit.md).** Leave the shell with exit, with an exit code, or at the end of the input.
3. **[Implement echo](https://github.com/SankarEngineering/gitcraft/blob/main/challenges/shell/stages/echo.md).** Print the words that follow echo.
4. **[Implement type](https://github.com/SankarEngineering/gitcraft/blob/main/challenges/shell/stages/type.md).** Say whether a command is built in, a program in one of the PATH folders, or neither.
5. **[Run programs](https://github.com/SankarEngineering/gitcraft/blob/main/challenges/shell/stages/programs.md).** Find a program through PATH, run it with its arguments, and wait for it.
6. **[Change directories](https://github.com/SankarEngineering/gitcraft/blob/main/challenges/shell/stages/directories.md).** Implement pwd and cd, with absolute paths, relative paths and ~.
7. **[Understand quotes](https://github.com/SankarEngineering/gitcraft/blob/main/challenges/shell/stages/quotes.md).** Keep spaces and special characters that are inside quotes or follow a backslash.
8. **[Redirect output](https://github.com/SankarEngineering/gitcraft/blob/main/challenges/shell/stages/redirects.md).** Write output to a file with >, and add to one with >>.
9. **[Connect programs](https://github.com/SankarEngineering/gitcraft/blob/main/challenges/shell/stages/pipelines.md).** Send the output of one program into the next with |, for any number of programs.

## Testing

Test on your own computer with:

```sh
./test.sh           # every stage in order
./test.sh prompt    # one stage
```

Each push to `main` tests your program on GitHub Actions, one stage after another, and stops at the first one that fails. So a run stays red until every stage passes. That is normal, and GitHub may email you about it. You can turn those emails off in your GitHub notification settings.

When a stage passes for the first time, GitHub Actions records it on a branch called `gitcraft-progress`. You never need to touch that branch.

Keep two things in place: `run.sh`, which the tests use to start your program, and `.github/workflows/gitcraft.yml`, which runs them.
