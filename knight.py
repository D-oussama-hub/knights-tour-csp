TAILLE = 8   # taille de l'échiquier (8 x 8)

# Les 8 sauts du cavalier : (changement en x, changement en y)
SAUTS = [
    (1, -2),
    (2, -1),
    (2, 1),
    (1, 2),
    (-1, 2),
    (-2, 1),
    (-2, -1),
    (-1, -2),
]


class Knight:
    def __init__(self):
        # Liste des cases visitées, on commence en (0, 0)
        self.assignment = [(0, 0)]

    def possibleMoves(self):
        # Position actuelle = dernière case de la liste
        x, y = self.assignment[-1]

        moves = []
        for dx, dy in SAUTS:
            nouvelle_case = (x + dx, y + dy)
            moves.append(nouvelle_case)
        return moves

    def consistent(self, move):
        x, y = move

        # 1. La case est-elle hors de l'échiquier ?
        if x < 0 or x >= TAILLE:
            return False
        if y < 0 or y >= TAILLE:
            return False

        # 2. La case a-t-elle déjà été visitée ?
        if move in self.assignment:
            return False

        # Sinon, le coup est valide
        return True

    def addMove(self, move):
        self.assignment.append(move)  # 

    def removeMove(self):
        self.assignment.pop()

    def free_neighbors(self, case):
        # Compte les voisins libres d'une case
        x, y = case
        compteur = 0
        for dx, dy in SAUTS:
            voisin = (x + dx, y + dy)
            if self.consistent(voisin):
                compteur = compteur + 1
        return compteur