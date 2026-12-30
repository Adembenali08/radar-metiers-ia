-- Une ligne par offre et par métier, avec un salaire annuel
SELECT DISTINCT recherches.metier,
       offres_propres.id,
       (offres_propres.salaire_min + offres_propres.salaire_max) / 2 AS salaire
FROM offres_propres
JOIN offres_recherches ON offres_recherches.offre_id = offres_propres.id
JOIN recherches ON recherches.id = offres_recherches.recherche_id
WHERE offres_propres.salaire_min >= 10000;