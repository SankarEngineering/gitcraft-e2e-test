# Build Your Own Git

Build the core of Git: store files, folders and commits in the same format, so that real Git can read them.

## Get going

You need Go 1.21 or newer, and Python 3 to run the tests. Your program is `main.go`.

Your program gets a command and its arguments, like Git does, and works in the current folder. Try it in an empty folder outside this repository, so that it never touches this repository's own `.git`:

```sh
program="$PWD/run.sh"
mkdir -p /tmp/try && cd /tmp/try
"$program" init
```

You are writing the real format, so you can check your work with Git itself, for example with `git cat-file -p <id>`. Do not run Git from your program, though. The [Git Internals](https://git-scm.com/book/en/v2/Git-Internals-Git-Objects) chapter explains the format.

## Stages

1. **[Create a repository](https://github.com/SankarEngineering/gitcraft/blob/main/challenges/git/stages/init.md).** Create the .git folder with what every repository needs.
2. **[Read a file object](https://github.com/SankarEngineering/gitcraft/blob/main/challenges/git/stages/cat-file.md).** Print a stored file with cat-file -p, from its ID.
3. **[Store a file object](https://github.com/SankarEngineering/gitcraft/blob/main/challenges/git/stages/hash-object.md).** Store a file with hash-object -w, and print its ID.
4. **[Read a folder](https://github.com/SankarEngineering/gitcraft/blob/main/challenges/git/stages/ls-tree.md).** List the names in a stored folder with ls-tree --name-only.
5. **[Store a folder](https://github.com/SankarEngineering/gitcraft/blob/main/challenges/git/stages/write-tree.md).** Store the current folder and everything in it, and print its ID.
6. **[Create a commit object](https://github.com/SankarEngineering/gitcraft/blob/main/challenges/git/stages/commit-tree.md).** Store a commit with a folder, a parent and a message.
7. **[Commit to a branch](https://github.com/SankarEngineering/gitcraft/blob/main/challenges/git/stages/commit.md).** Put the pieces together: store the folder, commit it, and move the branch.

## Testing

Test on your own computer with:

```sh
./test.sh         # every stage in order
./test.sh init    # one stage
```

Each push to `main` tests your program on GitHub Actions, one stage after another, and stops at the first one that fails. So a run stays red until every stage passes. That is normal, and GitHub may email you about it. You can turn those emails off in your GitHub notification settings.

When a stage passes for the first time, GitHub Actions records it on a branch called `gitcraft-progress`. You never need to touch that branch.

Keep two things in place: `run.sh`, which the tests use to start your program, and `.github/workflows/gitcraft.yml`, which runs them.
