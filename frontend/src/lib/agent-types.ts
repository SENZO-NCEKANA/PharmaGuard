export type ChatRole = 'user' | 'assistant';

export interface ChatMessage {
  role: ChatRole;
  content: string;
}

export type AgentMode = 'openai' | 'gemini' | 'demo';

export interface AgentChatResponse {
  reply: string;
  mode: AgentMode;
}

export interface AgentStatusResponse {
  available: boolean;
  mode: AgentMode;
  model: string | null;
}
