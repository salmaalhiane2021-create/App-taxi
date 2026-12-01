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

L’accès est bloqué tant qu’aucun fournisseur d’identité n’est configuré. Pour une confirmation du numéro par SMS, configurez Twilio Verify ci-dessous. Vous pouvez aussi configurer un client OpenID Connect (OIDC), par exemple Google, avec ces valeurs dans les **Secrets** de Streamlit Cloud (ou `.streamlit/secrets.toml` en local) :

```toml
[auth]
redirect_uri = "https://VOTRE-APP.streamlit.app/oauth2callback"
cookie_secret = "REMPLACER_PAR_UN_SECRET_LONG_ET_ALEATOIRE"
client_id = "VOTRE_CLIENT_ID"
client_secret = "VOTRE_CLIENT_SECRET"
server_metadata_url = "https://accounts.google.com/.well-known/openid-configuration"
```

Enregistrez aussi l’adresse de redirection affichée ci-dessus dans la configuration du fournisseur OIDC. Ne publiez jamais `client_secret` ou `cookie_secret` sur GitHub. Une fois un fournisseur OIDC ou SMS configuré, l’application exige une identité vérifiée avant d’afficher les espaces et propose la déconnexion.

### Connexion rapide par téléphone

Pour activer l’accès par SMS sans formulaire d’inscription, créez un service Twilio Verify et une clé API Twilio, puis ajoutez ces secrets à Streamlit Cloud :

```toml
[twilio]
api_key_sid = "SK..."
api_key_secret = "..."
verify_service_sid = "VA..."
```

Le chauffeur saisit son numéro au format international (un numéro marocain commençant par `06` ou `07` est converti automatiquement), reçoit un code à usage unique, puis accède à l’application sans formulaire d’inscription. L’envoi des SMS dépend du compte Twilio, de ses tarifs et de ses limites. Sans Twilio ni OIDC configuré, l’accès démo demande un numéro mais ne le vérifie pas par SMS; les données démo restent limitées à la session.

### Sauvegarde des courses et dépenses

Les enregistrements vocaux reçus par l’application restent en attente dans la session si la transcription ou la sauvegarde cloud échoue. Pour une conservation sécurisée après la fin de session des courses, dépenses et données propriétaire, créez les tables Supabase avec le script [`supabase_driver_entries.sql`](supabase_driver_entries.sql), puis configurez côté serveur :

```toml
[supabase]
url = "https://VOTRE-PROJET.supabase.co"
secret_key = "sb_secret_..."
```

La clé secrète Supabase doit rester dans les **Secrets** Streamlit; l’application l’utilise uniquement côté serveur et associe les enregistrements à l’identité vérifiée. Les saisies en attente peuvent être synchronisées après le retour du réseau. Sans Supabase configuré, elles ne sont gardées que dans la session en cours. Une coupure avant l’envoi de l’enregistrement du téléphone au serveur nécessite de réessayer l’envoi.

### Commandes voyageurs visibles par les chauffeurs

Pour partager les demandes entre téléphones et les conserver après redémarrage, exécutez aussi [`supabase_ride_requests.sql`](supabase_ride_requests.sql) dans l’éditeur SQL de Supabase. Avec Supabase configuré, une demande apparaît automatiquement (actualisation toutes les 15 secondes) aux chauffeurs disponibles qui ont choisi la même ville de destination et le même type de taxi. Le premier chauffeur qui l’accepte la retire de la liste des demandes ouvertes. Sans Supabase, les demandes sont partagées en mémoire entre les sessions ouvertes sur le même serveur et disparaissent au redémarrage.

## Parcours disponibles

- **Voyageur** : choix des villes, points de départ/arrivée, petit ou grand taxi et nombre de voyageurs; compteur estimatif selon la distance et le type de taxi; espèces, carte ou portefeuille mobile, reçu téléchargeable, avis chauffeur avec étoiles/commentaire et signalement simple. La demande est envoyée aux chauffeurs correspondants.
- **Chauffeur** : choix de l’interface en français ou darija; les options des petits et grands taxis, les dépenses, les motifs de signalement et les langues de traduction suivent ce choix. Mode nuit et gros boutons. Le tableau du jour distingue recettes, espèces, dépenses (gasoil, essence, lavage, réparation) et net restant, avec un exemple de journée et une saisie rapide à un montant. Les petits taxis voient des repères de zones; les grands taxis suivent places, ligne et départ. Les chauffeurs voient les commandes correspondant à leur ville de destination et à leur type de taxi, actualisées toutes les 15 secondes, puis peuvent accepter une commande. Dictée vocale, traduction audio et signalement séparé sont aussi disponibles.
- **Propriétaire** : fiches chauffeur/véhicule réutilisables, recettes et courses par jour, totaux semaine/mois, calcul de la part convenue et des sommes déjà versées/restantes. Le bilan filtre aujourd’hui/semaine/mois et s’exporte en CSV ou résumé WhatsApp. Les entretiens suivent dates et kilomètres, avec alertes proches/dépassées et coûts cumulés par véhicule. Le mode exemple utilise des données fictives isolées qui ne sont jamais envoyées sur Supabase.

## Limites de la maquette

Les tarifs, taux de change et statistiques sont des estimations. Les repères de demande des petits taxis ne sont pas connectés au trafic ni aux événements en direct. Les départs des grands taxis restent dans la session. La liste des communes urbaines est chargée depuis l’[API Communes du Maroc](https://communes.pages.dev/fr/docs/api/) et mise en cache 24 heures; les traductions réussies sont mises en cache 30 minutes et les audios générés une heure pour éviter les appels répétés. Il faut une connexion Internet pour charger la liste complète ; une liste réduite est prévue en secours. Les points nommés sont des repères indicatifs; les coordonnées de la carte désignent le centre approximatif des communes et ne remplacent pas une adresse précise. Le tarif affiché est estimatif; aucun paiement n’est débité et aucune licence n’est vérifiée. Les avis et signalements restent dans la session. Les recettes et dépenses sont conservées dans Supabase si configuré et si la table `driver_finance` du script SQL est créée; sans cela, la saisie financière est conservée pendant la session uniquement. L’écran utilise une mise en page adaptée aux petits écrans, avec les colonnes empilées et les boutons élargis.

L’interprète utilise une reconnaissance vocale en ligne configurée pour l’arabe marocain (`ar-MA`). Pour la traduction, il essaie Google Cloud Translation si `GOOGLE_TRANSLATE_API_KEY` est configurée, puis le point d’accès public utilisé par Google Traduction, deux instances publiques LibreTranslate et MyMemory. Ces services publics peuvent limiter ou interrompre les demandes. On peut configurer `MYMEMORY_EMAIL` pour augmenter le quota MyMemory. L’audio et le texte sont transmis à des services en ligne. L’usage anonyme de MyMemory est soumis à une limite quotidienne; consultez ses [conditions et quotas](https://mymemory.translated.net/doc/usagelimits.php). Si tous les services refusent la demande, l’application conserve la transcription et permet de réessayer.

Les trois commandes de lecture audio utilisent un lecteur audio intégré à Streamlit et une synthèse vocale MP3. Dans les paramètres **Secrets** de Streamlit Cloud, les valeurs optionnelles se déclarent ainsi (ne les ajoutez jamais à GitHub) :

```toml
GOOGLE_TRANSLATE_API_KEY = "votre-cle-api"
MYMEMORY_EMAIL = "votre-adresse-email"
```

Google Cloud Translation exige un projet Google Cloud et peut entraîner des frais au-delà de son quota gratuit mensuel; vérifiez les [tarifs officiels](https://cloud.google.com/translate/pricing). Les instances publiques peuvent être indisponibles ou appliquer leurs propres limites; une version de production devra intégrer des fournisseurs avec des conditions de disponibilité, confidentialité et volume adaptées.

Une version de production nécessitera des tarifs validés avec les opérateurs, un prestataire de paiement, un taux de change à jour, des adresses précises et des intégrations de réservation.

La source des limites communales indique les données de recensement HCP et les contributeurs OpenStreetMap (licence ODbL). Voir les [informations sur les données et licences](https://communes.pages.dev/fr/).
