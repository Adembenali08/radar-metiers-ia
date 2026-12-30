-- Quels départements ont le plus d'offres ?
SELECT departement, COUNT(*) AS nombre
FROM offres_propres
WHERE departement IS NOT NULL
GROUP BY departement
ORDER BY nombre DESC
LIMIT 10;