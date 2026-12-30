-- Quelles annonces ont le même titre et la même entreprise ?
SELECT titre, entreprise, COUNT(*) AS nombre
FROM offres
GROUP BY titre, entreprise
HAVING nombre > 1
ORDER BY nombre DESC;