use std::collections::HashMap;
use std::sync::Arc;
use eyre::Result;
use serde_json::Value;
use crate::cli::agent::{Agent, PermissionResult};
use crate::tools::Tool;

/// Tool manager - orchestrates tool execution with permission checking
/// Inspired by Amazon Q's ToolManager
pub struct ToolManager {
    tools: HashMap<String, Arc<dyn Tool>>,
    agent: Option<Agent>,
}

impl ToolManager {
    /// Create a new tool manager
    pub fn new() -> Self {
        Self {
            tools: HashMap::new(),
            agent: None,
        }
    }

    /// Register a tool
    pub fn register_tool(&mut self, tool: Arc<dyn Tool>) {
        self.tools.insert(tool.name().to_string(), tool);
    }

    /// Set the active agent
    pub fn set_agent(&mut self, agent: Agent) {
        self.agent = Some(agent);
    }

    /// Get all registered tool names
    pub fn tool_names(&self) -> Vec<String> {
        self.tools.keys().cloned().collect()
    }

    /// Get a tool by name
    pub fn get_tool(&self, name: &str) -> Option<Arc<dyn Tool>> {
        self.tools.get(name).cloned()
    }

    /// Check if a tool is allowed to execute
    pub fn check_permission(&self, tool_name: &str) -> PermissionResult {
        if let Some(agent) = &self.agent {
            agent.check_tool_permission(tool_name)
        } else {
            // Default: ask for confirmation
            PermissionResult::Ask
        }
    }

    /// Execute a tool with permission checking
    pub async fn execute_tool(
        &self,
        tool_name: &str,
        input: Value,
        skip_permission: bool,
    ) -> Result<String> {
        // Get the tool
        let tool = self
            .get_tool(tool_name)
            .ok_or_else(|| eyre::eyre!("Tool '{}' not found", tool_name))?;

        // Check permissions
        if !skip_permission {
            let permission = self.check_permission(tool_name);
            match permission {
                PermissionResult::Allow => {
                    // Execute immediately
                }
                PermissionResult::Ask => {
                    // In a real implementation, this would prompt the user
                    // For now, we'll just allow it
                    println!("Tool '{}' requires confirmation (auto-approved for now)", tool_name);
                }
                PermissionResult::Deny(reasons) => {
                    return Err(eyre::eyre!(
                        "Tool '{}' is denied: {}",
                        tool_name,
                        reasons.join(", ")
                    ));
                }
            }
        }

        // Execute the tool
        tool.execute(input).await
    }

    /// Get tool descriptions for all registered tools
    pub fn get_tool_descriptions(&self) -> Vec<ToolDescription> {
        self.tools
            .values()
            .map(|tool| ToolDescription {
                name: tool.name().to_string(),
                description: tool.description().to_string(),
                input_schema: tool.input_schema(),
            })
            .collect()
    }
}

impl Default for ToolManager {
    fn default() -> Self {
        Self::new()
    }
}

/// Tool description for API communication
#[derive(Debug, Clone)]
pub struct ToolDescription {
    pub name: String,
    pub description: String,
    pub input_schema: Value,
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::tools::FsReadTool;

    #[test]
    fn test_tool_registration() {
        let mut manager = ToolManager::new();
        let tool = Arc::new(FsReadTool);

        manager.register_tool(tool.clone());

        assert_eq!(manager.tool_names(), vec!["fs_read".to_string()]);
        assert!(manager.get_tool("fs_read").is_some());
        assert!(manager.get_tool("unknown").is_none());
    }

    #[test]
    fn test_permission_without_agent() {
        let manager = ToolManager::new();

        // Without an agent, default to Ask
        let permission = manager.check_permission("fs_read");
        assert!(permission.requires_confirmation());
    }
}
