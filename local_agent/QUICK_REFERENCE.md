# Quick Reference Guide

## 📂 Where to Find What

| What you need | File | Line/Section |
|---------------|------|--------------|
| **Entry point** | `src/main.rs` | `main()` function |
| **CLI parsing** | `src/cli/mod.rs` | `Cli` struct (line ~11) |
| **Interactive loop** | `src/cli/mod.rs` | `interactive_loop()` (line ~41) |
| **Ctrl+C handling** | `src/cli/mod.rs` | Inside `interactive_loop()` (line ~47) |
| **Message processing** | `src/cli/mod.rs` | `process_message()` (line ~112) |
| **Tool trait** | `src/tools/mod.rs` | `Tool` trait (line ~11) |
| **Built-in tools** | `src/tools/mod.rs` | `FsReadTool`, `FsWriteTool`, `ExecuteBashTool` |
| **Tool manager** | `src/tools/manager.rs` | `ToolManager` struct |
| **Dependencies** | `Cargo.toml` | `[dependencies]` section |

## 🔧 Common Tasks

### Add a New Dependency
1. Open `Cargo.toml`
2. Add to `[dependencies]`:
   ```toml
   new-crate = "version"
   ```
3. Run `cargo build`

### Add a New Tool
1. Open `src/tools/mod.rs`
2. Create struct:
   ```rust
   pub struct MyNewTool;
   ```
3. Implement `Tool` trait:
   ```rust
   #[async_trait]
   impl Tool for MyNewTool {
       fn name(&self) -> &str { "my_tool" }
       fn description(&self) -> &str { "..." }
       fn input_schema(&self) -> Value { ... }
       async fn execute(&self, input: Value) -> Result<String> {
           // Your logic here
       }
   }
   ```

### Modify the Chat Prompt
1. Open `src/cli/mod.rs`
2. Find line ~75: `let readline = rl.readline("> ");`
3. Change `"> "` to your desired prompt

### Add AI Integration
1. Open `src/cli/mod.rs`
2. Find `process_message()` function (line ~112)
3. Replace the mock response with API call:
   ```rust
   async fn process_message(&self, message: &str) -> Result<()> {
       println!("You: {}", message);

       // Call your AI API here
       let response = call_ai_api(message).await?;

       println!("Assistant: {}", response);
       Ok(())
   }
   ```

## 🎯 Key Functions Explained

### `main()` in src/main.rs
```rust
fn main() -> Result<ExitCode>
```
- Sets up error handling
- Parses CLI arguments
- Creates async runtime
- Executes the CLI

### `Cli::execute()` in src/cli/mod.rs
```rust
pub async fn execute(self) -> Result<ExitCode>
```
- Checks if one-shot or interactive mode
- Routes to appropriate handler

### `interactive_loop()` in src/cli/mod.rs
```rust
async fn interactive_loop(&self) -> Result<()>
```
- Sets up Ctrl+C handler
- Creates rustyline editor
- Runs infinite loop for chat
- Handles user input

### `process_message()` in src/cli/mod.rs
```rust
async fn process_message(&self, message: &str) -> Result<()>
```
- **This is where AI integration goes!**
- Currently: prints mock response
- Future: call AI, handle tools, return response

## 🏃 Running & Testing

### Run Interactive Mode
```bash
cargo run
```

### Run One-Shot
```bash
cargo run -- "Your message here"
```

### Run with Verbose Logging
```bash
cargo run -- -vv
```

### Build Release
```bash
cargo build --release
```

### Run Binary Directly
```bash
./target/debug/local_agent
# or
./target/release/local_agent
```

## 🐛 Debugging Tips

### Enable Trace Logging
```bash
cargo run -- -vvv
```

### Check Compilation Errors
```bash
cargo check
```

### Run Tests
```bash
cargo test
```

### See Dependency Tree
```bash
cargo tree
```

## 📝 Code Patterns

### Async Functions
```rust
async fn my_function() -> Result<String> {
    let data = tokio::fs::read_to_string("file.txt").await?;
    Ok(data)
}
```

### Error Handling
```rust
// Propagate errors with ?
let data = some_function()?;

// Handle errors explicitly
match some_function() {
    Ok(val) => println!("Success: {}", val),
    Err(e) => eprintln!("Error: {}", e),
}
```

### Arc for Shared Ownership
```rust
use std::sync::Arc;

let tool = Arc::new(FsReadTool);
let tool_clone = tool.clone(); // Cheap clone, shares data
```

### Atomic for Thread-Safe Counting
```rust
use std::sync::atomic::{AtomicU8, Ordering};

let counter = Arc::new(AtomicU8::new(0));
counter.fetch_add(1, Ordering::SeqCst);
```

## 🚀 Next Steps Checklist

- [ ] Add AI API client (Anthropic/OpenAI)
- [ ] Integrate ToolManager with message processing
- [ ] Add streaming response support
- [ ] Add conversation history
- [ ] Add configuration file support
- [ ] Add more built-in tools
- [ ] Add error recovery
- [ ] Add tests

## 📚 Related Documentation

- [PROJECT_STRUCTURE.md](./PROJECT_STRUCTURE.md) - Detailed file breakdown
- [ARCHITECTURE.md](./ARCHITECTURE.md) - Visual diagrams
- [CURSOR_FIX.md](./CURSOR_FIX.md) - Cursor position fix
- [README.md](./README.md) - User guide

## 🔗 External Resources

- [Clap Documentation](https://docs.rs/clap)
- [Tokio Tutorial](https://tokio.rs/tokio/tutorial)
- [Rustyline Docs](https://docs.rs/rustyline)
- [Eyre Error Handling](https://docs.rs/eyre)
