# Doc-Agent CLI

A simple AI-powered chat agent in your terminal with continuous conversation flow.

## Features

✅ **Continuous Chat Loop** - Keeps running until you press Ctrl+C twice
✅ **Command History** - Navigate previous messages with Up/Down arrows
✅ **Rustyline Integration** - Rich readline experience with editing
✅ **Graceful Exit** - Press Ctrl+C twice to exit, or Ctrl+D once
✅ **One-shot Mode** - Run a single query and exit

## Installation

```bash
cd local_agent
cargo build --release
```

## Usage

### Interactive Mode (Continuous Loop)

```bash
cargo run
```

This starts an interactive session that keeps running:

```
Doc-Agent Chat
Press Ctrl+C twice to exit

Type your message and press Enter. Press Ctrl+C twice to exit.

> Hello

You: Hello