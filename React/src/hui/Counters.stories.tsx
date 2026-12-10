import preview from '../../.storybook/preview'
import { expect, fn } from 'storybook/test'
import { Counters } from './Counters'

const meta = preview.meta({
  component: Counters,
  args: {
    localCount: 3,
    savedCount: 4,
    savedError: null,
    onLocalClick: fn(),
    onIncrementSaved: fn(),
    onRefreshSaved: fn(),
  },
})

export const Loaded = meta.story({
  play: async ({ canvas, userEvent, args }) => {
    await userEvent.click(canvas.getByRole('button', { name: 'Local count is 3' }))
    await userEvent.click(canvas.getByRole('button', { name: 'Increment saved' }))
    await userEvent.click(canvas.getByRole('button', { name: 'Refresh saved' }))
    await expect(args.onLocalClick).toHaveBeenCalled()
    await expect(args.onIncrementSaved).toHaveBeenCalled()
    await expect(args.onRefreshSaved).toHaveBeenCalled()
  },
})

export const Waiting = meta.story({
  args: { savedCount: null },
  play: async ({ canvas }) => {
    await expect(canvas.getByText('Saved counter: …')).toBeVisible()
  },
})

export const SavedUnavailable = meta.story({
  args: { savedCount: null, savedError: 'Saved counter is unavailable.' },
  play: async ({ canvas }) => {
    await expect(canvas.getByRole('alert')).toHaveTextContent('Saved counter is unavailable')
  },
})
