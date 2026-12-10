# Code overview

Living map of this repo so later work can start here instead of re-reading every file. `python/` is interview-prep scratch and is not part of this app.

Last reviewed: 2026-12-09.

## What this project is

A small full-stack demo:

- **React + Vite** UI (`React/`) with a local click counter, Redis-backed counter buttons, and a chat box.
- **FastAPI** backend (`backend/`) that stores a counter in Redis, exposes the same counter over REST and GraphQL, and calls a local Ollama model that can ask the UI to click the local counter.
- **Redis 7** via Docker Compose, key `my_counter`, host port `6379`.

There is no shared package manager or monorepo config at the root. The frontend and backend are started separately.

## How to run

From the repo root, start Redis first. The backend expects it on `127.0.0.1:6379`.

```bash
docker compose up -d redis
```

```bash
cd backend
uvicorn main:app --reload
```

```bash
cd React
npm install
npm run dev
```

| Process | Default URL |
| --- | --- |
| Vite | `http://localhost:5173` |
| FastAPI | `http://localhost:8000` |
| GraphiQL | `http://localhost:8000/graphql` |
| Storybook | `npm run storybook` in `React/` → port `6006` |
| Redis | `localhost:6379` |

`README.md` at the root is the short runbook. `frontend-tool-calling.md` is a design note for the chat → tool-call → UI action pattern. The running backend uses Ollama model `qwen3-coder:30b`; that note still mentions smaller models such as `qwen2.5:7b`.

## Two counters

These do not share state. Each control changes only its own counter.

| Counter | Where it lives | What changes it |
| --- | --- | --- |
| Local count | `useState` in `React/src/App.tsx` | "Local count is N", and chat actions of type `CLICK_BUTTON` |
| Saved counter | Redis key `my_counter` | "Increment saved" and "Refresh saved", chat tools `get_saved_counter` and `increment_saved_counter`, GraphQL `counter` / `incrementCounter` |

## Request flow

```mermaid
flowchart LR
  UI["React App.tsx"]
  API["FastAPI main.py :8000"]
  Redis["Redis my_counter"]
  LLM["Ollama qwen3-coder:30b"]

  UI -->|"POST /chat"| API
  API --> LLM
  LLM -->|"tool calls"| API
  API -->|"get or increment"| Redis
  API -->|"tool result"| LLM
  API -->|"{ reply, actions, savedCounter? }"| UI
  UI -->|"CLICK_BUTTON adds to the local count"| UI

  UI -->|"GET/POST /api/counter"| API
  API --> Redis
  UI -->|"GraphQL /graphql"| API
```

The Vite dev server proxies `/api` and `/chat` to `http://localhost:8000` (`React/vite.config.ts`). The UI calls those relative paths. CORS on the API allows every origin.

### Chat contract

`POST /chat` body: `{ "messages": [{ "role": "user" | "assistant", "content": string }] }`. The last message must be a non-empty user turn. The frontend sends the successful transcript plus the new draft, and leaves error rows out of the payload.

Response: `{ "reply": string, "actions": [...], "savedCounter"?: number }`. An action is `{ "type": "CLICK_BUTTON", "times": number }` or `{ "type": "ERROR", "message": string }`. `savedCounter` is present only after a saved-counter tool succeeds, including when the value is `0`.

Tools live in `backend/registry.py`. `POST /chat` sends `tool_schemas()` to Ollama. A tool call is dispatched by name.

| Tool | Where it runs | Result |
| --- | --- | --- |
| `click_counter_button` | Browser, via `CLICK_BUTTON` | Required integer `times` of 0 or more. The reply becomes `Clicking the button N time(s).` A bad payload is an `ERROR` action and does not click. |
| `get_saved_counter` | Server, `counter.get_counter` | The tool result goes back to the model, which writes the final reply. |
| `increment_saved_counter` | Server, `counter.increment_counter` | Required integer `amount`. The new value is sent back to the model. |

Arguments may be a JSON object or a JSON string. Data-tool failures become an `ERROR` action and a tool result, so the model can explain them. The client applies only `CLICK_BUTTON`, through `React/src/uiActions.ts`. `ERROR` actions are extra transcript rows. A failed `/chat` or network error appends one error row and leaves the draft in the input. Empty input is ignored.

## Backend

Entry point: `backend/main.py`. `backend/requirements.txt` pins FastAPI, Strawberry, Pydantic, the `ollama` client, Redis, and Uvicorn. `redis` is imported by `counter.py` and `schema.py`.

| Route | Behavior |
| --- | --- |
| `POST /chat` | Ollama chat. Tools come from `registry.py`. Data tools run before the final reply. |
| `GET /api/counter` | Reads Redis through `counter.get_counter()`. |
| `POST /api/counter` | Body `{ "amount": number }`, default `1`. `INCRBY` via `counter.increment_counter`. |
| `GET /api/hello` | `{ "message": "hello world" }`. Nothing in the UI calls this. |
| `POST /graphql` | Strawberry schema. GraphiQL is enabled. |

`backend/counter.py` is the REST helper. `backend/schema.py` opens its own Redis client and does not import `counter.py`. Both use host `127.0.0.1`, port `6379`, db `0`, key `my_counter`. `INCRBY` is the write. A missing key reads as `0`.

GraphQL:

- Query `counter` → `{ value }`
- Mutation `incrementCounter(amount: Int = 1)` → `{ value }`

`counter.py` can also be run as a script: it prints the current value, increments by 1, and prints the new value.

## Frontend

Vite + React 18 + TypeScript. App code is under `React/src/`. Tailwind is listed in `package.json`, `React/src/index.css` still has `@tailwind` directives, and `React/tailwind.config.cjs` is a default content scan. `React/postcss.config.cjs` is empty, so Tailwind is not wired through PostCSS. Visible styling comes from `App.css` and `index.css` custom properties (light/dark via `prefers-color-scheme`).

| Path | Role |
| --- | --- |
| `React/index.html` | Mounts `#root`, loads `src/main.tsx`. Title is `react`. |
| `React/src/main.tsx` | `createRoot` + `StrictMode` around `App`. |
| `React/src/App.tsx` | The whole product UI: hero, three counter buttons, chat, Vite template docs/social links. Chat posts the transcript to `/chat` and renders `ChatTranscript`. |
| `React/src/hui/Button.tsx` | App button. Forwards `children`, `onClick`, `type`, `disabled`, `className`, `style` to `<button>`. Default export. |
| `React/src/hui/ChatTranscript.tsx` | Renders chat rows. An `error` row is an alert. Stories cover empty, a conversation, and a failure. |
| `React/src/hui/Counters.tsx` | Local count and saved counter, with separate buttons. Stories cover a loaded pair, the waiting value, and a saved-counter failure. |
| `React/src/uiActions.ts` | Maps `CLICK_BUTTON` onto the local click handler. Data tools are not handled here. |
| `React/src/hui/index.ts` | Re-exports that button. Comment points at `npm run storybook`. |
| `React/src/App.css`, `index.css` | Layout and theme tokens for the Vite starter shell. |
| `React/vite.config.ts` | React plugin and the unused `/api` proxy. |

`App.tsx` imports `./hui/Button`.

Scripts in `React/package.json`: `dev`, `build` (`tsc -b && vite build`), `lint` (oxlint), `preview`, `storybook`, `build-storybook`, `preview-storybook`.

## Storybook

Storybook 11 with `@storybook/react-vite`. Config: `React/.storybook/main.ts` and `preview.tsx`. Stories are picked up from `React/src/**/*.stories.*` and `*.mdx`. Addons: Chromatic, Vitest, a11y, docs. A previous config sits in `React/.storybook-backup/` and is not the active setup.

`React/src/stories/` is the Storybook example kit (Button, Header, Page, CSS, `Configure.mdx`). It is not imported by `App.tsx`.

There are two Button components:

- `React/src/hui/Button.tsx` — used by the app. Props are native button props plus `children`.
- `React/src/stories/Button.tsx` — Storybook sample. Props are `primary`, `backgroundColor`, `size`, `label`, `onClick`. Stories: `Button.stories.tsx`, plus `Header.stories.tsx` and `Page.stories.tsx`.

UI changes in this repo are expected to follow `AGENTS.md`: look up existing components, add or update stories, and use the `/ui-review` skill to view them in Storybook. Skill sources live in `.claude/skills/` and `.agents/skills/`.

## Other files outside `python/`

| Path | Role |
| --- | --- |
| `src/utils/fractionToDecimal.ts` | Standalone TypeScript helper. Converts a fraction to a decimal string and wraps a repeating sequence in parentheses (for example a repeating remainder). Not imported by `React/` or the backend. |
| `docker-compose.yml` | Single `redis:7-alpine` service, append-only, volume `redis_data`. |
| `frontend-tool-calling.md` | Explanation of the structured-action pattern. Treat `backend/main.py` and `React/src/App.tsx` as the implementation. |
| `skills-lock.json` | Lockfile for the Storybook agent skills. |

## Editing notes

- Add a tool by appending an entry to `ACTIONS` in `backend/registry.py`. UI actions return an `actions[]` entry and a handler in `React/src/uiActions.ts`. Data actions run in the registry and return text for the model. A bad payload returns an `ERROR` action. The model does not touch the DOM.
- The local count and the saved Redis counter stay separate. Local clicks and `CLICK_BUTTON` change only React state. Saved reads and increments go through `counter.py`. GraphQL still opens its own Redis client.
- REST and GraphQL each construct their own Redis client. Change host, port, db, or key in both places if those should stay aligned.
- New visible components belong in `React/src/` (the `hui/` button is the in-app primitive). Storybook examples in `src/stories/` are a separate kit.
- Do not treat `python/` as application code.
