from random import randint
import json

class Opérateur:
    
    def __init__(self, nom, a=1, b=1000000000, id_don = 10000000000000000000000000000000, firest = 0):
        
        self.nom = nom
        self.a=a
        self.b=b
        self.mixed=False
        self.id_donnable = id_don
        self.compte_id = firest
        
    def infos(self): # Juste les infos sur l'opérateur
        return self.nom, self.a, self.b, self.mixed
    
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
                    else:
                        try:
                            print("Colision rencontrée !")
                            k = randint(self.b, (self.a + self.b))
                            element_liste.append(str(k))
                            element += str(k)
                            correspondants[i] = k
                            ind+=1
                        except Exception as tp:
                            k = randint(self.a, (self.a + self.b))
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
            
    def donner_json_med(self, nom="", prenom="", truc = None, indentation = 2, use_id = True):
                
        if use_id == True: # juste avec une nouvelle option
            
            a_renvoyer = {}
            
            if self.compte_id <= self.id_donnable:
                a_renvoyer["id"] = self.compte_id
                self.compte_id += 1           
                
            if len(nom) > 0:
                a_renvoyer["Nom"] = nom
                
            if len(prenom) > 0:
                a_renvoyer["Prenom"] = prenom

        
            a_renvoyer["Correspondants"] = self.correspondants
        
            try:
                if truc == None and self.mixed == True:
                    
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