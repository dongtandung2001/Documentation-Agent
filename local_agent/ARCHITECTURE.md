# Architecture Overview

## Visual Structure

```
┌─────────────────────────────────────────────────────────────┐
│                         User Input                          │
│                  "cargo run" or "cargo run -- msg"          │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                       src/main.rs                           │
│  ┌───────────────────────────────────────────────────────┐  │
│  │  fn main() -> Result<ExitCode> {                      │  │
│  │    1. color_eyre::install()    // Error formatting   │  │
│  │    2. cli::Cli::try_parse()    // Parse CLI args     │  │
│  │    3. tokio::runtime::Builder  // Create async runtime│ │
│  │    4. runtime.block_on(cli.execute()) // Run CLI     │  │
│  │    5. Return exit code                                │  │
│  │  }                                                     │  │
│  └───────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                      src/cli/mod.rs                         │
│  ┌───────────────────────────────────────────────────────┐  │
│  │  struct Cli {                                         │  │
│  │    verbose: u8,                                       │  │
│  │    input: Option<String>                              │  │
│  │  }                                                     │  │
│  │                                                        │  │
│  │  async fn execute(self) {                             │  │
│  │    if input.is_some() {                               │  │
│  │      → ONE-SHOT MODE                                  │  │
│  │    } else {                                            │  │
│  │      → INTERACTIVE MODE                               │  │
│  │    }                                                   │  │
│  │  }                                                     │  │
│  └───────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
           ↓                                    ↓
    ┌──────────────┐                  ┌─────────────────────┐
    │  One-Shot    │                  │  Interactive Loop   │
    │    Mode      │                  │                     │
    └──────────────┘                  └─────────────────────┘
           ↓                                    ↓
    ┌──────────────┐                  ┌─────────────────────┐
    │ Process      │                  │ Ctrl+C Handler      │
    │ message once │                  │ (tokio::spawn)      │
    └──────────────┘                  └─────────────────────┘
           ↓                                    ↓
         Exit                          ┌─────────────────────┐
                                       │ Rustyline Editor    │
                                       │ - Input with history│
                                       │ - Line editing      │
                                       └─────────────────────┘
                                                 ↓
                                       ┌─────────────────────┐
                                       │ Loop:               │
                                       │  1. Read input      │
                                       │  2. Process message │
                                       │  3. Repeat          │
                                       └─────────────────────┘
                                                 ↓
                                       ┌─────────────────────┐
                                       │ process_message()   │
                                       │  - Print user msg   │
                                       │  - TODO: AI call    │
                                       │  - Print response   │
                                       └─────────────────────┘
                                                 ↓
                                        (Future: Tool Manager)
                                                 ↓
                                       ┌─────────────────────┐
                                       │  src/tools/         │
                                       │  - FsReadTool       │
                                       │  - FsWriteTool      │
                                       │  - ExecuteBashTool  │
                                       └─────────────────────┘
```

## Data Flow

### Interactive Mode

```
User Terminal
    ↓
    | Types: "Hello"
    ↓
Rustyline Editor (src/cli/mod.rs)
    ↓
    | readline("> ") captures input
    ↓
process_message("Hello")
    ↓
    | Prints: "You: Hello"
    ↓
    | TODO: Call AI API here
    |   ↓
    |   AI might request tool use
    |   ↓
    |   ToolManager.execute_tool()
    |   ↓
    |   Tool executes (fs_read, execute_bash, etc.)
    |   ↓
    |   Return result to AI
    |   ↓
    |   AI generates final response
    ↓
    | Prints: "Assistant: {response}"
    ↓
Back to readline prompt
    ↓
User types next message...
(Loop continues until Ctrl+C × 2)
```

## Module Responsibilities

| Module | Responsibility | Key Functions |
|--------|---------------|---------------|
| `main.rs` | Entry point, runtime setup | `main()` |
| `cli/mod.rs` | CLI logic, interactive loop | `execute()`, `interactive_loop()`, `process_message()` |
| `tools/mod.rs` | Tool trait & implementations | `Tool` trait, `FsReadTool`, `FsWriteTool`, `ExecuteBashTool` |
| `tools/manager.rs` | Tool registry & execution | `register_tool()`, `execute_tool()`, `get_tool_descriptions()` |
| `utils/mod.rs` | Shared utilities | (Future: config, helpers) |

## Async Architecture

```
Main Thread (Blocking)
    ↓
    Creates Tokio Runtime
    ↓
Tokio Runtime (Async)
    ↓
    ├─ Main Task: cli.execute()
    │     ↓
    │     ├─ interactive_loop()
    │     │     ↓
    │     │     Blocking readline (runs in async context)
    │     │
    │     └─ process_message()
    │           ↓
    │           Async tool execution
    │
    └─ Background Task: Ctrl+C handler
          ↓
          tokio::signal::ctrl_c().await
          ↓
          Count presses, exit on 2
```

## Ctrl+C Handling Strategy

```
┌─────────────────────────────────────┐
│  Atomic Counter (Arc<AtomicU8>)     │
│  Shared between main loop & handler │
└─────────────────────────────────────┘
           ↓                ↓
    ┌─────────┐      ┌─────────────┐
    │Main Loop│      │Ctrl+C Handler│
    │ (reset) │      │  (increment) │
    └─────────┘      └─────────────┘
         ↓                  ↓
  On each input      On signal received
  set count = 0      count += 1
                           ↓
                     if count == 1:
                       print "Press again..."
                     if count >= 2:
                       exit(0)
```

## Error Handling Flow

```
Any async function
    ↓
  Returns Result<T>
    ↓
    ? operator
    ↓
  Propagates to main()
    ↓
  color_eyre formats error
    ↓
  Prints to stderr
    ↓
  Returns ExitCode::FAILURE
```

## Future AI Integration Points

### 1. Message Processing (src/cli/mod.rs)
```rust
async fn process_message(&self, message: &str) -> Result<()> {
    // Current: Mock response
    // Future:
    // 1. Format message for API
    // 2. Get tool descriptions from ToolManager
    // 3. Call AI API (Anthropic/OpenAI)
    // 4. Handle tool requests
    // 5. Display response
}
```

### 2. Tool Integration
```rust
// 1. Initialize ToolManager in Cli struct
pub struct Cli {
    verbose: u8,
    input: Option<String>,
    tool_manager: ToolManager,  // Add this
}

// 2. Register tools on startup
impl Cli {
    fn new() -> Self {
        let mut tool_manager = ToolManager::new();
        tool_manager.register_tool(Arc::new(FsReadTool));
        tool_manager.register_tool(Arc::new(FsWriteTool));
        tool_manager.register_tool(Arc::new(ExecuteBashTool));
        // ...
    }
}

// 3. Use in process_message
async fn process_message(&self, message: &str) -> Result<()> {
    // Get tools for AI
    let tools = self.tool_manager.get_tool_descriptions();

    // Call AI with tools
    let response = call_ai(message, tools).await?;

    // Execute any tool requests
    if let Some(tool_use) = response.tool_use {
        let result = self.tool_manager.execute_tool(
            &tool_use.name,
            tool_use.input
        ).await?;
        // Continue conversation with tool result...
    }
}
```

### 3. API Client (Future: src/api/)
```
src/api/
├── mod.rs           # API client trait
├── anthropic.rs     # Anthropic Claude client
├── openai.rs        # OpenAI client
└── models.rs        # Request/response types
```

This architecture is ready for AI integration! 🚀
