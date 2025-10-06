# Doc-Agent CLI Architecture Design

## Overview

A CLI-based agent server built in Rust, inspired by Claude Code and Amazon Q Developer CLI, providing an interactive terminal interface for AI-powered assistance with a declarative agent configuration system.

## Technology Stack (Refined from Amazon Q CLI Analysis)

- **CLI Parsing**: `clap` v4 with derive macros
- **Terminal UI**: `crossterm` for cross-platform terminal control
- **Input Handling**: `rustyline` for readline-like editing with history
- **Async Runtime**: `tokio` with multi-threaded scheduler
- **HTTP Client**: `reqwest` for API communication with streaming
- **Serialization**: `serde` and `serde_json`
- **Error Handling**: `eyre` and `color-eyre` for user-friendly errors
- **Terminal Output**: `owo-colors` or `crossterm` styling
- **Loading Indicators**: `spinners` for async operation feedback
- **Memory Allocator**: `mimalloc` for improved performance

## Project Structure (Updated from Amazon Q CLI Patterns)

```
local_agent/
├── src/
│   ├── main.rs              # Entry point with tokio runtime and error setup
│   ├── cli/
│   │   ├── mod.rs           # Clap CLI root and subcommand routing
│   │   ├── chat/
│   │   │   ├── mod.rs       # Chat command and main loop
│   │   │   ├── conversation.rs  # Conversation state management
│   │   │   ├── input.rs     # Input handling with rustyline
│   │   │   └── render.rs    # Response rendering and streaming
│   │   └── agent/
│   │       ├── mod.rs       # Agent configuration and loading
│   │       ├── config.rs    # Agent JSON config structures
│   │       └── permissions.rs # Tool permission system
│   ├── api/
│   │   ├── mod.rs           # API client module exports
│   │   ├── client.rs        # HTTP client with streaming
│   │   ├── models.rs        # API request/response types
│   │   └── streaming.rs     # Stream parsing and handling
│   ├── tools/
│   │   ├── mod.rs           # Tool trait and manager
│   │   ├── manager.rs       # Tool execution orchestration
│   │   ├── fs_read.rs       # File system read tool
│   │   ├── fs_write.rs      # File system write tool
│   │   └── execute.rs       # Command execution tool
│   ├── terminal/
│   │   ├── mod.rs           # Terminal utilities
│   │   ├── output.rs        # Formatted output helpers
│   │   └── spinner.rs       # Loading indicators
│   └── utils/
│       ├── mod.rs           # Utilities module exports
│       ├── config.rs        # App configuration management
│       └── directories.rs   # Cross-platform paths
├── Cargo.toml               # Dependencies and project metadata
└── README.md                # User documentation
```

## Core Components

### 1. CLI Module (`cli/`)

**Purpose**: Command-line interface parsing and command routing

**Key Features**:
- Command parsing with `clap` derive macros (learned from Amazon Q)
- Subcommand-based architecture with async execution
- Agent-based configuration system
- Global flags (verbose, agent selection)
- Interactive and one-shot modes

**Command Structure**:
```
doc-agent
├── chat [--agent NAME] [INPUT]  # Start interactive chat (default command)
├── agent                         # Agent management
│   ├── list                      # List available agents
│   ├── create <name>             # Create new agent config
│   ├── edit <name>               # Edit agent config
│   └── delete <name>             # Delete agent
├── config                        # Configuration management
│   ├── set <key> <value>
│   ├── get <key>
│   └── list
└── session                       # Session management (future)
    ├── list
    ├── load <id>
    └── delete <id>
```

### 2. Terminal Module (`terminal/`)

**Purpose**: Terminal UI rendering and user interaction

**Key Features**:
- Raw mode terminal control with `crossterm`
- ANSI color and formatting support
- Streaming response rendering
- Loading indicators (spinners, progress bars)
- Multi-line input handling
- Syntax highlighting for code blocks

**Components**:
- `renderer.rs`: Screen painting, markdown rendering, scrolling
- `input.rs`: Keyboard event handling, line editing, history
- `spinner.rs`: Visual feedback for async operations

### 3. Agent Module (`cli/agent/`)

**Purpose**: Declarative agent configuration and management (inspired by Amazon Q)

**Key Features**:
- **JSON-based agent configuration** (declarative approach)
- **Agent fields**:
  - `name`: Unique identifier
  - `description`: Human-readable description
  - `prompt`: System prompt/context
  - `tools`: List of allowed tools
  - `allowed_tools`: Tools that don't require confirmation
  - `resources`: Files to include in context
- **Two-state model**: "cold" (on-disk JSON) vs "warm" (runtime with defaults)
- **Hierarchical loading**: workspace `.doc-agent/agents/` > global `~/.config/doc-agent/agents/`
- **Permission system**: Allow, Ask, or Deny for each tool
- **Default agent**: Falls back to in-memory default if no config found

**Agent Config Example**:
```json
{
  "name": "dev-assistant",
  "description": "Development assistant for coding tasks",
  "prompt": "You are an expert developer assistant",
  "tools": ["fs_read", "fs_write", "execute_bash"],
  "allowed_tools": ["fs_read"],
  "resources": ["file://README.md", "file://.doc-agent/rules/*.md"]
}
```

**Components**:
- `mod.rs`: Agent loading, validation, and management
- `config.rs`: Agent configuration structures and serialization
- `permissions.rs`: Tool permission evaluation (Allow/Ask/Deny)

### 4. API Module (`api/`)

**Purpose**: AI provider API communication with streaming support

**Key Features**:
- Async HTTP client with `reqwest`
- Streaming SSE (Server-Sent Events) response parsing
- Support for multiple providers (Anthropic Claude, OpenAI, etc.)
- Tool call request/response handling
- Retry logic and error handling

**Components**:
- `client.rs`: HTTP client, connection management, streaming
- `models.rs`: API types (messages, tool calls, responses)
- `streaming.rs`: SSE parsing and event handling

### 5. Tools Module (`tools/`)

**Purpose**: Tool execution framework (inspired by Amazon Q's tool system)

**Key Features**:
- **Tool trait**: Standard interface for all tools
- **Tool Manager**: Orchestrates tool execution with permissions
- **Permission-based execution**: Check agent config before running
- **Async execution**: All tools run asynchronously
- **Result handling**: Success/failure with detailed messages

**Tool Trait**:
```rust
#[async_trait]
pub trait Tool: Send + Sync {
    fn name(&self) -> &str;
    fn description(&self) -> &str;
    fn input_schema(&self) -> serde_json::Value;
    async fn execute(&self, input: serde_json::Value) -> Result<String>;
}
```

**Built-in Tools**:
1. `fs_read`: Read file contents (default trusted)
2. `fs_write`: Write file contents (requires permission)
3. `execute_bash`: Run shell commands (requires permission)

**Components**:
- `mod.rs`: Tool trait definition
- `manager.rs`: Tool registry, permission checking, execution
- Individual tool implementations

### 6. Utils Module (`utils/`)

**Purpose**: Shared utilities and configuration

**Key Features**:
- Configuration file management (TOML/YAML)
- API key handling
- Logging setup
- Error handling utilities

## Dependencies (Updated from Amazon Q Analysis)

```toml
[dependencies]
# CLI Framework
clap = { version = "4.5", features = ["derive", "cargo"] }

# Terminal UI
crossterm = "0.28"
rustyline = "14.0"  # Readline-like input with history and editing
owo-colors = "4.0"  # Terminal colors

# Async Runtime
tokio = { version = "1", features = ["full"] }
async-trait = "0.1"

# HTTP Client
reqwest = { version = "0.12", features = ["json", "stream"] }
futures = "0.3"

# Serialization
serde = { version = "1", features = ["derive"] }
serde_json = "1"

# Error Handling
eyre = "0.6"
color-eyre = "0.6"
thiserror = "1"

# Loading Indicators
spinners = "4.1"

# Configuration
toml = "0.8"

# Utilities
chrono = "0.4"
dirs = "5"  # Cross-platform directory paths

# Performance
mimalloc = "0.1"  # High-performance allocator

# Optional for future phases
# rusqlite = { version = "0.31", features = ["bundled"] }  # Session storage
# syntect = "5.0"  # Syntax highlighting for code blocks
```

## Operational Modes

### Interactive Mode

```bash
$ doc-agent chat
```

Features:
- Full-screen terminal UI
- Streaming responses
- Multi-line input (Ctrl+Enter to submit)
- Command history (Up/Down arrows)
- Session persistence
- Tool execution with visual feedback

### One-Shot Mode

```bash
$ doc-agent ask "How do I implement a binary tree in Rust?"
```

Features:
- Single query execution
- Immediate response output
- No session persistence
- Pipe-friendly output

## Terminal UI Design

### Chat Interface Layout

```
┌─────────────────────────────────────────────────┐
│ Doc-Agent v1.0.0                    Session: #1 │
├─────────────────────────────────────────────────┤
│                                                 │
│ User: How do I implement a binary tree?         │
│                                                 │
│ Assistant: ⚡ Thinking...                       │
│                                                 │
│                                                 │
│                                                 │
│                                                 │
├─────────────────────────────────────────────────┤
│ > _                                             │
│ Ctrl+C: Exit | Ctrl+D: Submit | Ctrl+L: Clear  │
└─────────────────────────────────────────────────┘
```

### Features
- Markdown rendering with syntax highlighting
- Code block formatting
- Streaming text animation
- Status indicators (thinking, typing, tool execution)
- Scrollable history

## Agent-Tool System (Amazon Q Inspired)

### Agent Configuration Flow

1. **Load Phase**: Read agent JSON from workspace or global config
2. **Validation Phase**: Validate against schema, check for errors
3. **Thaw Phase**: Convert "cold" (disk) to "warm" (runtime) state
4. **Permission Resolution**: Build permission map for tools
5. **Runtime Phase**: Agent guides conversation and tool execution

### Tool Permission System

**Permission Levels**:
- **Allow**: Tool executes immediately without confirmation
- **Ask**: Tool requires user approval before execution
- **Deny**: Tool is blocked with reason message

**Permission Evaluation**:
```rust
pub enum PermissionResult {
    Allow,          // Execute without confirmation
    Ask,            // Prompt user for approval
    Deny(Vec<String>), // Blocked with reasons
}
```

### Tool Interface

```rust
#[async_trait]
pub trait Tool: Send + Sync {
    fn name(&self) -> &str;
    fn description(&self) -> &str;
    fn input_schema(&self) -> serde_json::Value;
    async fn execute(&self, input: serde_json::Value) -> Result<String>;
}
```

### Built-in Tools

1. **fs_read**: Read file contents (default: Allow)
2. **fs_write**: Write file contents (default: Ask)
3. **execute_bash**: Run shell commands (default: Ask for read-only commands)

## Session Management

### Session Storage

- **Format**: JSON or SQLite
- **Location**: `~/.doc-agent/sessions/`
- **Contents**: Messages, tool calls, metadata

### Session Operations

```bash
# List sessions
doc-agent session list

# Load previous session
doc-agent session load abc123

# Delete session
doc-agent session delete abc123
```

## Configuration

### Config File Location

- Linux/Mac: `~/.config/doc-agent/config.toml`
- Windows: `%APPDATA%\doc-agent\config.toml`

### Example Configuration

```toml
[api]
provider = "anthropic"
api_key = "sk-..."
model = "claude-sonnet-4.5"
base_url = "https://api.anthropic.com"

[terminal]
theme = "dark"
syntax_highlighting = true
streaming = true

[session]
auto_save = true
history_limit = 100
```

## Implementation Phases (Revised)

### Phase 1: Foundation (MVP)
- [x] Research Amazon Q CLI architecture
- [x] Update architecture document with learnings
- [ ] Project setup with Cargo and dependencies
- [ ] Main entry point with tokio runtime
- [ ] CLI argument parsing with clap
- [ ] Basic error handling with eyre/color-eyre

### Phase 2: Agent System
- [ ] Agent configuration structures (JSON schema)
- [ ] Agent loading from workspace/global directories
- [ ] Default in-memory agent
- [ ] Agent validation and error messages
- [ ] Tool permission system (Allow/Ask/Deny)

### Phase 3: Tool Framework
- [ ] Tool trait definition
- [ ] Tool manager with permission checking
- [ ] fs_read tool implementation
- [ ] fs_write tool implementation
- [ ] execute_bash tool implementation

### Phase 4: API Integration
- [ ] API client with reqwest
- [ ] Streaming SSE response parsing
- [ ] Message formatting for API
- [ ] Tool call request/response handling

### Phase 5: Interactive Chat
- [ ] Chat command and main loop
- [ ] Rustyline input with history
- [ ] Conversation state management
- [ ] Streaming response rendering
- [ ] Spinner/loading indicators

### Phase 6: Polish & Features
- [ ] Agent management commands (list, create, edit)
- [ ] Configuration file support
- [ ] Better error messages
- [ ] Session persistence (optional)
- [ ] Syntax highlighting (optional)

## Performance Considerations

1. **Async I/O**: All network and file operations use async/await
2. **Streaming**: Response streaming for immediate user feedback
3. **Buffering**: Efficient terminal rendering with minimal redraws
4. **Resource Cleanup**: Proper cleanup on Ctrl+C and errors

## Error Handling

- **User-facing errors**: Clear, actionable messages
- **Network failures**: Retry logic with exponential backoff
- **API errors**: Graceful degradation
- **Terminal errors**: Fallback to simple output mode

## Security Considerations

1. API keys stored securely (OS keychain integration optional)
2. Input sanitization for tool execution
3. Rate limiting for API calls
4. Session data encryption (optional)

## Testing Strategy

1. **Unit Tests**: Individual modules (parser, renderer, etc.)
2. **Integration Tests**: End-to-end command flows
3. **Mock API**: Testing without real API calls
4. **Terminal Tests**: Automated UI interaction tests

## Future Enhancements

- [ ] Plugin system for custom tools
- [ ] Multi-agent conversations
- [ ] Voice input/output
- [ ] Web UI companion
- [ ] Team collaboration features
- [ ] Local model support (llama.cpp integration)
