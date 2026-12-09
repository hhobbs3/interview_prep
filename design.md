I want to create an app using the bones of the current app to make a general framework for LLM enabled apps.

# What that means

Our app should have a range of basic functionalities that are common. 
* Authentification, Authorization, user profiles, multi tenancy
* CRUD, flexible views, rich text and media handling, import export
* Global Search & Command Palette, Filtering, Sorting, & Pagination, Dashboards
* Notifications, comments and mentions, real time presence and sync, sharing and permissions
* Settings and configuration, audit logs and history, webhooks and integrations, rule based automation
* An LLM capable of interacting with any of these features.

I want this to be something of a tech demo that could then be modified for a specific usecase and user. The user should be able to do anything with the LLM, meaning it will need hooks in everything.

We should probably do this stepwise and focus on one thing at a time. Maybe lets start with just an opencode LLM chat functionality and we can build around it to ensure at each step the LLM and the user can do everything.

---

# Review

The direction is sound. A small app where every user action is also a model action is a real demo, and the repo already has the seed: `POST /chat` returns `{ reply, actions }`, and React runs `CLICK_BUTTON` through the same click handler as the button.

The bullet list above is a product platform (documents, identity, collaboration, integrations, and an agent runtime). The running app is a Vite page, a Redis counter exposed twice (REST and GraphQL), and one Ollama tool. Building the list as specified would not stay a demo, and a general framework written before a second feature exists will be shaped around the counter.

Treat the list as the catalog to grow into. Each pull request below adds one capability to one resource, and wires it through the same action path the chat already uses. A later use case keeps that path and replaces the resource.

## Decisions this plan assumes

- **Stay on the current stack.** React + Vite, FastAPI, and the local Ollama chat loop. Add SQLite when the first real records appear. Redis and GraphQL stay as they are until a pull request has a reason to touch them.
- **One action registry is the framework.** A capability is a name, a JSON schema, a description, and a handler. The chat builds its tool list from the registry. Buttons and the command palette call the same handlers. New features register an action. They do not grow a second tool list inside `main.py`.
- **The model runs data actions on the server.** Creating or updating a record happens in the request, then the tool result goes back to the model so it can talk about what it did. The browser only applies UI actions (scroll, focus, open a record, change a filter). The current click tool is a UI action and can stay that way.
- **One sample resource until the pattern repeats.** A note (title, body, timestamps) is enough to exercise list, create, update, delete, search, sort, and pagination. A second resource is how you learn what belongs in the framework. Flexible views, dashboards, and a view builder wait until that second resource.
- **Identity comes after the records work without it.** The demo can show the agent loop with a single implicit user. Login, profiles, sharing, and tenancy are separate later pull requests so they do not block the loop.
- **Chat stays the in-app assistant.** "Opencode" is read as opening up this chat and growing tools around it. The OpenCode coding agent is a terminal/repo agent. Pulling that runtime in would demo a different product than an app the model can operate. Keep Ollama and the `{ reply, actions }` contract.
- **Ship the app you have before widening it.** `App.tsx` imports `./hui/Button/Button` while the file is `React/src/hui/Button.tsx`. Chat has no error UI, sends a single user turn, and turns a bad tool payload into "click once." Fix that in the first chunk so later tools have a loop worth extending.

## What to postpone

These stay in the catalog. They are not part of the first demo, because each one is its own product surface:

- Multi-tenancy, a permission matrix, and realtime presence or sync
- A flexible view builder and a general dashboard system
- A plugin or integration framework (one webhook is enough to show the idea)
- A workflow builder (one "when / then" rule that calls an existing action is enough)
- Media beyond a single file attached to a note
- Replacing REST with GraphQL, or keeping both in sync on purpose

# Pull requests

Each chunk should leave the app runnable: chat still answers, and every new control works from the screen and from a sentence in chat. UI work follows `AGENTS.md` (reuse `hui` components, add stories, then `/ui-review`).

## PR 1 — Chat loop you can trust

Make the existing assistant reliable before adding tools.

- Fix the Button import so the page renders.
- Add a `backend/requirements.txt` for the imports `main.py` already uses.
- Send the visible transcript back to Ollama so the next turn has context.
- Show a failure in the transcript when `/chat` or Ollama errors. Leave the draft text in the input.
- If a tool call is malformed, return an error action the UI can show. Keep the successful `CLICK_BUTTON` path.
- Point the frontend at one API origin (the Vite `/api` proxy or a single base URL).

**Done when:** a multi-turn conversation survives a failed request, and "click the counter 3 times" still clicks it.

**Leaves out:** new tools, persistence changes, layout redesign.

## PR 2 — Action registry, and one shared counter

Turn the hardcoded tool list into the extension point, using only behavior the app already has.

- Move tool schema and handling into a registry module. `POST /chat` reads tools from it.
- Register `click_counter_button` unchanged.
- Register read and increment of the Redis counter. Those handlers run on the server and send the tool result back to the model for a final reply.
- Add a small client dispatch map for UI actions only. Data actions do not need a matching click in `App.tsx`.
- Give the user explicit local-counter and Redis-counter controls so a chat command and a button change the same value.

**Done when:** "what is the saved counter?" and "increment the saved counter by 2" work in chat and match the buttons, and adding a tool means adding a registry entry.

**Leaves out:** a new database, auth, and deleting GraphQL. GraphQL can keep its own Redis client until a later cleanup.

## PR 3 — Notes, the first real resource

Introduce the object the rest of the catalog hangs on.

- SQLite in the backend, with a `notes` table: id, title, body, created_at, updated_at.
- REST: list (offset, limit, sort, a single text query), create, get, update, delete.
- A notes screen: list, editor, and those controls. Retire the Vite starter hero from the main layout. Keep the counter page reachable so PR 2 still has a home, or fold the counter in beside notes if the layout is still one page.
- Registry entries for each note operation. The model lists and edits notes through them. The form uses the same functions.
- Storybook coverage for the new notes UI pieces.

**Done when:** a person and the model can create, find, edit, and delete a note, and a restart keeps the notes.

**Leaves out:** rich text, uploads, accounts, and a second entity.

## PR 4 — Find and run things from one place

Add search and a command palette on top of notes and the registry.

- Note list search uses the list endpoint's text query. Sort and page size are visible controls and match the query params.
- A command palette (keyboard shortcut) lists registry actions and runs them. Note-targeted commands ask for the target the handler needs.
- A tiny summary on the notes screen: count of notes, and the latest update time. That is the dashboard for this demo.

**Done when:** the palette and the chat can both create a note and jump to an existing one, and the list can be filtered and paged without a new API.

**Leaves out:** saved views, custom columns, and charts.

## PR 5 — Body content, one attachment, import and export

Make a note feel like a document without building a content system.

- Store the body as Markdown and render it in the reader.
- Allow one file on a note, stored on local disk, with a size cap and a safe content type. Download it back through the API.
- Export notes as a JSON file and as Markdown. Import that same JSON back into new notes.
- Register tools for set-body, attach, export, and import. Import from chat can accept a small pasted payload. File picking stays a UI action that calls the same import handler.

**Done when:** a note round-trips through Markdown and JSON, and an image or text file survives a restart.

**Leaves out:** a full editor framework, galleries, and arbitrary MIME handling.

## PR 6 — A single user

Put a person on the actions the registry already records.

- Session login with a username and password stored for the demo (hashed). One settings screen for display name and password.
- `created_by` on notes. Existing rows belong to the first user.
- The chat request runs as the logged-in user. Registry handlers receive that user.
- Logged-out visitors can see the login screen. The notes API rejects anonymous calls.

**Done when:** two browser profiles keep separate sessions, notes show who wrote them, and the model only acts while a session exists.

**Leaves out:** organizations, invites, roles, and OAuth.

## PR 7 — Share a note

Add permissions as a check inside the registry, so the model cannot bypass the screen.

- A note is private to its owner. The owner can add another user by username as a viewer or an editor.
- List, get, update, delete, and attachment routes all use that check. Viewers cannot mutate.
- Chat tools pass through the same check and the reply explains a refusal.

**Done when:** an editor and the model-as-editor can change a shared note, and a viewer gets a refusal from both the form and the chat.

**Leaves out:** teams, link sharing, and field-level rules.

## PR 8 — Comments

Collaboration on the note, still without live sync.

- Comments on a note, with an author and a timestamp. `@username` stores a mention.
- The mentioned user gets an item in an in-app notification list. Opening it marks it read and routes to the note.
- Tools: add comment, list comments, list my notifications.

**Done when:** a comment from the form and a comment from chat show up the same way, and a mention produces one notification.

**Leaves out:** websockets, presence, typing indicators, and email.

## PR 9 — Audit log and settings

Record what the registry already does.

- Each handler writes one row: actor, action name, target id, timestamp, success or failure. Do this in the registry, not in each feature.
- A settings page lists the log, filterable by action name.
- A tool returns the recent log for the current user, and refuses other users' rows.

**Done when:** a chat edit and a form edit both appear in the log with the same action name.

**Leaves out:** diff history of the note body, and log export.

## PR 10 — One webhook and one rule

Show integrations and automation as callers of the registry.

- Settings: a single URL notified when a note is created. The payload is a fixed JSON shape. Delivery failure is stored and visible. Retries are a fixed small count.
- Settings: one rule, "when a note title contains this text, add this comment." The rule runs the existing add-comment action.
- Tools can set the webhook URL and the rule text, subject to the same settings permission as the page (owner of the demo install, which is any logged-in user until tenancy exists).

**Done when:** creating a note from chat fires the webhook, and a matching title gets the comment without extra UI code.

**Leaves out:** a rule builder, subscriptions to arbitrary events, and inbound integrations.

## After these ten

The demo can be pointed at a use case by swapping notes for that use case's records and registering the extra actions. Multi-tenancy, live sync, and a real view system are justified only when that use case needs them. Update `overview.md` at the end of any pull request that changes routes, state, or the chat contract.
