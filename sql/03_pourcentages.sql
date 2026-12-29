-- Pour chaque métier, quel pourcentage des offres contient chaque compétence ?
SELECT detail.metier,
       detail.competence,
       ROUND(100.0 * detail.nombre_offres / total.nombre_offres, 1) AS pourcentage
FROM recherches AS detail
JOIN recherches AS total ON detail.metier = total.metier
WHERE detail.competence IS NOT NULL
  AND total.competence IS  NULL
ORDER BY detail.metier, pourcentage DESC;