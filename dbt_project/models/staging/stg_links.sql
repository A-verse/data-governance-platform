select
    cast(movieId as integer) as movie_id,
    nullif(cast(imdbId as varchar), '0') as imdb_id,
    nullif(cast(tmdbId as varchar), '0') as tmdb_id
from {{ ref('links') }}
