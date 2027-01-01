const readline = require('node:readline');
const fs = require('node:fs');
const path = require('node:path');
const { spawn } = require('node:child_process');

const find = (name) =>
  name.includes('/')
    ? name
    : process.env.PATH.split(':')
        .map((folder) => path.join(folder, name))
        .find((file) => {
          try {
            fs.accessSync(file, fs.constants.X_OK);
            return fs.statSync(file).isFile();
          } catch {
            return false;
          }
        });

const builtins = {
  exit: ([code]) => process.exit(Number(code ?? 0)),
  echo: (args) => args.join(' ') + '\n',
  pwd: () => process.cwd() + '\n',
  cd: ([to]) => {
    try {
      process.chdir(to.replace(/^~/, process.env.HOME));
      return '';
    } catch {
      return `cd: ${to}: No such file or directory\n`;
    }
  },
  type: ([name]) => {
    if (builtins[name]) return `${name} is a shell builtin\n`;
    const file = find(name);
    return file ? `${name} is ${file}\n` : `${name}: not found\n`;
  },
};

function split(line) {
  const words = [];
  const pattern = /\s*(>>|>|\||(?:'[^']*'|"(?:\\.|[^"\\])*"|\\.|[^\s'"\\|>])+)/gy;
  for (const [, word] of line.matchAll(pattern)) {
    if (['>', '>>', '|'].includes(word)) words.push({ operator: word });
    else
      words.push({
        text: word.replace(/'([^']*)'|"((?:\\.|[^"\\])*)"|\\(.)/g, (_, single, double, escaped) =>
          single ?? double?.replace(/\\(["\\])/g, '$1') ?? escaped),
      });
  }
  return words;
}

async function execute(line) {
  const commands = [[]];
  let target = 'inherit';
  const words = split(line);
  for (let i = 0; i < words.length; i++) {
    const { operator, text } = words[i];
    if (operator === '|') commands.push([]);
    else if (operator) target = fs.openSync(words[++i].text, operator === '>' ? 'w' : 'a');
    else commands.at(-1).push(text);
  }
  const [[name, ...args]] = commands;
  if (name === undefined) return;
  if (commands.length === 1 && builtins[name]) {
    fs.writeSync(target === 'inherit' ? 1 : target, builtins[name](args));
  } else {
    let previous;
    const ends = [];
    for (const [index, [program, ...rest]] of commands.entries()) {
      const file = find(program);
      if (!file) {
        process.stdout.write(`${program}: command not found\n`);
        break;
      }
      const last = index === commands.length - 1;
      const child = spawn(file, rest, { stdio: [previous ? 'pipe' : 'inherit', last ? target : 'pipe', 'inherit'] });
      if (previous) {
        const source = previous;
        child.stdin.on('error', () => source.destroy());
        source.pipe(child.stdin);
      }
      previous = child.stdout;
      ends.push(new Promise((done) => child.on('exit', done)));
    }
    await Promise.all(ends);
  }
  if (target !== 'inherit') fs.closeSync(target);
}

(async () => {
  process.stdout.write('$ ');
  for await (const line of readline.createInterface({ input: process.stdin })) {
    await execute(line);
    process.stdout.write('$ ');
  }
})();
