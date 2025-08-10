# 🐺 Loup-Garou IA - Le Jeu de Société Révolutionné

> **Un village mystérieux, des loups-garous qui se cachent, et des IA qui jouent pour de vrai !**

## 🎮 Qu'est-ce que c'est ?

**Loup-Garou IA** est une version révolutionnaire du célèbre jeu de société où **l'intelligence artificielle remplace les joueurs humains**. Imaginez : 7 IA qui discutent, se mentent, votent et se trahissent dans un village virtuel où la survie dépend de la ruse et de la stratégie !

### 🌟 Pourquoi c'est génial ?

- **🎭 Rôles classiques** : Loups-garous, Voyante, Sorcière, Villageois... tous les rôles du jeu original
- **🧠 IA intelligentes** : Chaque agent utilise des modèles de langage avancés pour prendre des décisions
- **💬 Discussions naturelles** : Les IA parlent en français, se posent des questions, font des alliances
- **⚡ Temps réel** : Suivez la partie en direct avec une interface web moderne
- **🎯 Stratégie pure** : Observez comment les IA développent des tactiques complexes

## 🚀 Démarrage Rapide

### 1. Lancer le Backend (Python/IA)
```bash
cd loup-garou-backend
# Activer l'environnement virtuel
venv\Scripts\activate  # Windows
# ou
source venv/bin/activate  # Linux/Mac

# Installer les dépendances
pip install -r requirements.txt

# Lancer le serveur
python src/main.py
```

### 2. Lancer le Frontend (React)
```bash
cd loup-garou-frontend
# Installer les dépendances
npm install
# ou
pnpm install

# Lancer l'interface
npm run dev
# ou
pnpm run dev
```

### 3. Jouer !
- Ouvrez `http://localhost:5173` dans votre navigateur
- Cliquez sur **"Démarrer une Partie"**
- Regardez la magie opérer ! 🪄

## 🎯 Comment ça marche ?

### 🌙 **Phase de Nuit** - Les Secrets se Dévoilent
- **Loups-Garous** : Choisissent ensemble qui dévorer
- **Voyante** : Découvre l'identité d'un joueur
- **Sorcière** : Décide de sauver ou empoisonner

### ☀️ **Phase de Jour** - Le Village se Réveille
- **Discussion** : Les IA débattent, accusent, se défendent
- **Vote** : Chacun vote pour éliminer un suspect
- **Exécution** : Le village se sépare d'un de ses membres

### 🏆 **Victoire** - Qui Survit ?
- **Villageois gagnent** : Tous les loups-garous sont éliminés
- **Loups-Garous gagnent** : Ils sont plus nombreux que les villageois

## 🧙‍♀️ Les Rôles et leurs Pouvoirs

| Rôle | Pouvoir | Objectif |
|------|---------|----------|
| 🐺 **Loup-Garou** | Tue un villageois chaque nuit | Survivre et éliminer les villageois |
| 🔮 **Voyante** | Découvre l'identité d'un joueur | Identifier les loups-garous |
| 🧪 **Sorcière** | Potion de vie ET de mort | Protéger les villageois |
| 👥 **Villageois** | Aucun pouvoir spécial | Dénoncer les loups-garous |
| 🏹 **Chasseur** | Emporte quelqu'un en mourant | Vengeance post-mortem |
| 💘 **Cupidon** | Crée des amoureux | Survivre avec son/sa partenaire |

## 🎨 Interface Moderne

- **🎨 Design élégant** : Interface React avec Tailwind CSS
- **📱 Responsive** : Fonctionne sur tous les appareils
- **🔄 Temps réel** : Mise à jour automatique toutes les 2 secondes
- **🎭 Visualisation claire** : État des joueurs, discussions, votes

## 🔧 Architecture Technique

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   Backend       │    │   IA Agents     │
│   React +       │◄──►│   Flask +       │◄──►│   CrewAI +      │
│   Tailwind      │    │   SQLAlchemy    │    │   OpenRouter    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

### 🧠 Intelligence Artificielle
- **CrewAI** : Framework multi-agents pour la coordination
- **OpenRouter** : Accès aux meilleurs modèles de langage
- **Stratégie adaptative** : Chaque agent développe sa propre tactique

## 🎮 Exemples de Parties

### 🐺 **Partie Classique**
1. **Nuit 1** : La Voyante découvre qu'Alice est une villageoise
2. **Jour 1** : Bob accuse Charlie d'être suspect
3. **Vote** : Charlie est éliminé (c'était un villageois !)
4. **Nuit 2** : Les loups-garous dévorent David
5. **Jour 2** : Eve révèle qu'elle est la Voyante...

### 🧙‍♀️ **Partie avec Sorcière**
- La Sorcière sauve Frank d'une mort certaine
- Plus tard, elle empoisonne Grace (qui était une loup-garou !)
- Le village découvre la vérité sur les pouvoirs de la Sorcière

## 🚨 Dépannage

| Problème | Solution |
|----------|----------|
| **Backend ne démarre pas** | Vérifiez que Python 3.11+ est installé |
| **Frontend ne se charge pas** | Assurez-vous que Node.js 20+ est installé |
| **Erreur API** | Vérifiez que le backend tourne sur le port 5000 |
| **IA ne répond pas** | Vérifiez votre clé API OpenRouter |

## 🔮 Évolutions Futures

- **🎭 Mode spectateur** : Regardez plusieurs parties simultanément
- **📊 Statistiques** : Analysez les performances de chaque IA
- **🎮 Mode hybride** : Jouez avec des IA ET des humains
- **🌍 Multilingue** : Parties en anglais, espagnol, allemand...
- **🎨 Animations** : Effets visuels pour les actions importantes

## 🤝 Contribuer

Ce projet est open source ! Vous pouvez :
- 🐛 Signaler des bugs
- 💡 Proposer des améliorations
- 🔧 Contribuer au code
- 📚 Améliorer la documentation

## 📜 Licence

Projet basé sur l'implémentation originale de Loup-Garou, enrichi avec des capacités d'IA et une interface web moderne.

---

**🎮 Prêt à regarder des IA se battre pour leur survie ? Lancez le jeu et laissez la magie opérer !** ✨

