# GCODE_SPERIMENTALE

Prove di G-code scritto direttamente in Python, senza slicer: percorsi non planari e pattern a onde.
Nato per usare gli ultimi ~0,7 m di filamento PLA di una bobina (3 spire); dal 25/11/2026 usa la
bobina nuova (205 °C, flusso 1,05).

Tutto sta in `genera.py`: i parametri di ogni esperimento sono dizionari in cima al file
(`ONDE_Z`, `COSTE`, `ONDULATO`), con le unità e il perché nel commento.

```bash
.venv/bin/python GCODE_SPERIMENTALE/genera.py                 # tutti
.venv/bin/python GCODE_SPERIMENTALE/genera.py ondulato        # uno solo
```
Output in `gcode/`: `<nome>_PLA.gcode` e `<nome>_PLA.png` (percorso 3D e vista laterale).
Lo script stampa i metri di filamento e fa i controlli (piatto, temperature 215/60, spessore
locale degli strati tra 0 e 0,32 mm, cioè l'ugello non entra mai nello strato sotto).

| Esperimento | Cosa fa | Filamento |
|---|---|---|
| `onde_z` | tubo Ø28 a parete singola, l'ugello sale e scende 4 volte per giro: le linee di strato diventano onde orizzontali | ~0,13 m |
| `coste` | tubo Ø28 a parete singola col raggio che ondeggia: 14 coste verticali, ruotate di 120° dal fondo alla cima | ~0,18 m |
| `ondulato` | piastrina 24×12: primo strato piatto, poi 6 strati non planari con l'onda sempre più ampia; il tetto ondulato è fatto da linee che salgono e scendono | ~0,20 m |
| `uova` | piastrina 20×20 come `ondulato`, ma con onde incrociate sin(x)·sin(y): bozzi e conche a scacchiera (cartone delle uova), ±0,6 mm | ~0,27 m |
| `sasso` | piastrina 20×20 con onde circolari cos(2πr/λ) dal centro (sasso nello stagno), creste ogni 8 mm, ±0,6 mm | ~0,27 m |
| `pelliccia` | piastrina 20×20 con 100 palline estruse da ferme e tirate via senza estrudere: peli lunghi ~8 mm inclinati verso -Y. Durante i peli: ugello +10 °C e ventola spenta (filano meglio). Regolabili `goccia`, `v_tiro`, `lungo`, `alto` | ~0,16 m |

## Note per la Ender 3 V2
- L'asse Z è lento (vite trapezoidale): nei tratti in pendenza il firmware rallenta da solo,
  quindi i tempi stimati sono ottimistici.
- Pendenze sotto i ~20° e ampiezze sotto ~1,5 mm: oltre, il cono dell'ugello o il blocco
  riscaldante possono toccare il pezzo.
- La linea di spurgo è più corta di quella del profilo (~10 mm di filo invece di ~30).
- Spessore locale: lo strato sopra un'onda che cresce ha spessore variabile; l'estrusione è
  calcolata punto per punto (larghezza × spessore locale × lunghezza / sezione filamento).
