// src/app/services/api.ts
const API_BASE_URL = 'http://localhost:8000'; // Make sure this matches your backend

export interface ChatResponse {
  answer: string;
  sources?: any[];
  intent?: string;
  model_used?: string;
  session_id?: string;
}

export async function createSession(): Promise<string> {
  const res = await fetch(`${API_BASE_URL}/chat/session`, { method: 'POST' });
  if (!res.ok) throw new Error('Failed to create session');
  const data = await res.json();
  return data.session_id;
}

export async function fetchVoiceToken(): Promise<{ token: string; url: string }> {
  const res = await fetch(`${API_BASE_URL}/voice/token`, { 
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({})
  });
  if (!res.ok) throw new Error('Failed to get voice token');
  const data = await res.json();
  return { token: data.token, url: data.livekit_url };
}

export async function checkVoiceHealth(): Promise<boolean> {
  try {
    const res = await fetch(`${API_BASE_URL}/voice/health`);
    const data = await res.json();
    return data.enabled === true;
  } catch (e) {
    return false;
  }
}

// Helper to handle Server-Sent Events for streaming chat
export function streamChat(
  message: string,
  sessionId: string | null,
  onToken: (token: string) => void,
  onDone: () => void,
  onError: (error: any) => void
) {
  const controller = new AbortController();
  
  fetch(`${API_BASE_URL}/chat/stream`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message, session_id: sessionId, book_filter: null, source_filter: null }),
    signal: controller.signal
  }).then(async (response) => {
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    const reader = response.body?.getReader();
    const decoder = new TextDecoder('utf-8');

    if (!reader) throw new Error('No reader available');

    let buffer = '';
    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split('\n\n');
      buffer = lines.pop() || ''; // Keep the last incomplete part

      for (const line of lines) {
        if (line.startsWith('data: ')) {
          const data = line.slice(6);
          if (data === '[DONE]') {
            onDone();
            return;
          } else {
            onToken(data);
          }
        }
      }
    }
  }).catch(err => {
    if (err.name === 'AbortError') return;
    onError(err);
  });

  return controller;
}
