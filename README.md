# README
The purpose of the project is to allow Azure data storage to be accessed via a REST API. Primary consumers of such API would be hardware projects built on top of Raspberry Pi and Raspberry Pi Pico. The project is built using Azure Functions and FastAPI.

## Creation
1. Run `git init` to create a new git repository.
2. Run `func init` to create a new function app.
3. Run `uv init` to initialise UV project, move dependencies into `pyproject.toml` from `requirements.txt`, remove `main.py` and `requirements.txt` files.
4. Add `.funcignore` file and `.vscode/settings.json` file to complete required setup for azure function.
5. Add any other code e.g. embedded fastapi app, azure function code, etc.

## Run the application

```bash
func host start --port 7072
```