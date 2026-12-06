import sys
import time

from knight import Knight, TAILLE
from solver import ALGOS
from game_UI import show_solution


def choisir_algo():
    """Algo choisi en argument (python main.py mrv+fc) ou au clavier."""
    if len(sys.argv) > 1 and sys.argv[1] in ALGOS:
        return sys.argv[1]

    print("Algorithmes disponibles :", ", ".join(ALGOS))
    choix = input("Votre choix [mrv+fc] : ").strip()
    return choix if choix in ALGOS else "mrv+fc"


def main():
    nom = choisir_algo()
    algo = ALGOS[nom]

    knight = Knight()
    events = []                 # historique des ajouts / retours (pour l'animation)
    stats = {"retours": 0}

    print(f"Algorithme : {nom} | échiquier {TAILLE}x{TAILLE}")
    debut = time.time()
    resultat = algo(knight, events, stats)
    duree = time.time() - debut

    if resultat is None:
        print("Aucune solution trouvée.")
        return

    print(f"Solution trouvée en {duree:.3f} s")
    print(f"Nombre de retours en arrière (backtracks) : {stats['retours']}")
    print(f"Nombre d'événements : {len(events)}")

    show_solution(resultat.assignment, events, nom, stats, duree)


if __name__ == "__main__":
    main()