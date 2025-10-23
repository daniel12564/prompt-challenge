# Django Prompt Service

A Django REST API service that provides prompt processing with LLM integration and similarity search.

## Features

- **Token-based Authentication**: Secure API access with user registration and login.
- **Prompt Processing**: A `POST` endpoint to process prompts using OpenAI GPT models.
- **WebSocket Support**: Real-time prompt processing for immediate feedback.
- **Similarity Search**: A `GET` endpoint to find similar prompts using ChromaDB-powered vector embeddings.
- **User Management**: A complete user registration and authentication system.
- **Containerized**: Fully containerized with Docker for easy setup and deployment.

## Prerequisites

- Docker
- Docker Compose

## Getting Started

1.  **Clone the repository:**
    ```bash
    git clone <repository-url>
    cd challenge
    ```

2.  **Set up environment variables:**
    Copy the example environment file and fill in your details.
    ```bash
    cp env.example .env
    ```
    You will need to add your `OPENAI_API_KEY` in the `.env` file.

3.  **Build and run the services:**
    This command will build the Docker images and start all the services (web, postgres, redis, chromadb) in the background.
    ```bash
    make up
    ```

4.  **Run initial setup:**
    This command runs database migrations and creates a superuser for you.
    ```bash
    make setup
    ```


The API will be available at `http://localhost:8000/`.

## Makefile Commands

The `Makefile` includes several commands to simplify development:

| Command        | Description                                               |
| -------------- | --------------------------------------------------------- |
| `make up`      | Start all services in detached mode.                      |
| `make down`    | Stop and remove all services.                             |
| `make logs`    | View the logs of all running services.                    |
| `make test`    | Run the test suite.                                       |
| `make setup`   | Run initial setup (migrations and createsuperuser).       |

## API Endpoints

### Authentication
- `POST /auth/register/` - Register a new user
- `POST /auth/login/` - Login and get authentication token

### Prompts
- `POST /prompts/` - Create a new prompt and get LLM response
- `POST /prompts/stream/` - Process prompt via WebSocket
- `GET /prompts/similar/?query=<text>` - Find similar prompts

### WebSocket
- `ws://localhost:8000/ws/prompts/?token=<token>` - Real-time prompt processing

## How to test

Templates were added to allow for manual testing of all features through a simple web interface. After starting the application with `make up`, you can use the following pages:

### 1. Login/Register User

-   **Register**: If you don't have a user, navigate to `http://127.0.0.1:8000/challenge/register/` to create a new account.
-   **Login**: If you already have a user, go to `http://127.0.0.1:8000/challenge/login/` to log in.

### 2. Create a Prompt

Once logged in, go to `http://127.0.0.1:8000/challenge/prompts/`. Here you can:
-   Input your question in the text area.
-   Click the "Send prompt" button to have the server process it.
-   Optionally, check the box to receive the response via WebSocket for real-time streaming.

### 3. Find Similar Prompts

Once logged in, go to `http://127.0.0.1:8000/challenge/similar/`. On this page, you can input a query, and it will list all prompts that have a similarity of 50% or greater.

## Project Structure

```
challenge/
├── authentication/          # User authentication app
│   ├── views.py            # Registration and login views
│   ├── serializers.py      # User serializers
│   └── urls.py            # Authentication URLs
├── prompts/                # Main prompts app
│   ├── services            # LLM and vector similarity services
│   ├── models.py          # Prompt model with embeddings
│   ├── views.py           # Prompt processing and similarity views
│   ├── serializers.py     # Prompt serializers
│   └── urls.py           # Prompt URLs
├── challenge/             # Django project settings
│   ├── settings.py       # Main settings with DRF config
│   └── urls.py          # Main URL configuration
└── requirements.txt      # Python dependencies
```

## Technologies Used

-   **Backend**: Django, Django REST Framework, Channels
-   **Database**: PostgreSQL
-   **Cache**: Redis
-   **Vector DB**: ChromaDB
-   **AI**: OpenAI API, Sentence Transformers
-   **Containerization**: Docker, Docker Compose
