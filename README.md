# Bounded DLP Solver

Windows desktop application for solving bounded discrete logarithm problems using Pollard's Kangaroo algorithm.

## Features

- MVC structure with a separate cryptographic engine, controller, and GUI layer
- CustomTkinter desktop interface with live execution logs and progress tracking
- Background worker thread with safe user-triggered abort handling
- PyInstaller packaging setup for a standalone `solver.exe`

## Project Layout

- `app/model`: validation and Pollard kangaroo engine
- `app/view`: CustomTkinter desktop UI
- `app/controller`: event handling and threaded orchestration
- `build`: Windows version metadata for the executable
- `assets`: icon and bundled visual assets
- `tests`: smoke tests for validation and solver correctness

## Run

```powershell
python -m app.main
```

## Test

```powershell
python -m unittest discover -s tests
```

## Build

```powershell
.\build.ps1
```
