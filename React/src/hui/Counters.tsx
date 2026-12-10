import Button from './Button'
import './Counters.css'

export type CountersProps = {
  localCount: number
  savedCount: number | null
  savedError: string | null
  onLocalClick: () => void
  onIncrementSaved: () => void
  onRefreshSaved: () => void
}

export function Counters({
  localCount,
  savedCount,
  savedError,
  onLocalClick,
  onIncrementSaved,
  onRefreshSaved,
}: CountersProps) {
  const savedLabel = savedCount === null ? '…' : String(savedCount)
  return (
    <div className="counters">
      <Button className="counter" onClick={onLocalClick}>
        Local count is {localCount}
      </Button>
      <p>Saved counter: {savedLabel}</p>
      {savedError ? <p role="alert">{savedError}</p> : null}
      <Button className="counter" onClick={onIncrementSaved}>
        Increment saved
      </Button>
      <Button className="counter" onClick={onRefreshSaved}>
        Refresh saved
      </Button>
    </div>
  )
}
