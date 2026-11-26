# Progetti 3D: istruzioni per Claude Code

Lingua: italiano per codice, commenti e risposte.

Prima di lavorare su un pezzo (modellazione, modifiche, export STL, slicing, G-code) leggi:

- **`GUIDA_AI_3D.md`**: struttura dei progetti, flusso build123d + agentcad con `viewer.html` da dare
  alla proprietaria, preferenza per gli incastri invece della colla, slicing con `tools/slicing/`,
  controlli obbligatori sul G-code, installazione da zero dello stack. Progetto di riferimento: `PULSANTE/`.
- **`.kiro/steering/3d-printing.md`**: setup della macchina, OpenSCAD (progetti `.scad` esistenti),
  Blender, harness di design, convenzioni di progettazione.
- Nei progetti agentcad, `AGENTS.md` della cartella è la guida di agentcad.

Comandi Python sempre con `.venv/bin/python` (il Python di sistema non ha le librerie CAD).
