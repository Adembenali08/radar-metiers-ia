-- Offres trouvées pour un seul métier, pour entraîner le modèle
SELECT
    o.id,
    o.titre,
    o.entreprise,
    o.description,
    MIN(r.metier) AS metier
FROM offres_propres AS o
JOIN offres_recherches AS l ON l.offre_id = o.id
JOIN recherches AS r ON r.id = l.recherche_id
GROUP BY o.id
HAVING COUNT(DISTINCT r.metier) = 1
ORDER BY o.id;
