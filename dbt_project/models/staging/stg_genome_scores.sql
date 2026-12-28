select
    cast(movieId as integer) as movie_id,
    cast(tagId as integer) as tag_id,
    cast(relevance as double) as relevance_score
from {{ ref('genome_scores') }}
