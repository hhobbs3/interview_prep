import { useEffect, useState } from 'react'
import heroImg from './assets/hero.png'
import reactLogo from './assets/react.svg'
import viteLogo from './assets/vite.svg'
import './App.css'
import Button from './hui/Button'
import { ChatTranscript, type TranscriptEntry } from './hui/ChatTranscript'
import { Counters } from './hui/Counters'
import { applyUiActions, type UiAction } from './uiActions'

function chatFailureMessage(body: unknown, fallback: string) {
  if (body && typeof body === 'object' && 'detail' in body) {
    const detail = (body as { detail: unknown }).detail
    if (typeof detail === 'string' && detail.trim()) return detail
  }
  return fallback
}

function App() {
  const [localCount, setLocalCount] = useState(0)
  const [savedCount, setSavedCount] = useState<number | null>(null)
  const [savedError, setSavedError] = useState<string | null>(null)
  const handleButtonClick = (times: number = 1) => setLocalCount((prev) => prev + times)
  const refreshSaved = async () => {
    try {
      const res = await fetch('/api/counter')
      const data = await res.json()
      if (!res.ok || typeof data.counter !== 'number') {
        throw new Error('Saved counter is unavailable.')
      }
      setSavedCount(data.counter)
      setSavedError(null)
    } catch (error) {
      setSavedError(error instanceof Error ? error.message : 'Saved counter is unavailable.')
    }
  }
  const incrementSaved = async () => {
    try {
      const res = await fetch('/api/counter', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ amount: 1 }),
      })
      const data = await res.json()
      if (!res.ok || typeof data.counter !== 'number') {
        throw new Error('Saved counter is unavailable.')
      }
      setSavedCount(data.counter)
      setSavedError(null)
    } catch (error) {
      setSavedError(error instanceof Error ? error.message : 'Saved counter is unavailable.')
    }
  }
  useEffect(() => {
    void refreshSaved()
  }, [])
  const [messages, setMessages] = useState<TranscriptEntry[]>([])
  const [input, setInput] = useState('')
  const [sending, setSending] = useState(false)
  const sendMessage = async () => {
    const draft = input.trim()
    if (!draft || sending) return
    const history = messages
      .filter((entry) => entry.role === 'user' || entry.role === 'assistant')
      .map((entry) => ({ role: entry.role, content: entry.content }))
    setSending(true)
    try {
      const res = await fetch('/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ messages: [...history, { role: 'user', content: draft }] }),
      })
      const body: unknown = await res.json().catch(() => null)
      if (!res.ok || !body || typeof body !== 'object') {
        setMessages((prev) => [
          ...prev,
          { role: 'error', content: `Chat failed: ${chatFailureMessage(body, res.statusText || 'request failed')}` },
        ])
        return
      }
      const data = body as {
        reply?: string
        actions?: UiAction[]
        savedCounter?: number
      }
      applyUiActions(data.actions ?? [], { clickButton: handleButtonClick })
      if (typeof data.savedCounter === 'number') {
        setSavedCount(data.savedCounter)
        setSavedError(null)
      }
      const errors = (data.actions ?? []).filter((action) => action.type === 'ERROR' && action.message)
      setMessages((prev) => [
        ...prev,
        { role: 'user', content: draft },
        { role: 'assistant', content: data.reply ?? '' },
        ...errors.map((action) => ({ role: 'error' as const, content: action.message as string })),
      ])
      setInput('')
    } catch (error) {
      const message = error instanceof Error ? error.message : 'request failed'
      setMessages((prev) => [...prev, { role: 'error', content: `Chat failed: ${message}` }])
    } finally {
      setSending(false)
    }
  }

  return (
    <>
      <section id="center">
        <div className="hero">
          <img src={heroImg} className="base" width="170" height="179" alt="" />
          <img src={reactLogo} className="framework" alt="React logo" />
          <img src={viteLogo} className="vite" alt="Vite logo" />
        </div>
        <div>
          <h1>Get started</h1>
          <p>
            Edit <code>src/App.tsx</code> and save to test <code>HMR</code>
          </p>
        </div>
        <Counters
          localCount={localCount}
          savedCount={savedCount}
          savedError={savedError}
          onLocalClick={() => handleButtonClick()}
          onIncrementSaved={() => void incrementSaved()}
          onRefreshSaved={() => void refreshSaved()}
        />
      </section>
        <section id="chat-ui">
          <div>
            <h2>Chat with AI</h2>
            <ChatTranscript entries={messages} />
            <input
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Enter') sendMessage()
              }}
              placeholder="Type a message"
              aria-label="Message"
            />
            <Button onClick={sendMessage} disabled={sending}>Send</Button>
          </div>
        </section>


      <div className="ticks"></div>

      <section id="next-steps">
        <div id="docs">
          <svg className="icon" role="presentation" aria-hidden="true">
            <use href="/icons.svg#documentation-icon"></use>
          </svg>
          <h2>Documentation</h2>
          <p>Your questions, answered</p>
          <ul>
            <li>
              <a href="https://vite.dev/" target="_blank">
                <img className="logo" src={viteLogo} alt="" />
                Explore Vite
              </a>
            </li>
            <li>
              <a href="https://react.dev/" target="_blank">
                <img className="button-icon" src={reactLogo} alt="" />
                Learn more
              </a>
            </li>
          </ul>
        </div>
        <div id="social">
          <svg className="icon" role="presentation" aria-hidden="true">
            <use href="/icons.svg#social-icon"></use>
          </svg>
          <h2>Connect with us</h2>
          <p>Join the Vite community</p>
          <ul>
            <li>
              <a href="https://github.com/vitejs/vite" target="_blank">
                <svg
                  className="button-icon"
                  role="presentation"
                  aria-hidden="true"
                >
                  <use href="/icons.svg#github-icon"></use>
                </svg>
                GitHub
              </a>
            </li>
            <li>
              <a href="https://chat.vite.dev/" target="_blank">
                <svg
                  className="button-icon"
                  role="presentation"
                  aria-hidden="true"
                >
                  <use href="/icons.svg#discord-icon"></use>
                </svg>
                Discord
              </a>
            </li>
            <li>
              <a href="https://x.com/vite_js" target="_blank">
                <svg
                  className="button-icon"
                  role="presentation"
                  aria-hidden="true"
                >
                  <use href="/icons.svg#x-icon"></use>
                </svg>
                X.com
              </a>
            </li>
            <li>
              <a href="https://bsky.app/profile/vite.dev" target="_blank">
                <svg
                  className="button-icon"
                  role="presentation"
                  aria-hidden="true"
                >
                  <use href="/icons.svg#bluesky-icon"></use>
                </svg>
                Bluesky
              </a>
            </li>
          </ul>
        </div>
      </section>

      <div className="ticks"></div>
      <section id="spacer"></section>
    </>
  )
}

export default App
