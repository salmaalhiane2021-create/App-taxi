# TAXIYA — maquette Streamlit

Prototype d’une application de mobilité pour les visiteurs au Maroc : taxis licenciés, prix annoncé, paiement multidevise, points de prise en charge et reçu numérique. La maquette comprend aussi un tableau de bord chauffeur et un espace partenaires.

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

## Parcours disponibles

- **Voyageur** : choix d’un itinéraire, estimation en MAD/EUR/USD/GBP/CHF, moyen de paiement, points de prise en charge, réservation de démonstration et reçu téléchargeable.
- **Chauffeur** : revenus et courses d’exemple, indicateurs de satisfaction et visibilité partenaire.
- **Partenaires** : demande de pré-réservation d’un transfert hôtel, aéroport, gare ou stade.

## Limites de la maquette

Les tarifs, taux de change, points de prise en charge et statistiques sont des données d’exemple. Le bouton de réservation simule une confirmation : aucun paiement, transfert, réservation réelle ou vérification de licence n’est effectué. Une version de production nécessitera notamment des tarifs validés avec les opérateurs, un prestataire de paiement, une source de change à jour, les données géographiques officielles et les intégrations de réservation appropriées.
