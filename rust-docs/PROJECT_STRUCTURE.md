# Doc-Agent CLI - Project Structure Guide

## 📁 File Structure

```
local_agent/
├── Cargo.toml              # Project manifest & dependencies
├── README.md               # User documentation
├── CURSOR_FIX.md          # Cursor position fix notes
├── PROJECT_STRUCTURE.md   # This file
└── src/
    ├── main.rs            # Application entry point
    ├── cli/
    │   └── mod.rs         # CLI logic & interactive loop
    ├── tools/
    │   ├── mod.rs         # Tool trait & implementations
    │   └── manager.rs     # Tool execution manager
    └── utils/
        └── mod.rs         # Utility functions
```

---

## 📄 File-by-File Breakdown

### 1. **`Cargo.toml`** - Project Configuration
**Responsibility:** Defines the project metadata and dependencies

```toml
[package]
name = "local_agent"        # Crate name
version = "0.1.0"              # Version
edition = "2021"               # Rust edition

[dependencies]
clap = { ... }                 # CLI argument parsing
tokio = { ... }                # Async runtime
rustyline = "14.0"             # Input with history
owo-colors = "4.0"             # Terminal colors
# ... and more
```

**Key Dependencies:**
- `clap` → Command-line argument parsing
- `tokio` → Async runtime for I/O operations
- `rustyline` → Readline-like input with history
- `eyre` → Error handling
- `owo-colors` → Terminal colors

---

### 2. **`src/main.rs`** - Entry Point
**Responsibility:** Application bootstrap and runtime setup

```rust
fn main() -> Result<ExitCode> {
    // 1. Install error handler
    color_eyre::install()?;

    // 2. Parse CLI arguments using clap
    let cli = cli::Cli::try_parse()?;

    // 3. Create tokio async runtime
    let runtime = tokio::runtime::Builder::new_multi_thread()
        .enable_all()
        .build()?;

    // 4. Execute CLI command asynchronously
    let result = runtime.block_on(cli.execute());

    // 5. Return exit code
    result
}
```

**Flow:**
```
User runs binary
    ↓
main() function starts
    ↓
Parse CLI args with clap
    ↓
Create tokio runtime
    ↓
Execute cli.execute() async
    ↓
Return exit code
```

---

### 3. **`src/cli/mod.rs`** - CLI Logic & Interactive Loop
**Responsibility:** Main application logic, command parsing, and chat loop

#### Key Components:

**A. CLI Structure**
```rust
#[derive(Parser)]
pub struct Cli {
    pub verbose: u8,           // -v, -vv, -vvv for verbosity
    pub input: Option<String>, // Optional input for one-shot mode
}
```

**B. Main Execute Function**
```rust
pub async fn execute(self) -> Result<ExitCode> {
    // One-shot mode: process single message and exit
    if let Some(ref msg) = self.input {
        self.process_message(msg).await?;
        return Ok(ExitCode::SUCCESS);
    }

    // Interactive mode: continuous loop
    self.interactive_loop().await?;
}
```

**C. Interactive Loop (Continuous Chat)**
```rust
async fn interactive_loop(&self) -> Result<()> {
    // 1. Setup Ctrl+C handler (needs 2 presses to exit)
    let ctrl_c_count = Arc::new(AtomicU8::new(0));
    tokio::spawn(async move {
        // Handle Ctrl+C signals
    });

    // 2. Create rustyline editor for input
    let mut rl = DefaultEditor::new()?;

    // 3. Main loop
    loop {
        // Read user input
        let readline = rl.readline("> ");

        match readline {
            Ok(line) => {
                // Process the message
                self.process_message(&line).await?;
            }
            Err(Interrupted) => continue,  // Ctrl+C
            Err(Eof) => break,             // Ctrl+D
        }
    }
}
```

**D. Message Processing**
```rust
async fn process_message(&self, message: &str) -> Result<()> {
    // Display user message
    println!("You: {}", message);

    // TODO: Call AI API here
    println!("Assistant: (AI integration coming soon)");
}
```

**Responsibilities:**
- ✅ Parse command-line arguments
- ✅ Handle one-shot vs interactive mode
- ✅ Manage continuous input loop
- ✅ Handle Ctrl+C (requires 2 presses)
- ✅ Handle Ctrl+D (exit immediately)
- ✅ Maintain input history (Up/Down arrows)
- ⏳ Process messages (AI integration pending)

---

### 4. **`src/tools/mod.rs`** - Tool Trait & Implementations
**Responsibility:** Define tool interface and built-in tools

#### Tool Trait
```rust
#[async_trait]
pub trait Tool: Send + Sync {
    fn name(&self) -> &str;
    fn description(&self) -> &str;
    fn input_schema(&self) -> Value;
    async fn execute(&self, input: Value) -> Result<String>;
}
```

#### Built-in Tools

**A. FsReadTool** - Read files
```rust
pub struct FsReadTool;

impl Tool for FsReadTool {
    fn name(&self) -> &str { "fs_read" }

    async fn execute(&self, input: Value) -> Result<String> {
        let path = input["path"].as_str()?;
        tokio::fs::read_to_string(path).await
    }
}
```

**B. FsWriteTool** - Write files
```rust
pub struct FsWriteTool;

impl Tool for FsWriteTool {
    fn name(&self) -> &str { "fs_write" }

    async fn execute(&self, input: Value) -> Result<String> {
        let path = input["path"].as_str()?;
        let content = input["content"].as_str()?;
        tokio::fs::write(path, content).await?;
        Ok(format!("Wrote to {}", path))
    }
}
```

**C. ExecuteBashTool** - Run commands
```rust
pub struct ExecuteBashTool;

impl Tool for ExecuteBashTool {
    fn name(&self) -> &str { "execute_bash" }

    async fn execute(&self, input: Value) -> Result<String> {
        let command = input["command"].as_str()?;
        let output = Command::new("bash")
            .arg("-c")
            .arg(command)
            .output()
            .await?;
        // Return stdout/stderr
    }
}
```

---

### 5. **`src/tools/manager.rs`** - Tool Manager
**Responsibility:** Register, manage, and execute tools

```rust
pub struct ToolManager {
    tools: HashMap<String, Arc<dyn Tool>>,
}

impl ToolManager {
    // Register a tool
    pub fn register_tool(&mut self, tool: Arc<dyn Tool>) {
        self.tools.insert(tool.name().to_string(), tool);
    }

    // Get a tool by name
    pub fn get_tool(&self, name: &str) -> Option<Arc<dyn Tool>> {
        self.tools.get(name).cloned()
    }

    // Execute a tool
    pub async fn execute_tool(
        &self,
        tool_name: &str,
        input: Value,
    ) -> Result<String> {
        let tool = self.get_tool(tool_name)
            .ok_or_else(|| eyre!("Tool not found: {}", tool_name))?;

        tool.execute(input).await
    }

    // Get all tool descriptions (for AI prompts)
    pub fn get_tool_descriptions(&self) -> Vec<ToolDescription> {
        self.tools.values()
            .map(|tool| ToolDescription {
                name: tool.name().to_string(),
                description: tool.description().to_string(),
                input_schema: tool.input_schema(),
            })
            .collect()
    }
}
```

**Usage Example:**
```rust
let mut manager = ToolManager::new();

// Register tools
manager.register_tool(Arc::new(FsReadTool));
manager.register_tool(Arc::new(FsWriteTool));
manager.register_tool(Arc::new(ExecuteBashTool));

// Execute a tool
let result = manager.execute_tool(
    "fs_read",
    json!({ "path": "/tmp/file.txt" })
).await?;
```

---

### 6. **`src/utils/mod.rs`** - Utilities
**Responsibility:** Shared utility functions (currently placeholder)

```rust
// Utility functions will go here
// Examples:
// - Configuration loading
// - Path helpers
// - Formatting helpers
```

---

## 🔄 Execution Flow

### Interactive Mode Flow

```
1. User runs: cargo run
       ↓
2. main.rs
   - Install error handler
   - Parse CLI (no input provided)
   - Create tokio runtime
       ↓
3. cli::Cli::execute()
   - No input → interactive mode
   - Call interactive_loop()
       ↓
4. interactive_loop()
   - Setup Ctrl+C handler (background task)
   - Create rustyline editor
   - Enter main loop:
       ↓
5. Loop iteration:
   - Show prompt: "> "
   - Wait for user input
   - User types message + Enter
       ↓
6. process_message()
   - Display "You: {message}"
   - TODO: Call AI API
   - Display "Assistant: {response}"
       ↓
7. Back to step 5 (loop continues)
       ↓
8. User presses Ctrl+C twice
   - Ctrl+C handler exits program
```

### One-Shot Mode Flow

```
1. User runs: cargo run -- "Hello"
       ↓
2. main.rs
   - Parse CLI (input = "Hello")
       ↓
3. cli::Cli::execute()
   - Has input → one-shot mode
   - Call process_message("Hello")
       ↓
4. process_message()
   - Display message
   - TODO: Get AI response
   - Exit
```

---

## 🔧 Module Hierarchy

```
main.rs (binary crate entry)
    ↓
cli::Cli (command parsing & execution)
    ↓
    ├── One-shot mode → process_message() → exit
    │
    └── Interactive mode → interactive_loop()
            ↓
            └── Continuous loop:
                ├── Read input (rustyline)
                ├── process_message()
                └── Repeat

tools::ToolManager (when AI integration added)
    ↓
    ├── Register tools
    ├── Execute tools
    └── Return results to AI
```

---

## 🎯 Key Concepts

### 1. **Rust Module System**
- `mod cli;` in main.rs → looks for `src/cli/mod.rs` or `src/cli.rs`
- `pub` makes items visible outside the module
- `use` imports items from other modules

### 2. **Async/Await**
- `tokio` provides async runtime
- `async fn` returns a Future
- `.await` waits for async operations
- Used for: file I/O, network calls, tool execution

### 3. **Error Handling**
- `Result<T, E>` for fallible operations
- `?` operator propagates errors
- `eyre` provides nice error formatting

### 4. **Trait System**
- `Tool` trait defines interface for all tools
- `Arc<dyn Tool>` allows storing different tool types together
- `async_trait` macro enables async methods in traits

---

## 🚀 Next Steps for AI Integration

To add AI functionality, modify `src/cli/mod.rs`:

```rust
async fn process_message(&self, message: &str) -> Result<()> {
    println!("You: {}", message);

    // 1. Get tool descriptions
    let tools = tool_manager.get_tool_descriptions();

    // 2. Call AI API (e.g., Anthropic Claude)
    let response = call_anthropic_api(message, tools).await?;

    // 3. If AI wants to use tools
    if let Some(tool_use) = response.tool_use {
        let result = tool_manager.execute_tool(
            &tool_use.name,
            tool_use.input
        ).await?;

        // 4. Send tool result back to AI
        let final_response = call_anthropic_api_with_tool_result(
            result
        ).await?;
    }

    // 5. Display response
    println!("Assistant: {}", response.text);
}
```

This structure makes it easy to add the AI integration layer! 🎉
