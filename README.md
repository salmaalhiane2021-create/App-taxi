# TAXIYA — maquette Streamlit

Prototype d’une application de mobilité pour les visiteurs au Maroc : taxis licenciés, estimation de trajet entre communes urbaines, paiement multidevise et reçu numérique. Elle propose des espaces pour les voyageurs, chauffeurs et propriétaires.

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

À l’écran d’accueil, l’utilisateur choisit Voyageur, Chauffeur ou Propriétaire et saisit son numéro. Il peut entrer directement en mode démonstration, sans code PIN ni configuration obligatoire. Ce mode ne vérifie pas le numéro et conserve les données de démonstration dans la session ou dans la mémoire du serveur.

La connexion par SMS via Twilio Verify et la connexion OpenID Connect sont facultatives. Quand elles sont configurées, elles apparaissent aussi sur l’écran de connexion. Twilio vérifie le numéro par SMS; OIDC vérifie le compte auprès du fournisseur :

```toml
[auth]
redirect_uri = "https://VOTRE-APP.streamlit.app/oauth2callback"
cookie_secret = "REMPLACER_PAR_UN_SECRET_LONG_ET_ALEATOIRE"
client_id = "VOTRE_CLIENT_ID"
client_secret = "VOTRE_CLIENT_SECRET"
server_metadata_url = "https://accounts.google.com/.well-known/openid-configuration"
```

Enregistrez aussi l’adresse de redirection affichée ci-dessus dans la configuration du fournisseur OIDC. Ne publiez jamais `client_secret` ou `cookie_secret` sur GitHub. Le profil reste verrouillé pendant la session; seule la déconnexion ramène à l’écran de choix. La sélection d’un profil dans la maquette ne constitue pas une vérification d’agrément et ne suffit pas pour une mise en production.

### Connexion rapide par téléphone

Pour activer l’accès par SMS sans formulaire d’inscription, créez un service Twilio Verify et une clé API Twilio, puis ajoutez ces secrets à Streamlit Cloud :

```toml
[twilio]
api_key_sid = "SK..."
api_key_secret = "..."
verify_service_sid = "VA..."
```

L’utilisateur choisit Voyageur, Chauffeur ou Propriétaire avant de saisir son numéro. Avec Twilio, il reçoit un code à usage unique par SMS; sans Twilio, l’accès démo reste disponible. L’envoi des SMS dépend du compte Twilio, de ses tarifs et de ses limites.

### Choix du profil

Le profil choisi est conservé pour la session et n’est pas modifiable depuis l’application; le bouton de l’en-tête ramène à la connexion. Les accès professionnels ne sont pas vérifiés par un registre d’agréments : l’écran laisse choisir directement le profil. L’en-tête affiche TAXIYA, le rôle, le mode nuit chauffeur et « Changer de profil / Déconnexion ». L’espace chauffeur utilise des onglets pour Courses, Gains et Traducteur.

### Sauvegarde des courses et dépenses

Les enregistrements vocaux reçus par l’application restent en attente dans la session si la transcription ou la sauvegarde cloud échoue. Pour une conservation sécurisée après la fin de session des courses, dépenses et données propriétaire, créez les tables Supabase avec le script [`supabase_driver_entries.sql`](supabase_driver_entries.sql), puis configurez côté serveur :

```toml
[supabase]
url = "https://VOTRE-PROJET.supabase.co"
secret_key = "sb_secret_..."
```

La clé secrète Supabase doit rester dans les **Secrets** Streamlit; l’application l’utilise uniquement côté serveur et associe les enregistrements à l’identité vérifiée. Les saisies en attente peuvent être synchronisées après le retour du réseau. Sans Supabase configuré, elles ne sont gardées que dans la session en cours. Une coupure avant l’envoi de l’enregistrement du téléphone au serveur nécessite de réessayer l’envoi.

### Commandes voyageurs visibles par les chauffeurs

Pour partager les demandes entre téléphones et les conserver après redémarrage, exécutez [`supabase_ride_requests.sql`](supabase_ride_requests.sql) dans l’éditeur SQL de Supabase. Le script migre aussi les états historiques `open` et `accepted`. Avec Supabase configuré, une demande apparaît automatiquement (actualisation toutes les 15 secondes) aux chauffeurs libres qui ont choisi la même ville, ligne et catégorie de taxi. L’acceptation réserve la course au premier chauffeur et l’affiche comme course en cours. Le voyageur suit les états, et peut annuler tant que la demande est en attente. À la fin de la course, le revenu MAD est ajouté une seule fois aux gains du chauffeur et l’état devient « Terminée ». Sans Supabase, les demandes sont partagées en mémoire entre les sessions ouvertes sur le même serveur et disparaissent au redémarrage.

## Parcours disponibles

L’interface TAXIYA utilise un thème sombre noir/blanc, des cartes sobres et des commandes blanches larges. Le Chauffeur peut activer le mode nuit ou repasser en thème clair. La présentation reprend les codes de réservation directe sans utiliser la marque ou les éléments propriétaires d’un autre service. Le parcours Voyageur donne la priorité à la destination, à l’estimation et à une commande principale; les réglages secondaires, l’avis et le signalement sont repliés et la carte passe en premier sur mobile. Le tableau Propriétaire place véhicules suivis, recettes, net et alertes dans une grille compacte et adaptative.

- **Voyageur** : choix des villes, points de départ/arrivée, petit ou grand taxi et nombre de voyageurs; compteur estimatif selon la distance et le type de taxi; espèces, carte ou portefeuille mobile, reçu téléchargeable, avis chauffeur avec étoiles/commentaire, signalement simple et traducteur de messages vers l’arabe/darija approximatif pour les langues proposées.
- **Chauffeur** : barre d’état Libre/Occupé, gains nets du jour et choix FR/Darija; onglets Courses, Gains et Traducteur. Les petits taxis voient les demandes de leur ville; les grands taxis filtrent par ville et destination de ligne. Les tarifs par passager des lignes proposées sont préremplis comme estimations modifiables. Chaque demande montre départ, arrivée, prix, distance et durée estimatives, avec Accepter/Ignorer et un lien Waze vers la prise en charge. La fin de course ajoute automatiquement le revenu à l’historique financier, sans double comptage lors d’un nouvel essai.
- **Propriétaire** : fiches chauffeur/véhicule réutilisables, recettes et courses manuelles par jour, totaux semaine/mois et calcul de la part convenue. Pour relier l’activité automatique, ajoutez le numéro du compte chauffeur au profil (même numéro que celui utilisé à la connexion); l’application agrège ses recettes et affiche son activité. Les recettes saisies manuellement couvrant la même date ne sont pas comptées deux fois. Le bilan s’exporte en CSV ou résumé WhatsApp. Les entretiens suivent dates et kilomètres, avec notes, alertes et coûts par véhicule. Le mode exemple utilise des données fictives isolées qui ne sont jamais envoyées sur Supabase.

## Limites de la maquette

Les tarifs, taux de change, durée de trajet et statistiques sont des estimations. Aucun paiement n’est débité et aucune licence n’est vérifiée. L’attente réelle n’est pas calculée en direct, car les positions des chauffeurs ne sont pas collectées. Les suggestions de demande ne sont pas connectées au trafic ou aux événements en direct. La disponibilité Grand Taxi et les départs restent dans la session. Le compteur du tableau Propriétaire indique les véhicules suivis; il ne représente pas leur disponibilité GPS. Waze s’ouvre via un lien et fournit la navigation complète dans son application. Sans Supabase, les données professionnelles sont partagées seulement en mémoire entre les sessions du même serveur et perdues au redémarrage; avec Supabase, exécutez les deux scripts SQL mentionnés ci-dessus. La clé Supabase doit être gardée dans les Secrets Streamlit côté serveur. Le mode de démonstration fondé sur un numéro non vérifié ne doit pas être utilisé tel quel comme contrôle d’accès en production. Les points de prise en charge et le prix ne sont que des estimations, les avis et signalements restent dans la session. L’interface s’adapte aux petits écrans avec des commandes élargies.

L’interprète utilise une reconnaissance vocale en ligne configurée pour l’arabe marocain (`ar-MA`). Pour la traduction, il essaie Google Cloud Translation si `GOOGLE_TRANSLATE_API_KEY` est configurée, puis le point d’accès public utilisé par Google Traduction, deux instances publiques LibreTranslate et MyMemory. Le traducteur voyageur accepte les langues du sélecteur et traduit vers l’arabe; les fournisseurs ne garantissent pas la darija marocaine, le résultat peut donc être en arabe standard. Ces services publics peuvent limiter ou interrompre les demandes. On peut configurer `MYMEMORY_EMAIL` pour augmenter le quota MyMemory. L’audio et le texte sont transmis à des services en ligne. L’usage anonyme de MyMemory est soumis à une limite quotidienne; consultez ses [conditions et quotas](https://mymemory.translated.net/doc/usagelimits.php). Si tous les services refusent la demande, l’application conserve la transcription et permet de réessayer.

Les trois commandes de lecture audio utilisent un lecteur audio intégré à Streamlit et une synthèse vocale MP3. Dans les paramètres **Secrets** de Streamlit Cloud, les valeurs optionnelles se déclarent ainsi (ne les ajoutez jamais à GitHub) :

```toml
GOOGLE_TRANSLATE_API_KEY = "votre-cle-api"
MYMEMORY_EMAIL = "votre-adresse-email"
```

Google Cloud Translation exige un projet Google Cloud et peut entraîner des frais au-delà de son quota gratuit mensuel; vérifiez les [tarifs officiels](https://cloud.google.com/translate/pricing). Les instances publiques peuvent être indisponibles ou appliquer leurs propres limites; une version de production devra intégrer des fournisseurs avec des conditions de disponibilité, confidentialité et volume adaptées.

Une version de production nécessitera des tarifs validés avec les opérateurs, un prestataire de paiement, un taux de change à jour, des adresses précises et des intégrations de réservation.

La source des limites communales indique les données de recensement HCP et les contributeurs OpenStreetMap (licence ODbL). Voir les [informations sur les données et licences](https://communes.pages.dev/fr/).
