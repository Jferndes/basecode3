import random
import itertools
import numpy
from NN_numpy import *

#Ne pas toucher, cela permet de définir les tailles de couches des réseaux de neurones
nbFeatures = 8
nbActions = 4

class Game:
    def __init__(self, hauteur, largeur):
        self.grille = [[0]*hauteur  for _ in range(largeur)] #la grille sous forme numérique : 0, 1 et 2 respectivement vide, serpent et fruit
        self.hauteur, self.largeur = hauteur, largeur #les dimensions de la grille
        self.serpent = [[largeur//2-i-1, hauteur//2] for i in range(4)] #la liste des coordonnées du serpent dans la grille
        for (x,y) in self.serpent: self.grille[x][y] = 1 
        self.direction = 3 #la direction actuelle du serpent :  0, 1, 2, 3 resp. haut, bas, gauche et droite
        self.accessibles = [[x,y] for (x,y) in list(itertools.product(range(largeur), range(hauteur))) if [x,y] not in self.serpent] #la liste des positions accessibles
        self.fruit = [0,0] #la position du fruit
        self.setFruit()
        self.enCours = True #Flag permettant de savoir si la partie est finie ou non
        self.steps = 0 #le nombre de pas effectués depuis avoir mangé
        self.score = 4 #le score actuel, défini par la taille du serpent
    
    def setFruit(self):
        if (len(self.accessibles)==0): return False #la grille est pleine, la partie est finie
        self.fruit = self.accessibles[random.randint(0, len(self.accessibles)-1)][:] #on choisit une position accessible au hasard
        self.grille[self.fruit[0]][self.fruit[1]] = 2 #on actualise la grille
        return True

    def refresh(self):
        nextStep = self.serpent[0][:] #on copie la position de la tête
        match self.direction: #on procède à un décalage d'une case, en fonction de la direction actuelle
            case 0: nextStep[1]-=1
            case 1: nextStep[1]+=1
            case 2: nextStep[0]-=1
            case 3: nextStep[0]+=1

        if nextStep not in self.accessibles: #si la nouvelle case n'est pas accessible, c'est fini
            self.enCours = False
            return
        self.accessibles.remove(nextStep) #on enlève la position de la nouvelle case des positions accessibles
        if self.grille[nextStep[0]][nextStep[1]]==2: #si on mange la pomme
            self.steps = 0 #on actualise les pas et le score
            self.score+=1
            if not self.setFruit(): #s'il n'est pas possible de placer un nouveau fruit, c'est fini
                self.enCours = False
                return
        else:
            self.steps+=1 #comme on n'a pas mangé, on incrémente le nombre de pas
            if self.steps>self.hauteur*self.largeur: #si le nombre de pas est trop grand, c'est que l'on cycle sans manger, donc on arrête
                self.enCours = False
                return
            self.grille[self.serpent[-1][0]][self.serpent[-1][1]] = 0 #on enlève la dernière case du serpent
            self.accessibles.append(self.serpent[-1][:])
            self.serpent = self.serpent[:-1]

        self.grille[nextStep[0]][nextStep[1]] = 1 #on ajoute la nouvelle tête
        self.serpent = [nextStep]+self.serpent

    def getFeatures(self):
        #TODO
        features = numpy.zeros(8)
    
        #position de la tête du serpent
        tete_x, tete_y = self.serpent[0]
        
        #obstacle au dessus (y-1)
        if tete_y == 0:  # Mur en haut
            features[0] = 1
        elif self.grille[tete_x][tete_y - 1] == 1:  # serpent au dessus
            features[0] = 1
        
        #obstacle en dessous (y+1)
        if tete_y == self.hauteur - 1:  #mur en bas
            features[1] = 1
        elif self.grille[tete_x][tete_y + 1] == 1:  # serpent en dessous
            features[1] = 1
        
        #obstacle à gauche (x-1)
        if tete_x == 0:  # Mur à gauche
            features[2] = 1
        elif self.grille[tete_x - 1][tete_y] == 1:  # serpent à gauche
            features[2] = 1
        
        #obstacle à droite (x+1)
        if tete_x == self.largeur - 1:  # Mur à droite
            features[3] = 1
        elif self.grille[tete_x + 1][tete_y] == 1:  # serpent à droite
            features[3] = 1
        
        #position fruit vertical
        fruit_x, fruit_y = self.fruit
        if fruit_y < tete_y: # Fruit au dessus
            features[4] = 1   
        elif fruit_y > tete_y:  # Fruit en dessous
            features[4] = -1 
        else:  # Même ligne
            features[4] = 0  
        
        #position fruit horizontal
        if fruit_x > tete_x: # Fruit à droite
            features[5] = 1   
        elif fruit_x < tete_x: # Fruit à gauche
            features[5] = -1  
        else: # Même colonne
            features[5] = 0   
        
        #direction actuelle du serpent
        features[6] = self.direction
        
        #distance au bord dans la direction actuelle
        if self.direction == 0:  # Haut
            features[7] = tete_y
        elif self.direction == 1:  # Bas
            features[7] = self.hauteur - 1 - tete_y
        elif self.direction == 2:  # Gauche
            features[7] = tete_x
        elif self.direction == 3:  # Droite
            features[7] = self.largeur - 1 - tete_x
            
        return features
    
    def print(self):
        print("".join(["="]*(self.largeur+2)))
        for ligne in range(self.hauteur):
            chaine = ["="]
            for colonne in range(self.largeur):
                if self.grille[colonne][ligne]==1: chaine.append("#")
                elif self.grille[colonne][ligne]==2: chaine.append("F")
                else: chaine.append(" ")
            chaine.append("=")
            print("".join(chaine))
        print("".join(["="]*(self.largeur+2))+"\n")

