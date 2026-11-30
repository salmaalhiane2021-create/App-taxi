# TAXIYA — maquette Streamlit

Prototype d’une application de mobilité pour les visiteurs au Maroc : taxis licenciés, estimation de trajet entre communes urbaines, paiement multidevise et reçu numérique. La maquette comprend aussi un espace chauffeur simplifié avec gros chiffres et lecture vocale en darija, ainsi qu’un espace partenaires.

## Lancer l’application

Python 3.10 ou plus récent est requis.

```bash
python -m venv .venv
```

Activez l’environnement, puis installez les dépendances et démarrez Streamlit :

```bash
pip install -r requirements.txt
streamlit run app.py
```

Sous Windows PowerShell, l’activation de l’environnement se fait avec :

```powershell
.venv\Scripts\Activate.ps1
```

## Connexion

Sans fournisseur configuré, l’écran d’accueil propose l’accès à la démonstration. Pour activer une vraie connexion, configurez un client OpenID Connect (OIDC), par exemple Google, puis ajoutez ces valeurs aux **Secrets** de Streamlit Cloud (ou à `.streamlit/secrets.toml` en local) :

```toml
[auth]
redirect_uri = "https://VOTRE-APP.streamlit.app/oauth2callback"
cookie_secret = "REMPLACER_PAR_UN_SECRET_LONG_ET_ALEATOIRE"
client_id = "VOTRE_CLIENT_ID"
client_secret = "VOTRE_CLIENT_SECRET"
server_metadata_url = "https://accounts.google.com/.well-known/openid-configuration"
```

Enregistrez aussi l’adresse de redirection affichée ci-dessus dans la configuration du fournisseur OIDC. Ne publiez jamais `client_secret` ou `cookie_secret` sur GitHub. Une fois configurée, l’application exige la connexion OIDC avant d’afficher les espaces et propose la déconnexion.

## Parcours disponibles

- **Voyageur** : choix des villes, points de départ/arrivée, petit ou grand taxi et nombre de voyageurs; compteur estimatif selon la distance et le type de taxi; moyen de paiement, carte, reçu téléchargeable et avis chauffeur avec note sur cinq étoiles et commentaire.
- **Chauffeur** : interface français/darija, mode nuit, commandes principales agrandies, gains et versements en gros caractères; dictée vocale d’une destination, d’une course ou d’une dépense; traduction audio en direct pour le voyageur.
- **Partenaires** : demande de pré-réservation d’un transfert hôtel, aéroport, gare ou stade.

## Limites de la maquette

Les tarifs, taux de change et statistiques sont des estimations de démonstration. La liste des communes urbaines est chargée depuis l’[API Communes du Maroc](https://communes.pages.dev/fr/docs/api/) et mise en cache 24 heures; les traductions réussies sont mises en cache 30 minutes et les audios générés une heure pour éviter les appels répétés. Il faut une connexion Internet pour charger la liste complète ; une liste réduite est prévue en secours. Les points nommés sont des repères indicatifs; les coordonnées de la carte désignent le centre approximatif des communes et ne remplacent pas une adresse précise. Le bouton de réservation simule une confirmation : aucun paiement, transfert, réservation réelle ou vérification de licence n’est effectué. Les avis et commandes vocales du chauffeur sont conservés uniquement dans la session en cours; les commandes ne sont pas encore transmises à un répartiteur ni à un système comptable.

L’interprète utilise une reconnaissance vocale en ligne configurée pour l’arabe marocain (`ar-MA`). Pour la traduction, il essaie Google Cloud Translation si `GOOGLE_TRANSLATE_API_KEY` est configurée, puis le point d’accès public utilisé par Google Traduction, deux instances publiques LibreTranslate et MyMemory. Ces services publics peuvent limiter ou interrompre les demandes. On peut configurer `MYMEMORY_EMAIL` pour augmenter le quota MyMemory. L’audio et le texte sont transmis à des services en ligne. L’usage anonyme de MyMemory est soumis à une limite quotidienne; consultez ses [conditions et quotas](https://mymemory.translated.net/doc/usagelimits.php). Si tous les services refusent la demande, l’application conserve la transcription et permet de réessayer.

Les trois commandes de lecture audio utilisent un lecteur audio intégré à Streamlit et une synthèse vocale MP3. Dans les paramètres **Secrets** de Streamlit Cloud, les valeurs optionnelles se déclarent ainsi (ne les ajoutez jamais à GitHub) :

```toml
GOOGLE_TRANSLATE_API_KEY = "votre-cle-api"
MYMEMORY_EMAIL = "votre-adresse-email"
```

Google Cloud Translation exige un projet Google Cloud et peut entraîner des frais au-delà de son quota gratuit mensuel; vérifiez les [tarifs officiels](https://cloud.google.com/translate/pricing). Les instances publiques peuvent être indisponibles ou appliquer leurs propres limites; une version de production devra intégrer des fournisseurs avec des conditions de disponibilité, confidentialité et volume adaptées.

Une version de production nécessitera des tarifs validés avec les opérateurs, un prestataire de paiement, un taux de change à jour, des adresses précises et des intégrations de réservation.

La source des limites communales indique les données de recensement HCP et les contributeurs OpenStreetMap (licence ODbL). Voir les [informations sur les données et licences](https://communes.pages.dev/fr/).
