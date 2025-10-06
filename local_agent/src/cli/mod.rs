use std::process::ExitCode;
use std::sync::Arc;
use std::sync::atomic::{AtomicU8, Ordering};
use clap::Parser;
use eyre::Result;
use owo_colors::OwoColorize;
use rustyline::DefaultEditor;
use tokio::signal;

/// Doc-Agent CLI - AI-powered assistant in your terminal
#[derive(Debug, Parser)]
#[command(name = "doc-agent")]
#[command(version, about = "AI-powered assistant in your terminal")]
pub struct Cli {
    /// Increase logging verbosity
    #[arg(long, short = 'v', action = clap::ArgAction::Count, global = true)]
    pub verbose: u8,

    /// Initial input message (if not provided, starts interactive mode)
    pub input: Option<String>,
}

impl Cli {
    pub async fn execute(self) -> Result<ExitCode> {
        println!("{}", "Doc-Agent Chat".bold().cyan());
        println!("{}", "Press Ctrl+C twice to exit".dimmed());
        println!();

        // Handle one-shot mode
        if let Some(ref msg) = self.input {
            self.process_message(msg).await?;
            return Ok(ExitCode::SUCCESS);
        }

        // Interactive mode with continuous loop
        self.interactive_loop().await?;

        Ok(ExitCode::SUCCESS)
    }

    async fn interactive_loop(&self) -> Result<()> {
        // Ctrl+C counter using atomic for thread safety
        let ctrl_c_count = Arc::new(AtomicU8::new(0));
        let ctrl_c_count_clone = ctrl_c_count.clone();

        // Spawn Ctrl+C handler
        tokio::spawn(async move {
            loop {
                if signal::ctrl_c().await.is_ok() {
                    let count = ctrl_c_count_clone.fetch_add(1, Ordering::SeqCst) + 1;

                    if count == 1 {
                        println!();
                        println!("{}", "Press Ctrl+C again to exit...".yellow());
                    } else if count >= 2 {
                        println!();
                        println!("{}", "Exiting...".cyan());
                        std::process::exit(0);
                    }
                }
            }
        });

        // Create readline editor with history
        let mut rl = DefaultEditor::new()?;

        println!("{}", "Type your message and press Enter. Press Ctrl+C twice to exit.".dimmed());
        println!();

        loop {
            // Reset Ctrl+C counter on each input
            ctrl_c_count.store(0, Ordering::SeqCst);

            // Read user input - use plain prompt (rustyline doesn't handle ANSI codes well)
            let readline = rl.readline("> ");

            match readline {
                Ok(line) => {
                    let trimmed = line.trim();

                    // Skip empty lines
                    if trimmed.is_empty() {
                        continue;
                    }

                    // Add to history
                    rl.add_history_entry(trimmed)?;

                    // Process the message
                    self.process_message(trimmed).await?;
                    println!();
                }
                Err(rustyline::error::ReadlineError::Interrupted) => {
                    // Ctrl+C is handled by the signal handler above
                    continue;
                }
                Err(rustyline::error::ReadlineError::Eof) => {
                    // Ctrl+D
                    println!("{}", "Goodbye!".cyan());
                    break;
                }
                Err(err) => {
                    eprintln!("Error: {}", err);
                    break;
                }
            }
        }

        Ok(())
    }

    async fn process_message(&self, message: &str) -> Result<()> {
        println!();
        println!("{} {}", "You:".bold().green(), message);
        println!();

        // Simulate AI response (replace with actual AI call later)
        println!("{} {}", "Assistant:".bold().blue(), "I received your message. (AI integration coming soon)".dimmed());

        Ok(())
    }
}
