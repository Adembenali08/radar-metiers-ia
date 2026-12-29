-- Quel métier a le plus d'offres ?
SELECT metier, nombre_offres
FROM recherches
WHERE competence IS NULL
ORDER BY nombre_offres DESC;