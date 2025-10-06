mod cli;

use std::process::ExitCode;
use clap::Parser;
use eyre::Result;

#[global_allocator]
static GLOBAL: mimalloc::MiMalloc = mimalloc::MiMalloc;

fn main() -> Result<ExitCode> {
    // Install color-eyre for better error messages
    color_eyre::install()?;
    // Parse CLI arguments
    let cli = match cli::Cli::try_parse() {
        
        Ok(cli) => cli,
        Err(err) => {
            err.print().ok();
            return Ok(ExitCode::from(2));
        }
    };

    // Create tokio multi-threaded runtime
    let runtime = tokio::runtime::Builder::new_multi_thread()
        .enable_all()
        .build()?;

    // Execute the command
    let result = runtime.block_on(cli.execute());

    match result {
        Ok(exit_code) => Ok(exit_code),
        Err(err) => {
            eprintln!("Error: {err:?}");
            Ok(ExitCode::FAILURE)
        }
    }
}
