import React, { useState, useEffect } from 'react';
import { Button } from './ui/button';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Badge } from './ui/badge';
import { Separator } from './ui/separator';
import { ScrollArea } from './ui/scroll-area';

const GameInterface = () => {
  const [gameState, setGameState] = useState(null);
  const [players, setPlayers] = useState([]);
  const [discussion, setDiscussion] = useState([]);
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const API_BASE = 'http://localhost:5000/api';

  // Fetch game status
  const fetchGameStatus = async () => {
    try {
      const response = await fetch(`${API_BASE}/game/status`);
      if (response.ok) {
        const data = await response.json();
        setGameState(data);
      }
    } catch (err) {
      console.error('Failed to fetch game status:', err);
    }
  };

  // Fetch players
  const fetchPlayers = async () => {
    try {
      const response = await fetch(`${API_BASE}/game/players`);
      if (response.ok) {
        const data = await response.json();
        setPlayers(data.players || []);
      }
    } catch (err) {
      console.error('Failed to fetch players:', err);
    }
  };

  // Fetch discussion
  const fetchDiscussion = async () => {
    try {
      const response = await fetch(`${API_BASE}/game/discussion`);
      if (response.ok) {
        const data = await response.json();
        setDiscussion(data.messages || []);
      }
    } catch (err) {
      console.error('Failed to fetch discussion:', err);
    }
  };

  // Fetch events
  const fetchEvents = async () => {
    try {
      const response = await fetch(`${API_BASE}/game/events`);
      if (response.ok) {
        const data = await response.json();
        setEvents(data.events || []);
      }
    } catch (err) {
      console.error('Failed to fetch events:', err);
    }
  };

  // Start new game
  const startGame = async (playerNames) => {
    setLoading(true);
    setError(null);
    
    try {
      const response = await fetch(`${API_BASE}/game/start`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          players: playerNames
        }),
      });

      if (response.ok) {
        const data = await response.json();
        console.log('Game started:', data);
        await fetchGameStatus();
        await fetchPlayers();
      } else {
        const errorData = await response.json();
        setError(errorData.error || 'Failed to start game');
      }
    } catch (err) {
      setError('Failed to start game: ' + err.message);
    } finally {
      setLoading(false);
    }
  };

  // Run game phase
  const runPhase = async (phaseName) => {
    setLoading(true);
    setError(null);
    
    try {
      const response = await fetch(`${API_BASE}/game/phase/${phaseName}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      if (response.ok) {
        const data = await response.json();
        console.log(`${phaseName} phase completed:`, data);
        await fetchGameStatus();
        await fetchPlayers();
        await fetchDiscussion();
        await fetchEvents();
      } else {
        const errorData = await response.json();
        setError(errorData.error || `Failed to run ${phaseName} phase`);
      }
    } catch (err) {
      setError(`Failed to run ${phaseName} phase: ` + err.message);
    } finally {
      setLoading(false);
    }
  };

  // Auto-play game
  const autoPlay = async () => {
    setLoading(true);
    setError(null);
    
    try {
      const response = await fetch(`${API_BASE}/game/auto-play`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          max_cycles: 10
        }),
      });

      if (response.ok) {
        const data = await response.json();
        console.log('Auto-play completed:', data);
        await fetchGameStatus();
        await fetchPlayers();
        await fetchDiscussion();
        await fetchEvents();
      } else {
        const errorData = await response.json();
        setError(errorData.error || 'Failed to run auto-play');
      }
    } catch (err) {
      setError('Failed to run auto-play: ' + err.message);
    } finally {
      setLoading(false);
    }
  };

  // Reset game
  const resetGame = async () => {
    try {
      const response = await fetch(`${API_BASE}/game/reset`, {
        method: 'POST',
      });

      if (response.ok) {
        setGameState(null);
        setPlayers([]);
        setDiscussion([]);
        setEvents([]);
        setError(null);
      }
    } catch (err) {
      setError('Failed to reset game: ' + err.message);
    }
  };

  // Save game
  const saveGame = async () => {
    try {
      const response = await fetch(`${API_BASE}/game/save`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          filename: `game_${Date.now()}.json`
        }),
      });

      if (response.ok) {
        const data = await response.json();
        alert(`Game saved successfully: ${data.filename}`);
      }
    } catch (err) {
      setError('Failed to save game: ' + err.message);
    }
  };

  // Demo start with sample players
  const startDemoGame = () => {
    const demoPlayers = [
      "Alice", "Bob", "Charlie", "Diana", "Eve", "Frank", "Grace"
    ];
    startGame(demoPlayers);
  };

  useEffect(() => {
    // Initial fetch
    if (gameState) {
      fetchGameStatus();
      fetchPlayers();
      fetchDiscussion();
      fetchEvents();
    }
  }, [gameState]);

  const getPhaseColor = (phase) => {
    const colors = {
      'setup': 'bg-blue-500',
      'first_night': 'bg-purple-500',
      'night': 'bg-gray-800',
      'day': 'bg-yellow-500',
      'voting': 'bg-red-500'
    };
    return colors[phase] || 'bg-gray-500';
  };

  const getRoleColor = (role) => {
    const colors = {
      'loup': 'bg-red-600',
      'villageois': 'bg-green-600',
      'voyante': 'bg-blue-600',
      'sorciere': 'bg-purple-600',
      'chasseur': 'bg-orange-600',
      'cupidon': 'bg-pink-600',
      'bouc_emissaire': 'bg-gray-600'
    };
    return colors[role] || 'bg-gray-500';
  };

  if (!gameState) {
    return (
      <div className="container mx-auto p-6">
        <Card>
          <CardHeader>
            <CardTitle className="text-2xl text-center">
              🎮 Loup-Garou avec CrewAI
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <p className="text-center text-gray-600">
              Bienvenue dans le jeu de Loup-Garou piloté par l'IA multi-agent CrewAI !
            </p>
            <div className="flex justify-center space-x-4">
              <Button 
                onClick={startDemoGame}
                disabled={loading}
                className="bg-green-600 hover:bg-green-700"
              >
                {loading ? 'Démarrage...' : '🎯 Démarrer Partie Démo'}
              </Button>
            </div>
            {error && (
              <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded">
                {error}
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    );
  }

  return (
    <div className="container mx-auto p-6 space-y-6">
      {/* Game Header */}
      <Card>
        <CardHeader>
          <div className="flex justify-between items-center">
            <CardTitle className="text-2xl">
              🎮 Loup-Garou CrewAI
            </CardTitle>
            <div className="flex space-x-2">
              <Badge className={getPhaseColor(gameState.current_phase)}>
                {gameState.current_phase?.replace('_', ' ').toUpperCase()}
              </Badge>
              <Badge variant="outline">
                Jour {gameState.day_count || 0}
              </Badge>
              <Badge variant="outline">
                Nuit {gameState.night_count || 0}
              </Badge>
            </div>
          </div>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="text-center">
              <div className="text-2xl font-bold text-green-600">
                {gameState.alive_players?.villagers || 0}
              </div>
              <div className="text-sm text-gray-600">Villageois Vivants</div>
            </div>
            <div className="text-center">
              <div className="text-2xl font-bold text-red-600">
                {gameState.alive_players?.werewolves || 0}
              </div>
              <div className="text-sm text-gray-600">Loups Vivants</div>
            </div>
            <div className="text-center">
              <div className="text-2xl font-bold text-blue-600">
                {gameState.alive_players?.total || 0}
              </div>
              <div className="text-sm text-gray-600">Total Vivants</div>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Game Controls */}
      <Card>
        <CardHeader>
          <CardTitle>🎮 Contrôles de Jeu</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex flex-wrap gap-2">
            <Button 
              onClick={() => runPhase('first_night')}
              disabled={loading || gameState.current_phase !== 'setup'}
              variant="outline"
            >
              🌙 Première Nuit
            </Button>
            <Button 
              onClick={() => runPhase('night')}
              disabled={loading || gameState.current_phase === 'setup'}
              variant="outline"
            >
              🌙 Phase Nuit
            </Button>
            <Button 
              onClick={() => runPhase('day')}
              disabled={loading || gameState.current_phase === 'setup'}
              variant="outline"
            >
              ☀️ Phase Jour
            </Button>
            <Button 
              onClick={() => runPhase('voting')}
              disabled={loading || gameState.current_phase === 'setup'}
              variant="outline"
            >
              🗳️ Vote
            </Button>
            <Button 
              onClick={() => runPhase('cycle')}
              disabled={loading || gameState.current_phase === 'setup'}
              variant="outline"
            >
              🔄 Cycle Complet
            </Button>
            <Button 
              onClick={autoPlay}
              disabled={loading}
              className="bg-purple-600 hover:bg-purple-700"
            >
              🚀 Auto-Play
            </Button>
            <Button 
              onClick={saveGame}
              disabled={loading}
              variant="outline"
            >
              💾 Sauvegarder
            </Button>
            <Button 
              onClick={resetGame}
              disabled={loading}
              variant="destructive"
            >
              🔄 Reset
            </Button>
          </div>
          {loading && (
            <div className="mt-4 text-center text-blue-600">
              ⏳ Traitement en cours...
            </div>
          )}
          {error && (
            <div className="mt-4 bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded">
              {error}
            </div>
          )}
        </CardContent>
      </Card>

      {/* Game Status */}
      {gameState.game_over && (
        <Card className="border-2 border-green-500">
          <CardHeader>
            <CardTitle className="text-center text-green-600">
              🏆 Partie Terminée !
            </CardTitle>
          </CardHeader>
          <CardContent className="text-center">
            <div className="text-xl font-bold">
              {gameState.winner === 'villageois' ? '🏘️ Les Villageois ont gagné !' : '🐺 Les Loups ont gagné !'}
            </div>
          </CardContent>
        </Card>
      )}

      {/* Players */}
      <Card>
        <CardHeader>
          <CardTitle>👥 Joueurs</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {players.map((player, index) => (
              <div 
                key={index}
                className={`p-4 rounded-lg border-2 ${
                  player.is_alive 
                    ? 'border-green-500 bg-green-50' 
                    : 'border-red-500 bg-red-50 opacity-60'
                }`}
              >
                <div className="flex justify-between items-center mb-2">
                  <span className="font-semibold">{player.name}</span>
                  <Badge className={getRoleColor(player.role)}>
                    {player.role}
                  </Badge>
                </div>
                <div className="text-sm text-gray-600">
                  Équipe: {player.team === 'werewolf' ? '🐺 Loup' : '🏘️ Village'}
                </div>
                <div className="text-sm">
                  Statut: {player.is_alive ? '🟢 Vivant' : '🔴 Mort'}
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>

      {/* Discussion and Events */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Discussion */}
        <Card>
          <CardHeader>
            <CardTitle>💬 Discussion</CardTitle>
          </CardHeader>
          <CardContent>
            <ScrollArea className="h-64">
              <div className="space-y-2">
                {discussion.length > 0 ? (
                  discussion.map((message, index) => (
                    <div key={index} className="p-3 bg-gray-50 rounded-lg">
                      <div className="text-sm text-gray-600 mb-1">
                        Message #{index + 1}
                      </div>
                      <div className="text-sm">{message}</div>
                    </div>
                  ))
                ) : (
                  <div className="text-gray-500 text-center py-8">
                    Aucune discussion pour le moment
                  </div>
                )}
              </div>
            </ScrollArea>
          </CardContent>
        </Card>

        {/* Recent Events */}
        <Card>
          <CardHeader>
            <CardTitle>📰 Événements Récents</CardTitle>
          </CardHeader>
          <CardContent>
            <ScrollArea className="h-64">
              <div className="space-y-2">
                {events.length > 0 ? (
                  events.map((event, index) => (
                    <div key={index} className="p-3 bg-blue-50 rounded-lg">
                      <div className="text-sm text-blue-600 mb-1">
                        {event.type?.replace('_', ' ').toUpperCase()}
                      </div>
                      <div className="text-sm">
                        {event.player && `Joueur: ${event.player}`}
                        {event.hunter && `Chasseur: ${event.hunter}`}
                        {event.target && `Cible: ${event.target}`}
                        {event.phase && `Phase: ${event.phase}`}
                        {event.day && `Jour: ${event.day}`}
                      </div>
                    </div>
                  ))
                ) : (
                  <div className="text-gray-500 text-center py-8">
                    Aucun événement pour le moment
                  </div>
                )}
              </div>
            </ScrollArea>
          </CardContent>
        </Card>
      </div>
    </div>
  );
};

export default GameInterface;

