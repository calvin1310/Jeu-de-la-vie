from __future__ import annotations
from typing import List
from random import random
import tkinter as tk


class Cellule():
    def __init__(self: Cellule) -> None:
        self.actuel = False
        self.futur = False
        self.voisins = None

    def est_vivant(self: Cellule) -> bool:
        return self.actuel

    def set_voisins(self: Cellule, voisins: List[Cellule]) -> None:
        self.voisins = voisins

    def get_voisins(self: Cellule) -> List[Cellule]:
        return self.voisins

    def naitre(self: Cellule) -> None:
        self.futur = True

    def mourir(self: Cellule) -> None:
        self.futur = False

    def basculer(self: Cellule) -> None:
        self.actuel = self.futur

    def __str__(self: Cellule) -> str:
        return "X" if self.actuel else "-"

    def calcule_etat_futur(self: Cellule) -> None:
        nbre_voisins_vivants = sum(1 for cell_voisine in self.get_voisins() if cell_voisine.est_vivant())

        if (nbre_voisins_vivants != 2 and nbre_voisins_vivants != 3 and self.est_vivant()):
            self.mourir()
        elif (nbre_voisins_vivants == 3 and not self.est_vivant()):
            self.naitre()
        else:
            self.futur = self.actuel


class Grille():
    def __init__(self: Grille, hauteur: int, largeur: int) -> None:
        self.hauteur = hauteur
        self.largeur = largeur
        self.matrix = self.set_matrice()

    def set_matrice(self: Grille) -> List[List[Cellule]]:
        return [[Cellule() for j in range(self.largeur)] for i in range(self.hauteur)]

    def dans_grille(self: Grille, i: int, j: int) -> bool:
        return 0 <= j < self.largeur and 0 <= i < self.hauteur

    def set_cell_xy(self: Grille, i: int, j: int, cellule: Cellule) -> None:
        if self.dans_grille(i, j):
            self.matrix[i][j] = cellule
        else:
            raise IndexError(f"({i}, {j}) pas dans la grille")

    def get_cell_xy(self: Grille, i: int, j: int) -> Cellule:
        if self.dans_grille(i, j):
            return self.matrix[i][j]
        else:
            raise IndexError(f"({i}, {j}) pas dans la grille")

    def get_voisins(self: Grille, x: int, y: int) -> List[Cellule]:
        voisins = []
        for i in range(x - 1, x + 2):
            for j in range(y - 1, y + 2):
                if self.dans_grille(i, j) and (x != i or y != j):
                    voisins.append(self.get_cell_xy(i, j))
        return voisins

    def set_voisins(self: Grille) -> None:
        for i in range(self.hauteur):
            for j in range(self.largeur):
                self.get_cell_xy(i, j).set_voisins(self.get_voisins(i, j))

    def remplir_alea(self, taux: int) -> None:
        for i in range(self.hauteur):
            for j in range(self.largeur):
                if random() <= (taux / 100):
                    self.get_cell_xy(i, j).naitre()
                    self.get_cell_xy(i, j).basculer()

    def jeu(self: Grille) -> None:
        for i in range(self.hauteur):
            for j in range(self.largeur):
                self.get_cell_xy(i, j).calcule_etat_futur()

    def actualise(self: Grille) -> None:
        for i in range(self.hauteur):
            for j in range(self.largeur):
                self.get_cell_xy(i, j).basculer()

    def __str__(self: Grille) -> str:
        chaine = ""
        for i in range(self.hauteur):
            for j in range(self.largeur):
                chaine += str(self.get_cell_xy(i, j)) + " "
            chaine += "\n"
        return chaine


class GameOfLifeApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Jeu de la Vie")
        self.running = False

        # Grille
        self.cell_size = 4
        self.width = 1080
        self.height = 600
        self.cols = self.width // self.cell_size
        self.rows = self.height // self.cell_size

        self.plateau = Grille(self.rows, self.cols)
        self.plateau.remplir_alea(30)
        self.plateau.set_voisins()

        # Créer les widgets
        self.canvas = tk.Canvas(root, width=self.width, height=self.height)
        self.canvas.pack()

        self.play_button = tk.Button(root, text="Play", command=self.toggle_game)
        self.play_button.pack()

        # Créer une matrice pour stocker les IDs des rectangles
        self.rect_ids = [[None for _ in range(self.cols)] for _ in range(self.rows)]

        self.initial_draw()
        self.update_display()

    def initial_draw(self):
        for i in range(self.plateau.hauteur):
            for j in range(self.plateau.largeur):
                color = "black" if self.plateau.get_cell_xy(i, j).est_vivant() else "white"
                rect_id = self.canvas.create_rectangle(
                    j * self.cell_size, i * self.cell_size, (j + 1) * self.cell_size, (i + 1) * self.cell_size, fill=color, outline="gray"
                )
                self.rect_ids[i][j] = rect_id

    def update_display(self):
        for i in range(self.plateau.hauteur):
            for j in range(self.plateau.largeur):
                cellule = self.plateau.get_cell_xy(i, j)
                color = "black" if cellule.est_vivant() else "white"
                self.canvas.itemconfig(self.rect_ids[i][j], fill=color)

        if self.running:
            self.step_game()

        # Ajuster la fréquence de mise à jour
        self.root.after(10, self.update_display)

    def step_game(self):
        self.plateau.jeu()
        self.plateau.actualise()

    def toggle_game(self):
        self.running = not self.running
        if self.running:
            self.play_button.config(text="Pause")
        else:
            self.play_button.config(text="Play")


def main():
    root = tk.Tk()
    app = GameOfLifeApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
