# Rust Quick Start for CLI Agent Development

## Table of Contents
1. [Rust Basics](#rust-basics)
2. [Ownership & Borrowing](#ownership--borrowing)
3. [Error Handling](#error-handling)
4. [Async/Await](#asyncawait)
5. [Modules & Project Structure](#modules--project-structure)
6. [Key Crates for Our Project](#key-crates-for-our-project)
7. [Practical Examples](#practical-examples)

---

## Rust Basics

### Variables & Types

```rust
// Immutable by default
let x = 5;

// Mutable variable
let mut y = 10;
y = 20;

// Type annotations
let z: i32 = 42;
let name: String = String::from("Alice");

// Type inference works well
let count = 42; // i32 inferred
let message = "Hello"; // &str inferred
```

### Common Types

```rust
// Integers
let a: i32 = -42;
let b: u32 = 42;
let c: usize = 100; // pointer-sized unsigned int

// Floats
let x: f64 = 3.14;

// Booleans
let is_active: bool = true;

// Strings (two main types)
let s1: &str = "string slice"; // immutable, fixed size
let s2: String = String::from("owned string"); // heap-allocated, growable

// Arrays (fixed size)
let arr: [i32; 3] = [1, 2, 3];

// Vectors (dynamic size)
let mut vec: Vec<i32> = vec![1, 2, 3];
vec.push(4);

// Tuples
let tuple: (i32, &str, bool) = (42, "hello", true);
let (x, y, z) = tuple; // destructuring
```

### Functions

```rust
// Basic function
fn add(a: i32, b: i32) -> i32 {
    a + b // no semicolon = return value
}

// Function with explicit return
fn subtract(a: i32, b: i32) -> i32 {
    return a - b;
}

// Function with no return value (returns unit type `()`)
fn print_message(msg: &str) {
    println!("{}", msg);
}
```

### Control Flow

```rust
// If expressions
let number = 6;
if number % 2 == 0 {
    println!("even");
} else {
    println!("odd");
}

// If as expression
let result = if number > 5 { "big" } else { "small" };

// Loop
let mut counter = 0;
loop {
    counter += 1;
    if counter == 10 {
        break;
    }
}

// While
while counter > 0 {
    counter -= 1;
}

// For
for i in 0..5 {
    println!("{}", i);
}

// Iterate over vector
let numbers = vec![1, 2, 3];
for num in numbers.iter() {
    println!("{}", num);
}
```

### Structs & Enums

```rust
// Struct definition
struct User {
    username: String,
    email: String,
    active: bool,
}

// Creating instance
let user = User {
    username: String::from("alice"),
    email: String::from("alice@example.com"),
    active: true,
};

// Accessing fields
println!("{}", user.username);

// Struct with methods
impl User {
    // Associated function (like static method)
    fn new(username: String, email: String) -> Self {
        User {
            username,
            email,
            active: true,
        }
    }

    // Method (takes &self)
    fn is_active(&self) -> bool {
        self.active
    }

    // Mutable method
    fn deactivate(&mut self) {
        self.active = false;
    }
}

// Using methods
let mut user = User::new(
    String::from("alice"),
    String::from("alice@example.com")
);
println!("{}", user.is_active());
user.deactivate();

// Enums
enum Status {
    Active,
    Inactive,
    Pending,
}

// Enums with data
enum Message {
    Text(String),
    Error { code: i32, message: String },
    Success,
}

// Pattern matching
let msg = Message::Text(String::from("Hello"));
match msg {
    Message::Text(s) => println!("Text: {}", s),
    Message::Error { code, message } => {
        println!("Error {}: {}", code, message)
    }
    Message::Success => println!("Success!"),
}
```

---

## Ownership & Borrowing

### Core Concepts

Rust's ownership system ensures memory safety without garbage collection.

**Three Rules:**
1. Each value has a single owner
2. When the owner goes out of scope, the value is dropped
3. You can have either one mutable reference OR multiple immutable references

### Ownership

```rust
// Ownership transfer (move)
let s1 = String::from("hello");
let s2 = s1; // s1 is no longer valid
// println!("{}", s1); // ERROR: s1 moved to s2

// Clone to copy heap data
let s3 = String::from("hello");
let s4 = s3.clone();
println!("{} {}", s3, s4); // Both valid

// Copy trait for stack data
let x = 5;
let y = x; // x is still valid (i32 implements Copy)
println!("{} {}", x, y);
```

### Borrowing

```rust
// Immutable borrow (&T)
fn calculate_length(s: &String) -> usize {
    s.len()
} // s goes out of scope but doesn't drop the value

let s1 = String::from("hello");
let len = calculate_length(&s1);
println!("{} has length {}", s1, len); // s1 still valid

// Mutable borrow (&mut T)
fn append_world(s: &mut String) {
    s.push_str(" world");
}

let mut s = String::from("hello");
append_world(&mut s);
println!("{}", s); // "hello world"

// Multiple immutable borrows OK
let r1 = &s;
let r2 = &s;
println!("{} and {}", r1, r2);

// Cannot have mutable borrow while immutable exists
let r1 = &s;
// let r2 = &mut s; // ERROR
println!("{}", r1);

// Can have mutable borrow after immutable borrows are done
let r3 = &mut s;
r3.push_str("!");
```

### String Types

```rust
// &str - string slice (immutable reference)
let slice: &str = "hello"; // lives in binary
let slice2: &str = &String::from("world")[..]; // slice of String

// String - owned, heap-allocated
let mut owned = String::from("hello");
owned.push_str(" world");

// Converting between them
let s: String = slice.to_string();
let slice3: &str = &s;
let slice4: &str = s.as_str();
```

---

## Error Handling

### Result Type

```rust
// Result<T, E> enum
enum Result<T, E> {
    Ok(T),
    Err(E),
}

// Function that returns Result
fn divide(a: f64, b: f64) -> Result<f64, String> {
    if b == 0.0 {
        Err(String::from("Division by zero"))
    } else {
        Ok(a / b)
    }
}

// Pattern matching
match divide(10.0, 2.0) {
    Ok(result) => println!("Result: {}", result),
    Err(e) => println!("Error: {}", e),
}

// Using ? operator (propagates errors)
fn calculate(a: f64, b: f64, c: f64) -> Result<f64, String> {
    let x = divide(a, b)?; // returns early if Err
    let y = divide(x, c)?;
    Ok(y)
}

// unwrap (panics on error - use sparingly)
let result = divide(10.0, 2.0).unwrap();

// unwrap_or (provides default on error)
let result = divide(10.0, 0.0).unwrap_or(0.0);

// expect (panics with custom message)
let result = divide(10.0, 2.0).expect("Division failed");
```

### Using anyhow for Error Handling

```rust
use anyhow::{Result, Context, bail};

// Simple error handling
fn read_config() -> Result<String> {
    let content = std::fs::read_to_string("config.toml")
        .context("Failed to read config file")?;
    Ok(content)
}

// Early return on error condition
fn validate_input(value: i32) -> Result<()> {
    if value < 0 {
        bail!("Value must be non-negative");
    }
    Ok(())
}

// Using in main
fn main() -> Result<()> {
    let config = read_config()?;
    validate_input(42)?;
    Ok(())
}
```

---

## Async/Await

### Basic Async

```rust
use tokio;

// Async function
async fn fetch_data() -> String {
    // Simulate async work
    tokio::time::sleep(tokio::time::Duration::from_secs(1)).await;
    String::from("data")
}

// Main async function
#[tokio::main]
async fn main() {
    let data = fetch_data().await;
    println!("{}", data);
}
```

### Async Patterns

```rust
use tokio;

// Multiple concurrent tasks
async fn fetch_multiple() {
    let task1 = tokio::spawn(async {
        fetch_data().await
    });

    let task2 = tokio::spawn(async {
        fetch_data().await
    });

    let (result1, result2) = tokio::join!(task1, task2);
}

// Async with Result
async fn fetch_with_error() -> Result<String, reqwest::Error> {
    let response = reqwest::get("https://api.example.com/data")
        .await?
        .text()
        .await?;
    Ok(response)
}

// Using ? with async
async fn process_data() -> anyhow::Result<()> {
    let data = fetch_with_error().await?;
    println!("{}", data);
    Ok(())
}
```

### Streams (for streaming responses)

```rust
use tokio_stream::StreamExt;

async fn process_stream() {
    let mut stream = some_async_stream();

    while let Some(item) = stream.next().await {
        println!("Received: {:?}", item);
    }
}
```

---

## Modules & Project Structure

### Module System

```rust
// src/main.rs
mod cli; // declares cli module (looks for cli.rs or cli/mod.rs)
mod agent;

use cli::commands::Command; // importing specific item
use agent::*; // import all (use sparingly)

fn main() {
    // ...
}

// src/cli.rs or src/cli/mod.rs
pub mod commands; // sub-module
pub mod parser;

pub struct Cli {
    // ...
}

// src/cli/commands.rs
pub enum Command {
    Chat,
    Ask(String),
}

impl Command {
    pub fn execute(&self) {
        // ...
    }
}
```

### Re-exports

```rust
// src/cli/mod.rs
mod commands;
mod parser;

// Re-export for cleaner imports
pub use commands::Command;
pub use parser::Parser;

// Now users can do: use crate::cli::Command;
// Instead of: use crate::cli::commands::Command;
```

---

## Key Crates for Our Project

### 1. Clap (CLI Parsing)

```rust
use clap::{Parser, Subcommand};

#[derive(Parser)]
#[command(name = "doc-agent")]
#[command(about = "AI-powered CLI assistant", long_about = None)]
struct Cli {
    #[command(subcommand)]
    command: Commands,
}

#[derive(Subcommand)]
enum Commands {
    /// Start interactive chat session
    Chat {
        #[arg(short, long)]
        session: Option<String>,
    },
    /// Ask a one-shot question
    Ask {
        query: String,
    },
}

fn main() {
    let cli = Cli::parse();

    match cli.command {
        Commands::Chat { session } => {
            println!("Starting chat with session: {:?}", session);
        }
        Commands::Ask { query } => {
            println!("Query: {}", query);
        }
    }
}
```

### 2. Crossterm (Terminal UI)

```rust
use crossterm::{
    event::{self, Event, KeyCode},
    execute,
    terminal::{self, Clear, ClearType},
    cursor,
    style::{Color, Print, SetForegroundColor},
};
use std::io::{stdout, Write};

fn interactive_mode() -> anyhow::Result<()> {
    // Enable raw mode
    terminal::enable_raw_mode()?;

    let mut stdout = stdout();

    // Clear screen
    execute!(stdout, Clear(ClearType::All), cursor::MoveTo(0, 0))?;

    loop {
        // Read keyboard events
        if let Event::Key(key_event) = event::read()? {
            match key_event.code {
                KeyCode::Char('q') => break,
                KeyCode::Char(c) => {
                    execute!(
                        stdout,
                        SetForegroundColor(Color::Green),
                        Print(c)
                    )?;
                }
                KeyCode::Enter => {
                    execute!(stdout, Print("\r\n"))?;
                }
                _ => {}
            }
        }
        stdout.flush()?;
    }

    // Disable raw mode
    terminal::disable_raw_mode()?;
    Ok(())
}
```

### 3. Tokio (Async Runtime)

```rust
use tokio;

#[tokio::main]
async fn main() -> anyhow::Result<()> {
    // Spawn concurrent tasks
    let handle1 = tokio::spawn(async {
        // async work
    });

    let handle2 = tokio::spawn(async {
        // async work
    });

    // Wait for both
    let (result1, result2) = tokio::join!(handle1, handle2);

    Ok(())
}
```

### 4. Serde (Serialization)

```rust
use serde::{Serialize, Deserialize};

#[derive(Serialize, Deserialize, Debug)]
struct Message {
    role: String,
    content: String,
}

#[derive(Serialize, Deserialize, Debug)]
struct Session {
    id: String,
    messages: Vec<Message>,
}

// Serialize to JSON
let session = Session {
    id: String::from("abc123"),
    messages: vec![
        Message {
            role: String::from("user"),
            content: String::from("Hello"),
        }
    ],
};

let json = serde_json::to_string(&session)?;
println!("{}", json);

// Deserialize from JSON
let session2: Session = serde_json::from_str(&json)?;
println!("{:?}", session2);
```

### 5. Reqwest (HTTP Client)

```rust
use reqwest;
use serde_json::json;

#[tokio::main]
async fn main() -> anyhow::Result<()> {
    let client = reqwest::Client::new();

    // GET request
    let response = client
        .get("https://api.example.com/data")
        .header("Authorization", "Bearer token")
        .send()
        .await?;

    let body = response.text().await?;
    println!("{}", body);

    // POST request with JSON
    let payload = json!({
        "message": "Hello",
        "user": "alice"
    });

    let response = client
        .post("https://api.example.com/chat")
        .json(&payload)
        .send()
        .await?;

    // Streaming response
    let mut stream = response.bytes_stream();
    while let Some(chunk) = stream.next().await {
        let chunk = chunk?;
        // Process chunk
    }

    Ok(())
}
```

---

## Practical Examples

### Example 1: Simple Command Handler

```rust
use clap::{Parser, Subcommand};
use anyhow::Result;

#[derive(Parser)]
struct Cli {
    #[command(subcommand)]
    command: Commands,
}

#[derive(Subcommand)]
enum Commands {
    Chat,
    Ask { query: String },
}

struct Agent {
    api_key: String,
}

impl Agent {
    fn new(api_key: String) -> Self {
        Self { api_key }
    }

    async fn ask(&self, query: &str) -> Result<String> {
        // Simulate API call
        Ok(format!("Response to: {}", query))
    }
}

#[tokio::main]
async fn main() -> Result<()> {
    let cli = Cli::parse();
    let agent = Agent::new(String::from("test-key"));

    match cli.command {
        Commands::Chat => {
            println!("Starting chat mode...");
            // Start interactive mode
        }
        Commands::Ask { query } => {
            let response = agent.ask(&query).await?;
            println!("{}", response);
        }
    }

    Ok(())
}
```

### Example 2: Terminal Input Handler

```rust
use crossterm::{
    event::{self, Event, KeyCode, KeyModifiers},
    terminal::{self, Clear, ClearType},
    cursor,
    execute,
};
use std::io::{stdout, Write};
use anyhow::Result;

struct InputHandler {
    buffer: String,
    cursor_pos: usize,
}

impl InputHandler {
    fn new() -> Self {
        Self {
            buffer: String::new(),
            cursor_pos: 0,
        }
    }

    fn handle_key(&mut self, code: KeyCode, modifiers: KeyModifiers) -> Option<String> {
        match code {
            KeyCode::Char(c) => {
                if modifiers.contains(KeyModifiers::CONTROL) && c == 'c' {
                    return Some(String::from("EXIT"));
                }
                self.buffer.insert(self.cursor_pos, c);
                self.cursor_pos += 1;
                None
            }
            KeyCode::Enter => {
                let result = self.buffer.clone();
                self.buffer.clear();
                self.cursor_pos = 0;
                Some(result)
            }
            KeyCode::Backspace => {
                if self.cursor_pos > 0 {
                    self.buffer.remove(self.cursor_pos - 1);
                    self.cursor_pos -= 1;
                }
                None
            }
            _ => None,
        }
    }

    fn display(&self) -> String {
        format!("> {}", self.buffer)
    }
}

fn interactive_loop() -> Result<()> {
    terminal::enable_raw_mode()?;
    let mut stdout = stdout();
    let mut handler = InputHandler::new();

    execute!(stdout, Clear(ClearType::All), cursor::MoveTo(0, 0))?;

    loop {
        execute!(
            stdout,
            cursor::MoveTo(0, 0),
            Clear(ClearType::CurrentLine),
            crossterm::style::Print(handler.display())
        )?;
        stdout.flush()?;

        if let Event::Key(key_event) = event::read()? {
            if let Some(result) = handler.handle_key(key_event.code, key_event.modifiers) {
                if result == "EXIT" {
                    break;
                }
                println!("\nYou entered: {}", result);
            }
        }
    }

    terminal::disable_raw_mode()?;
    Ok(())
}
```

### Example 3: Session Manager

```rust
use serde::{Serialize, Deserialize};
use std::fs;
use std::path::PathBuf;
use anyhow::Result;

#[derive(Serialize, Deserialize, Clone)]
struct Message {
    role: String,
    content: String,
}

#[derive(Serialize, Deserialize)]
struct Session {
    id: String,
    messages: Vec<Message>,
}

struct SessionManager {
    session_dir: PathBuf,
}

impl SessionManager {
    fn new(session_dir: PathBuf) -> Self {
        Self { session_dir }
    }

    fn save(&self, session: &Session) -> Result<()> {
        fs::create_dir_all(&self.session_dir)?;
        let path = self.session_dir.join(format!("{}.json", session.id));
        let json = serde_json::to_string_pretty(session)?;
        fs::write(path, json)?;
        Ok(())
    }

    fn load(&self, id: &str) -> Result<Session> {
        let path = self.session_dir.join(format!("{}.json", id));
        let json = fs::read_to_string(path)?;
        let session = serde_json::from_str(&json)?;
        Ok(session)
    }

    fn list(&self) -> Result<Vec<String>> {
        let mut sessions = Vec::new();
        for entry in fs::read_dir(&self.session_dir)? {
            let entry = entry?;
            if let Some(name) = entry.file_name().to_str() {
                if name.ends_with(".json") {
                    sessions.push(name.trim_end_matches(".json").to_string());
                }
            }
        }
        Ok(sessions)
    }
}
```

### Example 4: API Client with Streaming

```rust
use reqwest;
use serde_json::json;
use tokio_stream::StreamExt;
use anyhow::Result;

struct ApiClient {
    client: reqwest::Client,
    api_key: String,
    base_url: String,
}

impl ApiClient {
    fn new(api_key: String) -> Self {
        Self {
            client: reqwest::Client::new(),
            api_key,
            base_url: String::from("https://api.anthropic.com"),
        }
    }

    async fn chat(&self, message: &str) -> Result<String> {
        let payload = json!({
            "model": "claude-sonnet-4.5",
            "messages": [{
                "role": "user",
                "content": message
            }],
            "max_tokens": 1024
        });

        let response = self.client
            .post(format!("{}/v1/messages", self.base_url))
            .header("x-api-key", &self.api_key)
            .header("anthropic-version", "2023-06-01")
            .json(&payload)
            .send()
            .await?;

        let body: serde_json::Value = response.json().await?;
        let content = body["content"][0]["text"]
            .as_str()
            .unwrap_or("")
            .to_string();

        Ok(content)
    }

    async fn chat_stream<F>(&self, message: &str, mut callback: F) -> Result<()>
    where
        F: FnMut(&str),
    {
        let payload = json!({
            "model": "claude-sonnet-4.5",
            "messages": [{
                "role": "user",
                "content": message
            }],
            "max_tokens": 1024,
            "stream": true
        });

        let response = self.client
            .post(format!("{}/v1/messages", self.base_url))
            .header("x-api-key", &self.api_key)
            .header("anthropic-version", "2023-06-01")
            .json(&payload)
            .send()
            .await?;

        let mut stream = response.bytes_stream();

        while let Some(chunk) = stream.next().await {
            let chunk = chunk?;
            let text = String::from_utf8_lossy(&chunk);
            callback(&text);
        }

        Ok(())
    }
}
```

---

## Common Patterns & Tips

### 1. Builder Pattern

```rust
struct Config {
    api_key: String,
    model: String,
    temperature: f32,
}

struct ConfigBuilder {
    api_key: Option<String>,
    model: String,
    temperature: f32,
}

impl ConfigBuilder {
    fn new() -> Self {
        Self {
            api_key: None,
            model: String::from("claude-sonnet-4.5"),
            temperature: 0.7,
        }
    }

    fn api_key(mut self, key: String) -> Self {
        self.api_key = Some(key);
        self
    }

    fn model(mut self, model: String) -> Self {
        self.model = model;
        self
    }

    fn temperature(mut self, temp: f32) -> Self {
        self.temperature = temp;
        self
    }

    fn build(self) -> Result<Config> {
        Ok(Config {
            api_key: self.api_key.ok_or_else(|| anyhow::anyhow!("API key required"))?,
            model: self.model,
            temperature: self.temperature,
        })
    }
}

// Usage
let config = ConfigBuilder::new()
    .api_key(String::from("sk-..."))
    .temperature(0.9)
    .build()?;
```

### 2. Option and Result Combinators

```rust
// map - transform inner value
let x: Option<i32> = Some(5);
let y = x.map(|n| n * 2); // Some(10)

// and_then - chain operations
let result = get_user()
    .and_then(|user| get_email(user))
    .and_then(|email| send_message(email));

// unwrap_or_else - provide default via closure
let value = maybe_value.unwrap_or_else(|| expensive_default());

// ok_or - convert Option to Result
let result: Result<i32, &str> = Some(42).ok_or("No value");
```

### 3. Trait Objects for Polymorphism

```rust
trait Tool {
    fn execute(&self, input: &str) -> Result<String>;
}

struct Calculator;
impl Tool for Calculator {
    fn execute(&self, input: &str) -> Result<String> {
        Ok(format!("Calculating: {}", input))
    }
}

struct WebSearch;
impl Tool for WebSearch {
    fn execute(&self, input: &str) -> Result<String> {
        Ok(format!("Searching: {}", input))
    }
}

// Using trait objects
let tools: Vec<Box<dyn Tool>> = vec![
    Box::new(Calculator),
    Box::new(WebSearch),
];

for tool in tools {
    println!("{}", tool.execute("test")?);
}
```

---

## Development Workflow

### Setting Up a New Project

```bash
# Create new binary project
cargo new local_agent
cd local_agent

# Add dependencies
cargo add clap --features derive
cargo add crossterm
cargo add tokio --features full
cargo add reqwest --features json,stream
cargo add serde --features derive
cargo add serde_json
cargo add anyhow

# Build
cargo build

# Run
cargo run

# Run with arguments
cargo run -- chat

# Run tests
cargo test

# Format code
cargo fmt

# Lint
cargo clippy
```

### Cargo.toml Structure

```toml
[package]
name = "local_agent"
version = "0.1.0"
edition = "2021"

[dependencies]
clap = { version = "4.5", features = ["derive"] }
crossterm = "0.27"
tokio = { version = "1", features = ["full"] }
reqwest = { version = "0.11", features = ["json", "stream"] }
serde = { version = "1", features = ["derive"] }
serde_json = "1"
anyhow = "1"

[dev-dependencies]
tokio-test = "0.4"
```

---

## Next Steps

1. **Read "The Rust Book"**: https://doc.rust-lang.org/book/
2. **Practice with Rustlings**: https://github.com/rust-lang/rustlings
3. **Check crate documentation**: https://docs.rs/
4. **Join Rust community**: https://users.rust-lang.org/

## Quick Reference Commands

```bash
# Create new project
cargo new project-name

# Build project
cargo build
cargo build --release

# Run project
cargo run
cargo run -- arg1 arg2

# Test
cargo test

# Check without building
cargo check

# Format code
cargo fmt

# Lint
cargo clippy

# Update dependencies
cargo update

# Add dependency
cargo add crate-name
```

Good luck implementing the CLI agent! Start with small pieces, use `cargo check` frequently, and lean on the compiler errors—they're usually very helpful.
