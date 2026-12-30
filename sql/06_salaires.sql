-- Les salaires sont-ils par heure, par jour, par mois ou par an ?
SELECT CASE
           WHEN salaire_min < 100   THEN 'heure ou erreur'
           WHEN salaire_min < 900   THEN 'jour'
           WHEN salaire_min < 10000 THEN 'mois'
           ELSE 'an'
       END AS periode,
       COUNT(*) AS nombre,
       MIN(salaire_min) AS plus_petit,
       MAX(salaire_min) AS plus_grand
FROM offres_propres
WHERE salaire_min IS NOT NULL
GROUP BY periode
ORDER BY nombre DESC;