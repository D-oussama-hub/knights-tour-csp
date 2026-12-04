from knight import TAILLE

TOTAL = TAILLE * TAILLE   # 64 pour un échiquier 8x8 (25 si TAILLE = 5)


# 1) BACKTRACKING SIMPLE
def backtracking(knight, events, stats):
    # Cas d'arrêt si le cavalier a visité toutes les cases
    if len(knight.assignment) == TOTAL:
        return knight

    # On essaie chaque saut possible, dans l'ordre
    for move in knight.possibleMoves():

        if knight.consistent(move):
            # J'avance
            knight.addMove(move)
            events.append(("add", move))

            # Je continue depuis la nouvelle case
            result = backtracking(knight, events, stats)
            if result is not None:
                return result            # solution trouvée, on la remonte

            # Impasse : je recule
            knight.removeMove()
            events.append(("remove", move))
            stats["retours"] += 1

    # Aucun saut n'a marché depuis cette case
    return None
