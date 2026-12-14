# FocusFactory

2D Unity simulation comparing spatially embedded vs. conventional permission interfaces for supervising a local LLM-driven autonomous agent across Low, Medium, and High task complexity.

Demo video: https://youtu.be/ozuHFMTAg4Q  
Ready-to-run Windows build: https://github.com/trippejustin/FocusFactory/releases/tag/v1.0.0

## System Requirements

- Windows 10/11 (x64) desktop PC with enough RAM/VRAM to run a 20B local LLM (~14 GB disk space for the model)
- Unity `6000.6.2f1` (C#) — packages are listed in `Packages/manifest.json` (URP, Input System, TextMesh Pro, 2D Suite)
- [Ollama](https://ollama.com/) running locally on `http://localhost:11434` with the `gpt-oss:20b` model

## Build & Run

### Using the Standalone Build (Easiest)
1. Download all 10 archive parts (`FocusFactoryBuild.7z.001`–`.010`) from the `v1.0.0` GitHub Release and extract them with 7-Zip.
2. Make sure Ollama is not already running on port `11434`.
3. Run `LaunchFocusFactory.bat` and enter a participant ID (e.g., `P01`). The launcher starts the bundled Ollama server, warms up `gpt-oss:20b`, runs `FocusFactory.exe`, and saves CSV logs into `StudyLogs/`.

### Building from Source
1. Install Ollama, pull the model, and start the server:
   ```powershell
   ollama pull gpt-oss:20b
   ollama serve
   ```
2. Open this repo in Unity Hub with Unity `6000.6.2f1`.
3. Open `Assets/Scenes/MainMenu.unity` and press Play, or build for Windows x86_64 via **File → Build Profiles** (scenes are already configured in `ProjectSettings/EditorBuildSettings.asset`).

### Running the Experiment Mode
- Start from `MainMenu`, click Start, and complete the 6 trials in `TrialSelection` (Low `Trial1`, Medium `Trial2`, High `Trial3` — once with Spatial permissions and once with Conventional permissions at each level).
- Permissions can be set per room to `ALLOW`, `ASK`, or `AVOID`.
- Trial summaries (`study_trials_*.csv`) and event logs (`study_events_*.csv`) are automatically written to `<Application.persistentDataPath>/StudyLogs` (or the path in `FOCUSFACTORY_LOG_DIR`, tagged with `FOCUSFACTORY_PARTICIPANT_ID` if set).

## Known Problems

- Because `gpt-oss:20b` is nondeterministic, the agent can pick slightly different action sequences between runs.
- First-time model load/warm-up can take a couple minutes depending on hardware, and `LaunchFocusFactory.bat` will fail if port `11434` is already in use.
- Denying an `ASK` request for a contaminated reactor can occasionally require pausing and resuming before the agent asks again.
- Status text near the robot can sometimes overlap background elements, and rooms do not show hover tooltips or advance hazard warnings.

## Study Data & Statistics

Anonymized data for all 12 participants (`P01`–`P12`, 72 trials and 12 questionnaires, no identifying info) are in `study/data/`:
- `study/data/all_12_trials.csv`
- `study/data/all_12_questionnaires.csv`

### Running the Analysis
Requires Python 3.10+ and the packages in `study/requirements.txt` (`pandas`, `numpy`, `scipy`, `matplotlib`). From the repo root:

```bash
pip install -r study/requirements.txt
python study/analyze_n12.py
python study/generate_paper_charts.py
```

- `study/analyze_n12.py` prints all stats, paired tests, order-effect checks, and table values reported in the paper.
- `study/generate_paper_charts.py` regenerates the paper's figures (`fig_completion_time` and `fig_preferences`, `.png` and `.pdf`) into `study/figures/`.

## AI Use in Code

- **Local agent runtime:** The simulation sends world state and goals to `gpt-oss:20b` via Ollama (`Assets/Scripts/Agent/OllamaClient.cs`, `AgentBrain.cs`), with Unity enforcing user permissions.
- **Coding & scripts:** Generative AI tools (Unity AI Assistant / ChatGPT / Google Antigravity) assisted with C# scripting and debugging in `Assets/Scripts/`, the Windows Ollama launcher (`LaunchFocusFactory.ps1`), and the Python stats/plotting scripts in `study/`.
