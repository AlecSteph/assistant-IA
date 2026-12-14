# Mon assistant IA local (Ollama + Streamlit)

Ce projet déploie un assistant IA entièrement local à l'aide de Docker Compose, sans clé API ni compte externe :
- **ollama** : serveur de modèles de langage (`ollama/ollama`) avec persistance des modèles via le volume `ollama-data` et vérification de santé (`healthcheck`).
- **web** : interface de chat Streamlit (`python:3.12-slim`) avec prompt système configurable (`SYSTEM_PROMPT`), affichage des réponses en streaming et gestion propre des erreurs.

## Lancement

1. Construire et démarrer la stack :
   ```bash
   docker compose up -d --build
   ```
2. Télécharger le modèle de langage (une seule fois) :
   ```bash
   docker compose exec ollama ollama pull llama3.2:1b
   ```
3. Ouvrir l'interface web dans le navigateur :
   - **http://localhost:8501**
