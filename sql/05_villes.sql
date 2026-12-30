-- Quelles villes ont le plus d'offres ?
SELECT ville, COUNT(*) AS nombre
FROM offres_propres
GROUP BY ville
ORDER BY nombre DESC
LIMIT 10;

-- Quels départements ont le plus d'offres ?
SELECT departement, COUNT(*) AS nombre
FROM offres_propres
WHERE departement IS NOT NULL
GROUP BY departement
ORDER BY nombre DESC
LIMIT 10;