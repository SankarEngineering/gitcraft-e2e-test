package main

import (
	"bytes"
	"compress/zlib"
	"crypto/sha1"
	"encoding/hex"
	"fmt"
	"io"
	"os"
	"path/filepath"
	"sort"
	"strings"
	"time"
)

func must[T any](value T, err error) T {
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
	return value
}

func object(id string) string { return filepath.Join(".git/objects", id[:2], id[2:]) }

func write(kind string, content []byte) string {
	data := append([]byte(fmt.Sprintf("%s %d\x00", kind, len(content))), content...)
	id := fmt.Sprintf("%x", sha1.Sum(data))
	var packed bytes.Buffer
	writer := zlib.NewWriter(&packed)
	writer.Write(data)
	writer.Close()
	os.MkdirAll(filepath.Dir(object(id)), 0o755)
	must(0, os.WriteFile(object(id), packed.Bytes(), 0o644))
	return id
}

func read(id string) []byte {
	data := must(io.ReadAll(must(zlib.NewReader(bytes.NewReader(must(os.ReadFile(object(id))))))))
	_, content, _ := bytes.Cut(data, []byte{0})
	return content
}

func writeTree(folder string) string {
	type entry struct{ key, mode, name, id string }
	var entries []entry
	for _, file := range must(os.ReadDir(folder)) {
		path := filepath.Join(folder, file.Name())
		if file.Name() == ".git" {
			continue
		}
		if file.IsDir() {
			if id := writeTree(path); id != "" {
				entries = append(entries, entry{file.Name() + "/", "40000", file.Name(), id})
			}
		} else {
			entries = append(entries, entry{file.Name(), "100644", file.Name(), write("blob", must(os.ReadFile(path)))})
		}
	}
	if len(entries) == 0 {
		return ""
	}
	sort.Slice(entries, func(a, b int) bool { return entries[a].key < entries[b].key })
	var content bytes.Buffer
	for _, each := range entries {
		fmt.Fprintf(&content, "%s %s\x00", each.mode, each.name)
		content.Write(must(hex.DecodeString(each.id)))
	}
	return write("tree", content.Bytes())
}

func commitTree(tree, parent, message string) string {
	text := "tree " + tree + "\n"
	if parent != "" {
		text += "parent " + parent + "\n"
	}
	person := fmt.Sprintf("Ada <ada@example.test> %d +0000", time.Now().Unix())
	return write("commit", []byte(text+"author "+person+"\ncommitter "+person+"\n\n"+message+"\n"))
}

func main() {
	command, args := os.Args[1], os.Args[2:]
	switch command {
	case "init":
		os.MkdirAll(".git/objects", 0o755)
		os.MkdirAll(".git/refs", 0o755)
		must(0, os.WriteFile(".git/HEAD", []byte("ref: refs/heads/main\n"), 0o644))
	case "cat-file":
		os.Stdout.Write(read(args[1]))
	case "hash-object":
		fmt.Println(write("blob", must(os.ReadFile(args[1]))))
	case "ls-tree":
		for rest := read(args[1]); len(rest) > 0; {
			head, after, _ := bytes.Cut(rest, []byte{0})
			_, name, _ := strings.Cut(string(head), " ")
			fmt.Println(name)
			rest = after[20:]
		}
	case "write-tree":
		fmt.Println(writeTree("."))
	case "commit-tree":
		parent := ""
		if args[1] == "-p" {
			parent = args[2]
		}
		fmt.Println(commitTree(args[0], parent, args[len(args)-1]))
	case "commit":
		branch := filepath.Join(".git", strings.TrimSpace(string(must(os.ReadFile(".git/HEAD")))[5:]))
		parent, _ := os.ReadFile(branch)
		id := commitTree(writeTree("."), strings.TrimSpace(string(parent)), args[1])
		os.MkdirAll(filepath.Dir(branch), 0o755)
		must(0, os.WriteFile(branch, []byte(id+"\n"), 0o644))
		fmt.Println(id)
	}
}
