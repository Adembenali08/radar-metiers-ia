-- Quelles compétences sont les plus demandées pour un AI Engineer ?
SELECT competence, nombre_offres
FROM recherches
WHERE metier = 'ai engineer'
  AND competence  IS NOT NULL
ORDER BY nombre_offres  DESC;