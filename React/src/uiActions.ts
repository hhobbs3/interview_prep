export type UiAction = {
  type?: string
  times?: number
  message?: string
}

type UiHandlers = {
  clickButton: (times: number) => void
}

const uiActionHandlers: Record<string, (action: UiAction, handlers: UiHandlers) => void> = {
  CLICK_BUTTON: (action, handlers) => {
    if (typeof action.times === 'number') handlers.clickButton(action.times)
  },
}

export function applyUiActions(actions: UiAction[], handlers: UiHandlers) {
  for (const action of actions) {
    const run = action.type ? uiActionHandlers[action.type] : undefined
    if (run) run(action, handlers)
  }
}
