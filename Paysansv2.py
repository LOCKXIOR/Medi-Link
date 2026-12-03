from socket import*
from threading import*


class Client:
    
    def __init__(self, adresse, port = 12345, norme = "utf-8", nom_du_client="client", octets = 4096, time = 120):
        
        self.timeout=time
        
        self.element = socket(AF_INET, SOCK_STREAM)
        
        self.adresse = adresse
        self.port = port
        self.norme = norme
        self.nom_du_client = nom_du_client
        self.octets = octets
        
        self.actif = True          # Juste pour indiquer si c'est actif
        self.connecté = False
        
        # pareil que le serveur, la bibliothèque des messages d'erreurs, l'indice c'est juste pour choisir la langue
        self.message_derreur = {"timeout" : [f"Temps dépassé : {self.timeout}s excédé", f"Tu aurais dû te dépécher ! : {self.timeout}s est la limite de temps"], "commande" : ["'|' is only for commands\n","la barre '|' est juste pour les commandes"]}
        self.indice_message_derreur = 0
        
        self.commande = {f"|close{self.nom_du_client}".lower() : self.arreter, "|help" : self.infos}
            
    def launch(self):
        try:
            
            self.element.settimeout(self.timeout)       # ce timeout c'est juste pour la connexion
            try :
                self.element.connect((self.adresse,self.port))
            except timeout:
                print(self.message_derreur["timeout"][self.indice_message_derreur])
                return self.message_derreur["timeout"][self.indice_message_derreur]
            
            self.element.settimeout(None)               # après, plus de timeout sinon ça coupe quand personne parle
            self.connecté = True
            print("Connecté au serveur")
            
            Thread(target=self._recevoir, daemon=True).start()     # ça reçoit en même temps que je tape, plus de tour par tour
            print("Opérations prêtes !")

            while self.actif:
                message = input("\n- Moi : ")
                if not self.actif:                      # le serveur est parti pendant que je tapais
                    break
                
                if "|" in message:
                    try:
                        self.commande[message.lower().replace(" ","")]()
                    except KeyError as plus_g_er:
                        print(self.message_derreur["commande"][self.indice_message_derreur])
                else:
                    self.element.send(message.encode(self.norme))
        except Exception as e0:
            return e0
    
    def _sendé(self, message):

        if not self.actif:
            return "problème, serveur inactif"
        
        if "|" in message:
            try:
                self.commande[message.lower().replace(" ","")]()
            except KeyError as plus_g_er:
                print(self.message_derreur["commande"][self.indice_message_derreur])
                
        else:
            self.element.send(message.encode(self.norme))
       
    def infos(self):
        inf = "Can enter : adress | port | norm | client name | octets | timeout time\nIn order please"
        print(inf)
        return inf
    
    def edit_adress(self):
        try:
            self.adresse = input(f"Change {self.adresse} to : ")
        except Exception as e1:
            return f"Erreur : {e1}"
        
    def _recevoir(self):
        try:
            while self.actif:
                message_reçu = (self.element.recv(self.octets)).decode(self.norme)
                if not message_reçu :                      # si le serveur s'est déconnecté
                    print("\nServeur déconnecté (appuie sur Entrée pour quitter)")
                    break
                print(f"\n-{message_reçu}")
        except OSError:          # le socket sera fermé par arreter()
            pass
        finally:
            self.actif = False

    def arreter(self):
        self.actif = False
        self.element.close()
        print("Connexion arrêtée")
    
if __name__ == "__main__": # Juste pour tester
    Ariel = Client("192.168.1.79")
    resultat = Ariel.launch()
    if resultat:
        print(resultat)