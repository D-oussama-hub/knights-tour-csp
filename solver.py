from knight import TAILLE, SAUTS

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
            stats["retours"] += 1  # compte le nombre de retours en arrière 

    # Aucun saut n'a marché depuis cette case
    return None



#HEURISTIQUE MRV Minimum Remaining Values
def coups_tries(knight):
   
    candidats = []
    for move in knight.possibleMoves():
        if knight.consistent(move):
            candidats.append(move)

    candidats.sort(key=knight.free_neighbors)
    return candidats


#FORWARD CHECKING vérification en avant
def forward_checking(knight, case):
    restantes = TOTAL - len(knight.assignment)
    if restantes <= 1:
        return True

    x, y = case
    for dx, dy in SAUTS:
        voisin = (x + dx, y + dy)
        if knight.consistent(voisin) and knight.free_neighbors(voisin) == 0:
            return False
    return True


def recherche(knight, events, stats, use_mrv, use_fc):
    if len(knight.assignment) == TOTAL:
        return knight

    if use_mrv:
        moves = coups_tries(knight)
    else:
        moves = knight.possibleMoves()

    for move in moves:
        if knight.consistent(move):
            knight.addMove(move)
            events.append(("add", move))

            
            if not use_fc or forward_checking(knight, move):
                result = recherche(knight, events, stats, use_mrv, use_fc)
                if result is not None:
                    return result

            knight.removeMove()
            events.append(("remove", move))
            stats["retours"] += 1

    return None


def backtracking_mrv(knight, events, stats):
    return recherche(knight, events, stats, True, False)

def backtracking_fc(knight, events, stats):
    return recherche(knight, events, stats, False, True)

def backtracking_mrv_fc(knight, events, stats):
    return recherche(knight, events, stats, True, True)


ALGOS = {
    "simple": backtracking,
    "mrv": backtracking_mrv,
    "fc": backtracking_fc,
    "mrv+fc": backtracking_mrv_fc,
}