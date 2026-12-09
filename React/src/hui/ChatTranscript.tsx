import './ChatTranscript.css'

export type TranscriptEntry = {
  role: 'user' | 'assistant' | 'error'
  content: string
}

const label: Record<TranscriptEntry['role'], string> = {
  user: 'You',
  assistant: 'AI',
  error: 'Error',
}

export function ChatTranscript({ entries }: { entries: TranscriptEntry[] }) {
  return (
    <div
      className="chat-transcript"
      role="region"
      aria-live="polite"
      aria-label="Chat transcript"
    >
      {entries.map((entry, index) => (
        <p
          key={index}
          className={entry.role === 'error' ? 'chat-error' : undefined}
          role={entry.role === 'error' ? 'alert' : undefined}
        >
          <strong>{label[entry.role]}:</strong> {entry.content}
        </p>
      ))}
    </div>
  )
}
