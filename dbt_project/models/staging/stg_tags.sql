select
    cast(userId as integer) as user_id,
    cast(movieId as integer) as movie_id,
    trim(tag) as tag,
    to_timestamp(cast(timestamp as bigint)) as tagged_at
from {{ ref('tags') }}
