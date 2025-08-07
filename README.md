# Loup-Garou AI Game

A complete implementation of the classic Werewolf (Loup-Garou) game with AI agents that can play autonomously using the OpenRouter API and qwen/qwq-32b:free model.

## Project Overview

This project consists of three main components:

1. **Game Backend**: Python-based game logic with AI agents
2. **API Server**: Flask REST API for game management
3. **Frontend Interface**: React-based web interface for visualization

## Features

- **AI Agents**: Intelligent agents for each role (Werewolves, Seer, Witch, Villagers, etc.)
- **Real-time Visualization**: Live updates of game state, discussions, and voting
- **Role-based Gameplay**: Complete implementation of all classic Loup-Garou roles
- **Natural Language Processing**: Agents communicate using natural language via LLM
- **Web Interface**: Modern, responsive UI built with React and Tailwind CSS

## Architecture

### Backend Components

- `loup_garou.py`: Original game logic from the analyzed repository
- `agent.py`: AI agent classes with OpenRouter API integration
- `game_controller.py`: Game flow management and agent coordination
- `src/routes/game.py`: Flask API endpoints for game management

### Frontend Components

- React application with real-time polling
- Components for player status, discussion, voting, and events
- Responsive design with Tailwind CSS and shadcn/ui components

## Installation and Setup

### Prerequisites

- Python 3.11+
- Node.js 20+
- OpenRouter API key (provided: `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`)

### Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd loup-garou-backend
   ```

2. Activate the virtual environment:
   ```bash
   source venv/bin/activate
   ```

3. Install dependencies (already done):
   ```bash
   pip install -r requirements.txt
   ```

4. Start the Flask server:
   ```bash
   python src/main.py
   ```

The backend will be available at `http://localhost:5000`

### Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd loup-garou-frontend
   ```

2. Start the development server:
   ```bash
   pnpm run dev --host
   ```

The frontend will be available at `http://localhost:5173`

## Usage

1. **Start the Backend**: Run the Flask server as described above
2. **Start the Frontend**: Run the React development server
3. **Open the Game**: Navigate to `http://localhost:5173` in your browser
4. **Start a Game**: Click "Start New Game" to begin a new game with AI agents
5. **Watch the Game**: Observe as AI agents discuss, vote, and use their special abilities

## Game Flow

1. **Setup Phase**: Roles are assigned to 7 AI agents
2. **Night Phase**: Special roles (Seer, Werewolves, Witch) perform their actions
3. **Day Phase**: All players discuss and vote to eliminate someone
4. **Win Condition**: Game continues until either all werewolves are eliminated (villagers win) or werewolves equal/outnumber villagers (werewolves win)

## AI Agent Roles

- **Werewolves (Loups)**: Coordinate to eliminate villagers at night
- **Seer (Voyante)**: Investigates one player each night to learn their role
- **Witch (Sorcière)**: Has healing and poison potions (one use each)
- **Villagers (Villageois)**: Try to identify and eliminate werewolves
- **Hunter (Chasseur)**: If eliminated, can take one player with them
- **Cupid (Cupidon)**: Creates lovers on the first night
- **Scapegoat (Bouc Émissaire)**: Dies if there's a voting tie

## API Endpoints

- `POST /api/game/start`: Start a new game
- `GET /api/game/status`: Get current game state
- `GET /api/game/events`: Get recent game events
- `GET /api/game/players`: Get player information
- `GET /api/game/discussion`: Get discussion messages
- `GET /api/game/votes`: Get voting information
- `POST /api/game/reset`: Reset/stop current game
- `GET /api/game/health`: Health check

## Technical Details

### AI Agent Decision Making

Agents use the OpenRouter API with the qwen/qwq-32b:free model to make decisions. Each agent:

1. Maintains internal state about the game
2. Receives updates about game events
3. Uses LLM to generate natural language responses and make strategic decisions
4. Has role-specific objectives and behaviors

### Rate Limiting and Fallbacks

The system includes fallback responses when the API is rate-limited, ensuring the game continues even if LLM calls fail.

### Real-time Updates

The frontend polls the backend every 2 seconds to provide real-time updates of the game state.

## Files Structure

```
/home/ubuntu/
├── loup-garou-backend/          # Flask backend
│   ├── src/
│   │   ├── main.py             # Flask application entry point
│   │   └── routes/
│   │       └── game.py         # Game API endpoints
│   ├── agent.py                # AI agent classes
│   ├── game_controller.py      # Game flow management
│   ├── loup_garou.py          # Original game logic
│   └── requirements.txt        # Python dependencies
├── loup-garou-frontend/         # React frontend
│   ├── src/
│   │   ├── App.jsx            # Main application component
│   │   └── components/
│   │       └── GameInterface.jsx # Game interface component
│   └── package.json           # Node.js dependencies
├── agent_architecture.md       # AI agent design document
└── README.md                  # This file
```

## Analysis Summary

The original Loup-Garou backend provided a solid foundation with:

- Complete role implementation
- Game state management
- Turn-based flow control
- Discord bot integration (adapted for our API)

Key enhancements made:

1. **AI Agent Integration**: Created intelligent agents that can play autonomously
2. **API Layer**: Added REST API for frontend communication
3. **Modern Frontend**: Built responsive web interface
4. **Real-time Updates**: Implemented live game state synchronization
5. **Natural Language**: Agents communicate using natural language via LLM

## Future Enhancements

- Add more sophisticated AI strategies
- Implement game replay functionality
- Add support for human players alongside AI agents
- Enhance the UI with animations and sound effects
- Add game statistics and analytics

## Troubleshooting

- **API Rate Limits**: The system includes fallback responses when OpenRouter API is rate-limited
- **Connection Issues**: Check that both backend (port 5000) and frontend (port 5173) are running
- **Game Not Starting**: Check backend logs for any errors in game initialization

## License

This project builds upon the original Loup-Garou implementation and adds AI agent capabilities and modern web interface.

