import preview from '../../.storybook/preview'
import { expect } from 'storybook/test'
import { ChatTranscript } from './ChatTranscript'

const meta = preview.meta({
  component: ChatTranscript,
})

export const Empty = meta.story({
  args: { entries: [] },
  play: async ({ canvas }) => {
    const transcript = canvas.getByRole('region', { name: 'Chat transcript' })
    await expect(transcript).toBeEmptyDOMElement()
  },
})

export const Conversation = meta.story({
  args: {
    entries: [
      { role: 'user', content: 'Click the counter 3 times' },
      { role: 'assistant', content: 'Clicking the button 3 time(s).' },
    ],
  },
  play: async ({ canvas }) => {
    await expect(canvas.getByText(/Click the counter 3 times/)).toBeVisible()
    await expect(canvas.getByText(/Clicking the button 3 time\(s\)/)).toBeVisible()
  },
})

export const ErrorState = meta.story({
  name: 'Error',
  args: {
    entries: [{ role: 'error', content: 'Chat failed: Ollama is unavailable.' }],
  },
  play: async ({ canvas }) => {
    await expect(canvas.getByRole('alert')).toHaveTextContent('Ollama is unavailable')
  },
})
