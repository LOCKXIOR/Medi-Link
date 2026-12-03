from socket import*
from threading import*


class Serveur:
    
    def __init__(self, adresse, port = 12345, nb_oreilles = 3, message_accept = "Connexion acceptée", norme = "utf-8", nom_du_serveur="server", octets = 4096, time = 120):
        
        self.timeout=time
        
        self.element = socket(AF_INET, SOCK_STREAM)
        
        self.adresse = adresse
        self.port = port
        self.écout = nb_oreilles
        self.message_acceptation = message_accept
        self.norme = norme
        self.nom_du_serveur = nom_du_serveur
        self.octets = octets
        
        # J'ai rajoutée la bibliothèque pour changer et gérer plus facilement les messages d'erreurs, les indices c'est juste pour mieux sélectionner
        self.message_derreur = {"timeout" : [f"Temps dépassé : {self.timeout}s excédé", f"Tu aurais dû te dépécher ! : {self.timeout}s est la limite de temps"], "commande" : ["'|' is only for commands\n","la barre '|' est juste pour les commandes"]}
        self.indice_message_derreur = 0
        
        # les commandes dépendemment du nombre d'users
        if nb_oreilles == 1 :
            self.commande = {f"|close{self.nom_du_serveur}" : self._fermer_simple, "|help" : self.infos}
        elif nb_oreilles < 1:
            raise ValueError("nb_oreilles doit être au moins 1")
        else :
            self.commande = {f"|close{self.nom_du_serveur}" : self.arreter, "|help" : self.infos}
            
    def launch(self):
        try:
            
            self.element.bind((self.adresse,self.port))
            self.element.listen(self.écout)
            print("Serveur lancé et en attente de client")
            
            if self.écout == 1 :
                self.connxion, self.adresse_connectée = self.element.accept()
                self.connxion.settimeout(self.timeout)
                
                self.commande["|endconnect"] = self.connxion.close
                print("Connexion établie. Opérations prêtes !")
                
                self.connxion.send(self.message_acceptation.encode(self.norme))
                
                while True:
                    try :
                        message_reçu = (self.connxion.recv(self.octets)).decode(self.norme)
                        print(f"-Autre : {message_reçu}")
                        
                        message = input("\n- Moi : ")
                        if "|" in message:
                            try : 
                                self.commande[message.lower().replace(" ","")]()
                                self.connxion.send("Commande utilisée".encode(self.norme))
                            except Exception as Non_commande:
                                print(self.message_derreur["commande"][self.indice_message_derreur])
                                self.connxion.send(message.encode(self.norme))
                        else:
                            self.connxion.send(message.encode(self.norme))
                    except timeout:
                        
                        print(self.message_derreur["timeout"][self.indice_message_derreur])
                        return self.message_derreur["timeout"][self.indice_message_derreur]
                
            else :
                self.clients = {}          # {les connexions (comme clé) : et les adresses (comme valeurs)} c'est pour garder une trace des gens
                self.verrou = Lock()       # ça permet que les threads ne changent pas le dico de clients en même temps... ça peut faire des erreurs
                self.actif = True          # Juste pour indiquer si c'est actif 

                print(f"Mode multi-clients : {self.écout} clients maximum")
                Thread(target=self._accepter_clients, daemon=True).start()

                while self.actif:
                    message = input("\n- Moi : ")
                    if "|" in message:
                        try:
                            self.commande[message.lower().replace(" ","")]()
                        except Exception as plus_g_er:
                            print(self.message_derreur["commande"][self.indice_message_derreur])
                    else:
                        self._diffuser(f"Serveur : {message}")
        except Exception as e0:
            return e0
        
    def infos(self):
        inf = "Can enter : adress | port | nmbr of device | agreement message | norm | server name | octets | timeout time\nIn order please"
        print(inf)
        return inf
    
    def edit_adress(self):
        try:
            self.adresse = input(f"Change {self.adresse} to : ")
        except Exception as e1:
            return f"Erreur : {e1}"
        
    def _accepter_clients(self):
        while self.actif:
            try:
                conn, addr = self.element.accept()
            except OSError:          # le socket sera fermé par arreter()
                break

            with self.verrou:
                if len(self.clients) >= self.écout:
                    conn.send("Serveur plein".encode(self.norme))
                    conn.close()
                    continue
                self.clients[conn] = addr

            conn.settimeout(self.timeout)
            conn.send(self.message_acceptation.encode(self.norme))
            print(f"Connexion établie avec {addr} ({len(self.clients)}/{self.écout})")
            Thread(target=self._gerer_client, args=(conn, addr), daemon=True).start()

    def _gerer_client(self, conn, addr):
        try:
            while self.actif:
                data = conn.recv(self.octets)
                if not data:                      # si le client s'est déconnecté
                    break
                texte = data.decode(self.norme)
                print(f"-{addr[0]}:{addr[1]} : {texte}")
                self._diffuser(f"{addr[0]}:{addr[1]} : {texte}", exclure=conn)
        except timeout:
            try:
                conn.send(self.message_derreur["timeout"][self.indice_message_derreur].encode(self.norme))
            except OSError:
                pass
        except OSError:
            pass
        finally:
            with self.verrou:
                self.clients.pop(conn, None)
            conn.close()
            print(f"Client {addr} déconnecté ({len(self.clients)}/{self.écout})") 

    def _diffuser(self, message, exclure=None):
        with self.verrou:
            for conn in list(self.clients):
                if conn is exclure:
                    continue
                try:
                    conn.send(message.encode(self.norme))
                except OSError:
                    self.clients.pop(conn, None)

    def arreter(self):
        self.actif = False
        with self.verrou:
            for conn in list(self.clients):
                conn.close()
            self.clients.clear()
        self.element.close()
        print("Serveur arrêté")
        
    def _fermer_simple(self):
        self.connxion.close()
        self.element.close()
    
if __name__ == "__main__": # Juste pour tester
    Ariel = Serveur("127.0.0.1")
    Ariel.launch()
    Ariel.infos()