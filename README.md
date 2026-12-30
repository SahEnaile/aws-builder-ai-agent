# AWS Builder AI Agent V3

An AI-powered learning assistant built with Python, Playwright, Ollama (Qwen 2.5 3B), SQLite, and PySide6.

The agent discovers technical articles on the AWS Builder Center homepage, checks the local interaction history, and displays an iOS-inspired approval notification. Once approved, it generates a contextual comment draft in English and automatically inserts it into the comment editor.

Likes and comments are submitted manually after human review. No automatic submission is performed. This application must be used in compliance with the platform's terms and policies.

## Linux with Docker Compose

### Prerequisites

- Docker
- Docker Compose
- X11 or XWayland graphical environment
- A valid Xauthority file
- Internet connection

The container requires access to your graphical display server. Only execute trusted images and source code.

Do not use `xhost +` or share the `.browser-session` directory, as it contains authenticated session data.

The application uses CPU-based inference by default.

### Installation and Setup

From the project root directory, execute:

```bash
mkdir -p data .browser-session

export HOST_UID=$(id -u)
export HOST_GID=$(id -g)
export XAUTHORITY="${XAUTHORITY:-$HOME/.Xauthority}"

test -f "$XAUTHORITY" && echo 'Xauthority file found'

docker compose build
docker compose up -d ollama
docker compose exec ollama ollama pull qwen2.5:3b
```

If the Xauthority file does not exist, identify the authentication file associated with your X11 or XWayland session before proceeding. Do not create an empty file.

This configuration does not support native Wayland-only environments. Use an X11/XWayland session or run the application natively.

### Testing the Desktop Notification

To validate the graphical notification independently, execute:

```bash
docker compose run --rm --no-deps app python -m src.adapters.notification
```

### Authentication

Perform the initial authentication manually:

```bash
docker compose run --rm app python -m src.main --login
```

This step is required during the initial setup. Later, if the agent cannot confirm the session, it opens a window asking you to sign in again in the browser, before touching any article.

### Running the Agent

To start the article discovery and analysis workflow:

```bash
docker compose run --rm app
```

Alternatively, provide a specific article URL:

```bash
docker compose run --rm app python -m src.main --url 'https://builder.aws.com/content/ID/TITLE'
```

Once the article is approved through the desktop notification, the local LLM generates a contextual comment draft.

Review the generated content and manually submit it through the browser if desired.

A final window provides the following options:

- **Já publiquei** — Mark the article as reviewed.
- **Ignorar** — Mark the article as skipped.
- **Depois** — Exit without recording the article.

Do not close the browser before completing this step.

Articles that cannot be read, or whose comment state cannot be identified, are recorded as `failed` and the agent moves on to the next candidate. They are retried in later runs, after new articles.

## Daily Schedule

A systemd user timer runs the agent every day at 09:00:

```bash
./infrastructure/scheduling/install.sh
```

The agent needs a graphical session. If the computer is off, suspended or logged out at 09:00, it runs once as soon as the session is available again.

```bash
systemctl --user list-timers aws-builder-agent.timer   # Next run
journalctl --user -u aws-builder-agent.service         # Output
systemctl --user disable --now aws-builder-agent.timer # Turn off
```

If a scheduled run fails, a desktop notification is shown.

Rebuild the image after changing the code, and run the installer again if the project folder moves.

## Code Structure

Dependencies point inwards: `adapters` → `application` → `domain`.

- `src/domain/` — Articles, review status and rejection reasons. No I/O.
- `src/application/` — Use cases (queue, selection, comment review) and the ports they depend on.
- `src/adapters/` — Playwright, SQLite, Ollama and Qt implementations of the ports.
- `src/settings.py` — Paths and environment variables.
- `src/main.py` — Command line and wiring.

## Testing

Run the automated unit tests using:

```bash
docker compose run --rm --no-deps app python -m pytest -q
```

## Current Limitations

- **Local interaction history:** The application does not retrieve the complete history of previous likes and comments associated with the AWS account.

- **Browser automation:** Browser selectors and authenticated session behavior require further validation against the live platform. If the comment editor cannot be uniquely identified, the agent stops the automated insertion process. Configure `COMMENT_SELECTOR` after inspecting the page when necessary.

- **Desktop notifications:** The approval interface is a custom Qt window rather than a native Linux notification center integration. Window positioning may vary depending on the desktop compositor.

- **Scheduling:** Scheduled runs require an active graphical session and wait for a person to approve the article.

- **Concurrency:** Multiple instances must not run simultaneously while sharing the same Chromium browser profile.

- **Test coverage:** Unit tests do not validate Docker infrastructure, graphical rendering, live Ollama inference, or authenticated interactions with the AWS Builder Center.