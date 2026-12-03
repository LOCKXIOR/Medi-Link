from random import randint
import json

class Opérateur:
    
    def __init__(self, nom, a=1, b=1000000000, id_don = 1000000000, firest = 0):
        
        self.mémoire = {}
        self.nom = nom
        self.a=a
        self.b=b
        self.mixed=False
        self.id_donnable = id_don
        self.compte_id = firest
        self.etats = ["A déjà mélangé","N'a pas encore mélangé"]
        self.déjà_lancé = 0
        
        self.charger()
     
    def infos(self): # Juste les infos sur l'opérateur
        return f"- Le nom de l'opérateur : {self.nom}\n- La plage : {self.a} à {self.b}\n- Etat : {self.etat()}\n- Plage Id : {self.id_donnable}"
    
    def etat(self):
        if self.mixed :
            return f"{self.etats[0]}"
        else:
            return f"{self.etats[1]}"    
    
    def name(self):  # Le nom de l'opérateur juste
        return self.nom
    
    def is_mixed(self): # Si ça a crypté un truc ou pas 
        return self.mixed

    def range(self): # L'étendu des nombres aléatoires probables (entiers seulement !)
        return self.a, self.b
    
    def mix(self,chne):
        try :
            self.chne=chne
            correspondants={}
            correspondants2={}
            vide=0
            already=[]
            element=""
            element_liste=[]
            ind=0 # Inutile, je l'avais mis pour compter les indices... mais en vrai... en a t on besoin ? Je le laisse au cas où durant une MàJ on en a besoin
                        
            for i in chne:
                if i not in correspondants:
                    k = randint(self.a, self.b)
                    if k not in correspondants.values():
                        element_liste.append(str(k))
                        element += str(k)
                        correspondants[i] = k
                        ind+=1
                    else :                                 # J'ai modifié la partie là, j'ai rajouté une boucle while... moins de ligne, plus de sûreté 
                        while k in correspondants.values():
                            k = randint(self.a, self.b)
                            element_liste.append(str(k))
                            element += str(k)
                            correspondants[i] = k
                            ind+=1
                else:
                    element += str(correspondants[i])
                    element_liste.append(str(correspondants[i]))
                    correspondants2[i] = [correspondants[i], chne.index(i)]
                    vide+=1
                    already.append(i)
                    
            self.mixed = True                      # Dis que oui on a déjà fait un mélange (ce qui sous entend à l'opérateur qu'il y a une clé de décodage qlq part)
            self.correspondants = correspondants   # Les correspondances {"element" : truc qui correspond, "element2" : autre truc qui correspond}
            self.correspondants2 = correspondants2 # Lui aussi mais il stock des liste [correspondant de l'élément, indice du truc]
            self.vide = vide                       # Le nombre de vide (peut aider à entrainer Aaliyah et Robert on sait jamais !)
            self.element_liste = element_liste     # la clé ! la partie maîtresse de tout le décodage
            
            return element,element_liste,self.mixed,correspondants
        
        except Exception as m_er :
            return m_er # m_er ==> mix error
    
    def arrange(self, element_liste, correspondant):
        try:
            chaine = ""
            transfo={}
            for lettre, nombre in correspondant.items():
                transfo[str(nombre)]=lettre
            for i in element_liste:
                chaine+=transfo[str(i)]
            return chaine
        
        except Exception as ar_e:
            return ar_e # ar_e ==> arrange error
            
    def rearrange(self, Schne = None, corres = None):
        try:
            if Schne is None and corres is None : 
                if self.mixed == True:
                    return self.arrange(self.element_liste, self.correspondants)
                else :
                    return "Pas d'éléments !"
            else:
                return self.arrange(Schne, corres)
        
        except Exception as re_e:
            return re_e # re_e ==> rearrange error

    def donner_json(self, truc = None, indentation = 2):
        
            try:
                
                if truc == None and self.mixed == True:
                    
                    le_fichier_json = json.dumps(self.correspondants, indent=indentation, ensure_ascii=False)
                    print("Json créé avec succès !")
                    return le_fichier_json
                
                elif truc != None and self.mixed == True:
                    
                    le_fichier_json = json.dumps(truc, indent=indentation, ensure_ascii=False)
                    le_fichier_json1 = json.dumps(self.correspondants, indent=indentation, ensure_ascii=False)
                    print("2 Json créé !")
                    return le_fichier_json, le_fichier_json1
                
                elif truc != None and self.mixed == False:
                    
                    le_fichier_json = json.dumps(truc, indent=indentation, ensure_ascii=False)
                    print("Json créé avec succès !")
                    return le_fichier_json
                    
                elif truc == None and self.mixed == False:
                    print("Rien...")
                    return "rien"
                
            except Exception as djse:
                
                print(djse)
                return djse
            
    def donner_json_med(self, nom="", prenom="", notes = None, truc = None, indentation = 2, use_id = True):
                
        if use_id == True: # juste avec une nouvelle option
            
            a_renvoyer = {}
            
            if self.compte_id <= self.id_donnable: 
                a_renvoyer["id"] = self.compte_id
                self.compte_id += 1              # l'opérateur fonctionne indépendemment... chaque opérateur a ses propres Id 
            else : 
                a_renvoyer["id"] = -1*(self.compte_id - self.id_donnable)
                print("Id Maximum attribué ! Risque de Mélange ! Dépassement des ID en cours ! ID négative") # Si la limite est dépassé
                
            if nom:
                a_renvoyer["Nom"] = nom
            else :
                a_renvoyer["Nom"] = f"Inconnu, id : {a_renvoyer["id"]}"   # Gère le nom, si il y a pas de nom ça ne bloque pas
                
            if prenom:
                a_renvoyer["Prenom"] = prenom
            else:
                a_renvoyer["Prenom"] = f"Inconnu, id : {a_renvoyer["id"]}" # Gère le prénom, même logique que le nom
        
            a_renvoyer["Correspondants"] = self.correspondants # Ici, il y a l'élément le plus important de la méthode
            a_renvoyer["Nom Opérateur"] = self.nom
            if notes:
                a_renvoyer["notes"] = notes
            
            try:
                if truc == None and self.mixed == True: # Ici on voit 4 cas différents... juste pour être sûr de la sortie ! En plus, l'essentiel est toujours à l'indice 0
                    
                    le_fichier_json = json.dumps(a_renvoyer, indent=indentation, ensure_ascii=False)
                    self.id_donnable -= 1
                    print("Json créé avec succès !")
                    return le_fichier_json
                
                elif truc != None and self.mixed == True:
                    
                    le_fichier_json = json.dumps(a_renvoyer, indent=indentation, ensure_ascii=False)
                    le_fichier_json1 = json.dumps(a_renvoyer, indent=indentation, ensure_ascii=False)
                    self.id_donnable -= 1
                    print("2 Json créé !")
                    return le_fichier_json, le_fichier_json1
                
                elif truc != None and self.mixed == False:
                    
                    le_fichier_json = json.dumps(a_renvoyer, indent=indentation, ensure_ascii=False)
                    self.id_donnable -= 1
                    print("Json créé avec succès !")
                    return le_fichier_json
                    
                elif truc == None and self.mixed == False:
                    print("Rien...")
                    return "rien"
                
            except Exception as djse:
                
                print(djse)
                return djse
            
        else :
            return self.donner_json(truc)

    def sauvegarder(self): # Pour sauvegarder Maintenant
        try:
            self.mémoire["Plage"] = [self.a, self.b]
            self.mémoire["ID"] = self.id_donnable
            
            with open(f"mémoire_{self.nom}", "w", encoding="utf-8") as lolobase:
                json.dump(self.mémoire, lolobase, indent=2, ensure_ascii=False)
                
        except Exception as sauv_err:
            return sauv_err
            
    def charger(self): # Pour charger la sauvegarde
        if self.déjà_lancé >= 1 : # Si c'est déjà lancé 
            self.déjà_lancé += 1
            try:
                with open(f"mémoire_{self.nom}", "r", encoding="utf-8") as lalabose:
                    alobagné = json.load(lalabose)
                    egbon_soka = json.loads(alobagné)
                    
                self.a = egbon_soka["Plage"][0]
                self.b = egbon_soka["Plage"][1]
                self.id_donnable = egbon_soka["ID"]
                
                return self.a, self.b, self.id_donnable
            
            except FileNotFoundError:
                print("Erreur de sauvegarde")
                return "Fichier de sauvegarde non retrouvé"
            except Exception as char_err:
                return char_err
            
        else:
            
            self.déjà_lancé += 1
            
    def nombre_de_lancements(self):
        return self.déjà_lancé
    
