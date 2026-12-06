"""Interface graphique du Knight's Tour (Tkinter).

Le solveur tourne dans un thread et remplit la liste `events` avec des
("add", case) / ("remove", case). L'interface rejoue ces événements pour
animer la recherche : le cavalier avance (add) et recule (remove).
"""
import threading
import time

from knight import Knight, TAILLE
from solver import ALGOS, TOTAL


# ----------------------------------------------------------------------
# Partie logique (sans Tkinter) : exécution du solveur + rejeu
# ----------------------------------------------------------------------
class StopSearch(Exception):
    """Levée dans le thread du solveur pour l'arrêter proprement."""


class EventLog(list):
    """Liste d'événements qui sert aussi de 'frein' pour le solveur.

    - stop_flag : si activé, le solveur est interrompu au prochain append.
    - max_ahead : le solveur attend si l'interface a du retard (évite de
      remplir la mémoire avec des millions d'événements).
    - time_limit : arrêt automatique après N secondes (mode comparaison).
    - store=False : on ne garde rien en mémoire, on compte seulement.
    """

    def __init__(self, store=True, max_ahead=200_000, time_limit=None):
        super().__init__()
        self.store = store
        self.max_ahead = max_ahead
        self.time_limit = time_limit
        self.stop_flag = False
        self.consumed = 0          # nb d'événements déjà rejoués par l'UI
        self.count = 0
        self._t0 = time.perf_counter()

    def append(self, item):
        if self.stop_flag:
            raise StopSearch()
        if self.time_limit is not None and \
                time.perf_counter() - self._t0 > self.time_limit:
            raise StopSearch()
        self.count += 1
        if self.store:
            while len(self) - self.consumed > self.max_ahead:
                if self.stop_flag:
                    raise StopSearch()
                time.sleep(0.005)
            super().append(item)


class SearchRunner:
    """Lance un algo de ALGOS dans un thread."""

    def __init__(self, algo_name, store=True, time_limit=None):
        self.algo_name = algo_name
        self.knight = Knight()
        self.events = EventLog(store=store, time_limit=time_limit)
        self.stats = {"retours": 0}
        self.result = None
        self.done = False
        self.stopped = False
        self.elapsed = 0.0
        self._thread = threading.Thread(target=self._run, daemon=True)

    def start(self):
        self._thread.start()

    def stop(self):
        self.events.stop_flag = True

    def run_blocking(self):
        self._run()

    def _run(self):
        t0 = time.perf_counter()
        try:
            self.result = ALGOS[self.algo_name](
                self.knight, self.events, self.stats)
        except StopSearch:
            self.stopped = True
        except RecursionError:
            self.stopped = True
        self.elapsed = time.perf_counter() - t0
        self.done = True

    @property
    def solved(self):
        return self.result is not None

    def resume_text(self):
        return f"{self.algo_name}, {self.stats['retours']} retours"


class Replay:
    """État affiché : chemin courant reconstruit à partir des événements."""

    def __init__(self):
        self.path = [(0, 0)]       # le cavalier part de (0, 0)
        self.max_len = 1
        self.retours = 0           # retours en arrière vus à l'écran
        self.nb_events = 0

    def apply(self, event):
        kind, case = event
        if kind == "add":
            self.path.append(case)
            self.max_len = max(self.max_len, len(self.path))
        elif kind == "remove":
            self.retours += 1
            if len(self.path) > 1:
                self.path.pop()
        self.nb_events += 1

    @property
    def position(self):
        return self.path[-1]


# ----------------------------------------------------------------------
# Partie Tkinter
# ----------------------------------------------------------------------
def lancer_interface():
    import tkinter as tk
    from tkinter import ttk

    C_FOND = "#eeeed2"
    C_CLAIR = "#eeeed2"
    C_FONCE = "#769656"
    C_VISITE_CLAIR = "#d6e08a"
    C_VISITE_FONCE = "#a3b84f"
    C_TEXTE = "#5d7a3e"
    CASE = 70
    MARGE = 36

    # vitesse fixe de l'animation : 1 coup toutes les 30 ms
    DELAI_MS = 30

    class App:
        def __init__(self, root):
            self.root = root
            root.title("Knight's Tour")
            root.configure(bg=C_FOND)
            root.resizable(False, False)

            self.runner = None
            self.finished = False
            self.replay = Replay()
            self.running = False
            self.after_id = None

            taille_px = TAILLE * CASE + 2 * MARGE
            self.canvas = tk.Canvas(root, width=taille_px, height=taille_px,
                                    bg=C_FOND, highlightthickness=0)
            self.canvas.grid(row=0, column=0, padx=10, pady=10)

            self._build_panel()
            self.draw()

        # ---------------- panneau de contrôle ----------------
        def _build_panel(self):
            p = tk.Frame(self.root, bg=C_FOND)
            p.grid(row=0, column=1, sticky="n", padx=(0, 14), pady=14)

            tk.Label(p, text="Algorithme", bg=C_FOND, fg=C_TEXTE,
                     font=("Helvetica", 11, "bold")).pack(anchor="w")
            self.algo_var = tk.StringVar(value="mrv+fc")
            self.algo_box = ttk.Combobox(p, textvariable=self.algo_var,
                                         values=list(ALGOS.keys()),
                                         state="readonly", width=14)
            self.algo_box.pack(anchor="w", pady=(2, 10))

            self.num_var = tk.BooleanVar(value=True)
            tk.Checkbutton(p, text="Afficher les numéros", bg=C_FOND,
                           variable=self.num_var,
                           command=self.draw).pack(anchor="w", pady=(0, 10))

            self.btn_start = ttk.Button(p, text="Démarrer",
                                        command=self.toggle)
            self.btn_start.pack(fill="x", pady=2)
            self.btn_reset = ttk.Button(p, text="Réinitialiser",
                                        command=self.reset)
            self.btn_reset.pack(fill="x", pady=2)

            self.info = tk.Label(p, text="", bg=C_FOND, fg=C_TEXTE,
                                 justify="left", font=("Courier", 10))
            self.info.pack(anchor="w", pady=(14, 0))
            self.status = tk.Label(p, text="Prêt.", bg=C_FOND, fg="#333",
                                   wraplength=170, justify="left",
                                   font=("Helvetica", 10, "bold"))
            self.status.pack(anchor="w", pady=(10, 0))
            self._update_info()

        # ---------------- dessin ----------------
        def draw(self):
            c = self.canvas
            c.delete("all")
            visites = {case: i + 1 for i, case in enumerate(self.replay.path)}

            for n in range(TAILLE):
                lab = str(n + 1)
                pos = MARGE + n * CASE + CASE // 2
                for off in (MARGE // 2, MARGE + TAILLE * CASE + MARGE // 2):
                    c.create_text(pos, off, text=lab, fill=C_TEXTE,
                                  font=("Helvetica", 10))
                    c.create_text(off, pos, text=lab, fill=C_TEXTE,
                                  font=("Helvetica", 10))

            for x in range(TAILLE):
                for y in range(TAILLE):
                    fonce = (x + y) % 2 == 1
                    if (x, y) in visites:
                        col = C_VISITE_FONCE if fonce else C_VISITE_CLAIR
                    else:
                        col = C_FONCE if fonce else C_CLAIR
                    x0 = MARGE + x * CASE
                    y0 = MARGE + y * CASE
                    c.create_rectangle(x0, y0, x0 + CASE, y0 + CASE,
                                       fill=col, outline="")
                    if (x, y) in visites and self.num_var.get():
                        c.create_text(x0 + CASE // 2, y0 + CASE // 2,
                                      text=str(visites[(x, y)]),
                                      fill=C_TEXTE,
                                      font=("Helvetica", 12, "bold"))

            kx, ky = self.replay.position
            c.create_text(MARGE + kx * CASE + CASE // 2,
                          MARGE + ky * CASE + CASE // 2,
                          text="\u265E", fill="black",
                          font=("DejaVu Sans", int(CASE * 0.6)))

        def _update_info(self):
            retours = self.replay.retours
            self.info.config(text=(
                f"Cases   : {len(self.replay.path)}/{TOTAL}\n"
                f"Record  : {self.replay.max_len}\n"
                f"Retours : {retours}"))

        # ---------------- logique de contrôle ----------------
        def toggle(self):
            if self.runner is None or self.finished:
                self.start()
            elif self.running:
                self.pause()
            else:
                self.resume()

        def start(self):
            if self.runner is not None:
                self.runner.stop()
            self.finished = False
            self.replay = Replay()
            self.runner = SearchRunner(self.algo_var.get())
            self.runner.start()
            self.algo_box.config(state="disabled")
            self.status.config(text="Recherche en cours…")
            self.resume()

        def pause(self):
            self.running = False
            self.btn_start.config(text="Reprendre")
            self.status.config(text="En pause.")

        def resume(self):
            self.running = True
            self.btn_start.config(text="Pause")
            self.status.config(text="Recherche en cours…")
            self.tick()

        def reset(self):
            self.running = False
            if self.after_id is not None:
                self.root.after_cancel(self.after_id)
                self.after_id = None
            if self.runner is not None:
                self.runner.stop()
            self.runner = None
            self.finished = False
            self.replay = Replay()
            self.algo_box.config(state="readonly")
            self.btn_start.config(text="Démarrer")
            self.status.config(text="Prêt.")
            self.draw()
            self._update_info()

        def tick(self):
            if not self.running or self.runner is None:
                return
            r = self.runner
            par_tick, delai = 1, DELAI_MS
            ev = r.events

            fait = 0
            while fait < par_tick and ev.consumed < len(ev):
                self.replay.apply(ev[ev.consumed])
                ev.consumed += 1
                fait += 1

            self.draw()
            self._update_info()

            if r.done and ev.consumed >= len(ev):
                self._finish()
                return
            self.after_id = self.root.after(delai, self.tick)

        def _finish(self):
            self.running = False
            r = self.runner
            self.btn_start.config(text="Démarrer")
            self.algo_box.config(state="readonly")
            if r.solved:
                self.status.config(
                    text=f"Tour complet trouvé ({r.resume_text()}).")
            else:
                self.status.config(text="Aucune solution trouvée.")
            self.finished = True
            self._update_info()

    root = tk.Tk()
    App(root)
    root.mainloop()