import numpy as np
from NN_numpy import *
import concurrent.futures
from snake import *


def eval(sol, gameParams):
    #TODO
    N = gameParams["nbGames"]
    H = gameParams["height"]
    W = gameParams["width"]
    
    total_score = 0.0
    
    for _ in range(N):
        #nouvelle partie
        game = Game(H, W)
        
        #partie en cours
        while game.enCours:
            #extraire les features
            features = game.getFeatures()
            #obtenir la prédiction du rn
            prediction = sol.nn.compute(features)
            #choix de l'action
            game.direction = np.argmax(prediction)
            #refresh le jeu
            game.refresh()
        
        #calculer le score de cette partie
        pommes_mangees = game.score - 4  #nombre de pommes mangées
        pas_effectues = game.steps  #pas depuis la dernière pomme
        
        total_score += 1000 * pommes_mangees + pas_effectues
    
    # Calculer le score normalisé
    sol.score = total_score / (N * H * W * 1000)
    
    return (sol.id, sol.score)


class Individu:
    def __init__(self, nn, id):
        self.nn = nn
        self.id = id
        self.score = 0

    def clone(self, copie):
        for idx, layer in enumerate(copie.nn.layers[1:]):
            layer.bias = self.nn.layers[idx+1].bias.copy()
            layer.weights = self.nn.layers[idx+1].weights.copy()


def croisement(parent1, parent2, enfant1, enfant2, pc):
    #cas ou on ne fait pas de croisement
    if np.random.random() > pc:
        #on clone les enfans
        parent1.clone(enfant1)
        parent2.clone(enfant2)
        return
    
    #croisement pour chaque couche (sauf la couche d'entrée)
    for layer_idx in range(1, len(parent1.nn.layers)):
        # alpha entre 0 et 1
        alpha = np.random.random()
        
        #croisement des poids
        p1_weights = parent1.nn.layers[layer_idx].weights
        p2_weights = parent2.nn.layers[layer_idx].weights
        
        enfant1.nn.layers[layer_idx].weights = alpha * p1_weights + (1 - alpha) * p2_weights
        enfant2.nn.layers[layer_idx].weights = (1 - alpha) * p1_weights + alpha * p2_weights
        
        #croisement des biais
        p1_bias = parent1.nn.layers[layer_idx].bias
        p2_bias = parent2.nn.layers[layer_idx].bias
        
        enfant1.nn.layers[layer_idx].bias = alpha * p1_bias + (1 - alpha) * p2_bias
        enfant2.nn.layers[layer_idx].bias = (1 - alpha) * p1_bias + alpha * p2_bias


def mutation(individu, mr):
    #Pour chaque couche (sauf la couche d'entrée)
    for layer_idx in range(1, len(individu.nn.layers)):
        layer = individu.nn.layers[layer_idx]
        previous_layer_size = individu.nn.layers[layer_idx - 1].size
        layer_size = layer.size
        
        #Probabilité de mutation des biais
        pm_biais = mr / layer_size
        
        #Probabilité de mutation des poids
        pm_poids = mr / previous_layer_size
        
        #Mutation des biais
        for j in range(layer_size):
            if np.random.random() < pm_biais:
                layer.bias[j] += np.random.randn()
        
        #Mutation des poids
        for j in range(layer_size):
            for i in range(previous_layer_size):
                if np.random.random() < pm_poids:
                    layer.weights[j][i] += np.random.randn()


def optimize(taillePopulation, tailleSelection, pc, mr, arch, gameParams, nbIterations):
    #population initiale
    population = []
    for i in range(taillePopulation):
        nn = NeuralNet(arch)
        individu = Individu(nn, i)
        population.append(individu)
    
    #evaluation
    with concurrent.futures.ProcessPoolExecutor() as executor:
        futures = {executor.submit(eval, ind, gameParams): ind for ind in population}
        for future in concurrent.futures.as_completed(futures):
            ind_id, score = future.result()
            # Retrouver l'individu et mettre à jour son score
            for ind in population:
                if ind.id == ind_id:
                    ind.score = score
                    break
    
    #trie par score décroissant
    population.sort(key=lambda x: x.score, reverse=True)
    
    print(f"Génération 0 - Meilleur score: {population[0].score:.4f}")
    
    #boucle des générations
    for generation in range(1, nbIterations + 1):
        #S meilleurs individus
        selection = population[:tailleSelection]
        
        nouveaux = []
        nb_nouveaux = taillePopulation - tailleSelection
        
        next_id = max(ind.id for ind in population) + 1
        
        while len(nouveaux) < nb_nouveaux:
            #choix au hasard des deux parents parmi les meilleurs
            idx1, idx2 = np.random.choice(len(selection), 2, replace=False)
            parent1 = selection[idx1]
            parent2 = selection[idx2]
            
            #création des deux enfants
            enfant1 = Individu(NeuralNet(arch), next_id)
            next_id += 1
            enfant2 = Individu(NeuralNet(arch), next_id)
            next_id += 1
            
            #croisement
            croisement(parent1, parent2, enfant1, enfant2, pc)
            
            #mutation
            mutation(enfant1, mr)
            mutation(enfant2, mr)
            
            nouveaux.append(enfant1)
            if len(nouveaux) < nb_nouveaux:
                nouveaux.append(enfant2)
        
        #evaluation de la nouvelle generation -
        with concurrent.futures.ProcessPoolExecutor() as executor:
            futures = {executor.submit(eval, ind, gameParams): ind for ind in nouveaux}
            for future in concurrent.futures.as_completed(futures):
                ind_id, score = future.result()
                for ind in nouveaux:
                    if ind.id == ind_id:
                        ind.score = score
                        break
        
        #regroupement des individus
        population = selection + nouveaux
        
        #trie du score décroissant
        population.sort(key=lambda x: x.score, reverse=True)
        
        #affichage du meilleur score
        print(f"Génération {generation} - Meilleur score: {population[0].score:.4f}")
        
        #on stoppe si on a atteint un score parfait
        if population[0].score >= 0.96:
            break
    
    #return le meilleur individu
    print(f"Fin, Meilleur score final: {population[0].score:.4f}")
    
    return population[0].nn
