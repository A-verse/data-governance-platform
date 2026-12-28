select movie_id, tag_id, relevance_score
from {{ ref('stg_genome_scores') }}
where relevance_score between 0 and 1
