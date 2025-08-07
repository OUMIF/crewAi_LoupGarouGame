import { useState, useEffect } from 'react'
import { Button } from '@/components/ui/button.jsx'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card.jsx'
import { Badge } from '@/components/ui/badge.jsx'
import { ScrollArea } from '@/components/ui/scroll-area.jsx'
import { Moon, Sun, Users, MessageCircle, Vote, Skull, Heart, Eye, Zap, Play, RotateCcw } from 'lucide-react'

const API_BASE = 'http://localhost:5000/api/game'

function GameInterface() {
  const [gameState, setGameState] = useState(null)
  const [isConnected, setIsConnected] = useState(false)
  const [gameStarted, setGameStarted] = useState(false)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  // Poll for game updates
  useEffect(() => {
    let interval
    if (gameStarted) {
      interval = setInterval(async () => {
        try {
          const response = await fetch(`${API_BASE}/status`)
          if (response.ok) {
            const data = await response.json()
            setGameState(data)
            setIsConnected(true)
            setError(null)
          } else {
            setIsConnected(false)
          }
        } catch (err) {
          setIsConnected(false)
          setError('Failed to connect to game server')
        }
      }, 2000) // Poll every 2 seconds
    }
    return () => clearInterval(interval)
  }, [gameStarted])

  const startNewGame = async () => {
    setLoading(true)
    setError(null)
    try {
      const response = await fetch(`${API_BASE}/start`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          players: ['Alice', 'Bob', 'Charlie', 'Diana', 'Eve', 'Frank', 'Grace']
        })
      })
      
      if (response.ok) {
        const data = await response.json()
        setGameStarted(true)
        setIsConnected(true)
        console.log('Game started:', data)
      } else {
        const errorData = await response.json()
        setError(errorData.error || 'Failed to start game')
      }
    } catch (err) {
      setError('Failed to connect to game server')
    } finally {
      setLoading(false)
    }
  }

  const resetGame = async () => {
    setLoading(true)
    try {
      const response = await fetch(`${API_BASE}/reset`, {
        method: 'POST'
      })
      
      if (response.ok) {
        setGameStarted(false)
        setGameState(null)
        setIsConnected(false)
      }
    } catch (err) {
      setError('Failed to reset game')
    } finally {
      setLoading(false)
    }
  }

  const getRoleIcon = (role) => {
    switch (role) {
      case 'loup': return <Skull className="w-4 h-4 text-red-500" />
      case 'voyante': return <Eye className="w-4 h-4 text-blue-500" />
      case 'sorciere': return <Zap className="w-4 h-4 text-purple-500" />
      case 'villageois': return <Users className="w-4 h-4 text-green-500" />
      default: return <Users className="w-4 h-4 text-gray-500" />
    }
  }

  const getRoleBadgeColor = (role) => {
    switch (role) {
      case 'loup': return 'bg-red-100 text-red-800 border-red-200'
      case 'voyante': return 'bg-blue-100 text-blue-800 border-blue-200'
      case 'sorciere': return 'bg-purple-100 text-purple-800 border-purple-200'
      case 'villageois': return 'bg-green-100 text-green-800 border-green-200'
      default: return 'bg-gray-100 text-gray-800 border-gray-200'
    }
  }

  const getPhaseIcon = () => {
    if (!gameState) return <Users className="w-5 h-5 text-gray-400" />
    if (gameState.phase.includes('night')) {
      return <Moon className="w-5 h-5 text-blue-400" />
    } else if (gameState.phase.includes('day')) {
      return <Sun className="w-5 h-5 text-yellow-400" />
    }
    return <Users className="w-5 h-5 text-gray-400" />
  }

  const countVotes = () => {
    if (!gameState?.votes) return {}
    const voteCounts = {}
    Object.values(gameState.votes).forEach(vote => {
      voteCounts[vote] = (voteCounts[vote] || 0) + 1
    })
    return voteCounts
  }

  if (!gameStarted) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 flex items-center justify-center p-4">
        <Card className="w-full max-w-md">
          <CardHeader className="text-center">
            <CardTitle className="text-2xl font-bold text-purple-600">
              🐺 Loup-Garou AI Game
            </CardTitle>
            <p className="text-muted-foreground">
              Watch AI agents play the classic Werewolf game
            </p>
          </CardHeader>
          <CardContent className="space-y-4">
            {error && (
              <div className="p-3 bg-red-50 border border-red-200 rounded-md text-red-700 text-sm">
                {error}
              </div>
            )}
            <Button 
              onClick={startNewGame} 
              className="w-full bg-purple-600 hover:bg-purple-700"
              size="lg"
              disabled={loading}
            >
              {loading ? (
                <div className="flex items-center gap-2">
                  <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
                  Starting...
                </div>
              ) : (
                <div className="flex items-center gap-2">
                  <Play className="w-4 h-4" />
                  Start New Game
                </div>
              )}
            </Button>
            <div className="text-sm text-muted-foreground text-center">
              <p>AI agents will automatically play roles including:</p>
              <div className="flex justify-center gap-2 mt-2 flex-wrap">
                <Badge variant="outline" className="text-red-600">🐺 Werewolves</Badge>
                <Badge variant="outline" className="text-blue-600">👁️ Seer</Badge>
                <Badge variant="outline" className="text-purple-600">⚡ Witch</Badge>
                <Badge variant="outline" className="text-green-600">👥 Villagers</Badge>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    )
  }

  if (!gameState) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 flex items-center justify-center p-4">
        <Card className="w-full max-w-md">
          <CardContent className="flex items-center justify-center p-8">
            <div className="text-center">
              <div className="w-8 h-8 border-4 border-purple-600 border-t-transparent rounded-full animate-spin mx-auto mb-4" />
              <p className="text-muted-foreground">Loading game state...</p>
            </div>
          </CardContent>
        </Card>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 p-4">
      <div className="max-w-7xl mx-auto space-y-6">
        {/* Header */}
        <Card className="border-purple-200 bg-white/95 backdrop-blur">
          <CardHeader>
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="text-2xl">🐺</div>
                <div>
                  <CardTitle className="text-2xl text-purple-600">Loup-Garou AI Game</CardTitle>
                  <div className="flex items-center gap-2 text-sm text-muted-foreground">
                    {getPhaseIcon()}
                    <span className="capitalize font-medium">
                      {gameState.phase.replace('_', ' ')}
                    </span>
                    {gameState.day_count > 0 && (
                      <span>• Day {gameState.day_count}</span>
                    )}
                    <div className={`w-2 h-2 rounded-full ${isConnected ? 'bg-green-500' : 'bg-red-500'}`} />
                    <span>{isConnected ? 'Connected' : 'Disconnected'}</span>
                  </div>
                </div>
              </div>
              <div className="flex items-center gap-2">
                {gameState.game_over && (
                  <Badge className="text-lg px-4 py-2 bg-yellow-100 text-yellow-800 border-yellow-200">
                    🏆 {gameState.winner} Win!
                  </Badge>
                )}
                <Button 
                  onClick={resetGame} 
                  variant="outline" 
                  size="sm"
                  disabled={loading}
                >
                  <RotateCcw className="w-4 h-4 mr-2" />
                  Reset
                </Button>
              </div>
            </div>
          </CardHeader>
        </Card>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Players Panel */}
          <Card className="lg:col-span-1 bg-white/95 backdrop-blur">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Users className="w-5 h-5" />
                Players ({Object.keys(gameState.players || {}).length})
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                {Object.entries(gameState.players || {}).map(([name, player]) => (
                  <div 
                    key={name} 
                    className={`flex items-center justify-between p-3 rounded-lg border transition-all ${
                      player.is_alive 
                        ? 'bg-white border-gray-200 hover:border-purple-300' 
                        : 'bg-gray-50 border-gray-100 opacity-60'
                    }`}
                  >
                    <div className="flex items-center gap-3">
                      {!player.is_alive && <Skull className="w-4 h-4 text-gray-400" />}
                      <div>
                        <div className="font-medium flex items-center gap-2">
                          {name}
                          {!player.is_alive && <span className="text-xs text-gray-500">(Dead)</span>}
                        </div>
                        <div className="flex items-center gap-1 mt-1">
                          {getRoleIcon(player.role)}
                          <Badge 
                            variant="outline" 
                            className={`text-xs ${getRoleBadgeColor(player.role)}`}
                          >
                            {player.role}
                          </Badge>
                        </div>
                      </div>
                    </div>
                    {player.is_alive && <Heart className="w-4 h-4 text-red-400" />}
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>

          {/* Main Game Area */}
          <div className="lg:col-span-2 space-y-6">
            {/* Discussion Panel */}
            <Card className="bg-white/95 backdrop-blur">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <MessageCircle className="w-5 h-5" />
                  Discussion
                </CardTitle>
              </CardHeader>
              <CardContent>
                <ScrollArea className="h-64 w-full rounded-md border p-4">
                  <div className="space-y-3">
                    {(gameState.discussion_messages || []).map((message, index) => {
                      const [speaker, ...messageParts] = message.split(': ')
                      const messageText = messageParts.join(': ')
                      const player = gameState.players?.[speaker]
                      
                      return (
                        <div key={index} className="flex gap-3">
                          <div className="flex-shrink-0">
                            {player && getRoleIcon(player.role)}
                          </div>
                          <div className="flex-1">
                            <div className="flex items-center gap-2">
                              <span className="font-medium text-sm">{speaker}</span>
                              {player && (
                                <Badge 
                                  variant="outline" 
                                  className={`text-xs ${getRoleBadgeColor(player.role)}`}
                                >
                                  {player.role}
                                </Badge>
                              )}
                            </div>
                            <p className="text-sm text-muted-foreground mt-1">{messageText}</p>
                          </div>
                        </div>
                      )
                    })}
                    {(!gameState.discussion_messages || gameState.discussion_messages.length === 0) && (
                      <p className="text-muted-foreground text-center py-8">No discussion yet...</p>
                    )}
                  </div>
                </ScrollArea>
              </CardContent>
            </Card>

            {/* Voting Panel */}
            <Card className="bg-white/95 backdrop-blur">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Vote className="w-5 h-5" />
                  Current Votes
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <h4 className="font-medium mb-3">Vote Breakdown</h4>
                    <div className="space-y-2">
                      {Object.entries(gameState.votes || {}).map(([voter, target]) => (
                        <div key={voter} className="flex items-center justify-between text-sm">
                          <span className="flex items-center gap-2">
                            {getRoleIcon(gameState.players?.[voter]?.role)}
                            {voter}
                          </span>
                          <span className="text-muted-foreground">→</span>
                          <span className="flex items-center gap-2">
                            {getRoleIcon(gameState.players?.[target]?.role)}
                            {target}
                          </span>
                        </div>
                      ))}
                      {(!gameState.votes || Object.keys(gameState.votes).length === 0) && (
                        <p className="text-muted-foreground text-sm">No votes yet...</p>
                      )}
                    </div>
                  </div>
                  <div>
                    <h4 className="font-medium mb-3">Vote Count</h4>
                    <div className="space-y-2">
                      {Object.entries(countVotes()).map(([target, count]) => (
                        <div key={target} className="flex items-center justify-between">
                          <span className="flex items-center gap-2">
                            {getRoleIcon(gameState.players?.[target]?.role)}
                            {target}
                          </span>
                          <Badge variant="outline" className="bg-red-50 text-red-700 border-red-200">
                            {count} vote{count !== 1 ? 's' : ''}
                          </Badge>
                        </div>
                      ))}
                      {Object.keys(countVotes()).length === 0 && (
                        <p className="text-muted-foreground text-sm">No votes counted...</p>
                      )}
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>
        </div>

        {/* Events Log */}
        <Card className="bg-white/95 backdrop-blur">
          <CardHeader>
            <CardTitle>Recent Events</CardTitle>
          </CardHeader>
          <CardContent>
            <ScrollArea className="h-32 w-full">
              <div className="space-y-2">
                {(gameState.recent_events || []).map((event, index) => (
                  <div key={index} className="flex items-center gap-3 text-sm">
                    <Badge 
                      variant="outline" 
                      className={`text-xs ${
                        event.type === 'death' ? 'bg-red-50 text-red-700 border-red-200' :
                        event.type === 'phase' ? 'bg-blue-50 text-blue-700 border-blue-200' :
                        'bg-gray-50 text-gray-700 border-gray-200'
                      }`}
                    >
                      {event.type}
                    </Badge>
                    <span className="text-muted-foreground">{event.message}</span>
                  </div>
                ))}
                {(!gameState.recent_events || gameState.recent_events.length === 0) && (
                  <p className="text-muted-foreground text-center py-4">No events yet...</p>
                )}
              </div>
            </ScrollArea>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}

export default GameInterface

