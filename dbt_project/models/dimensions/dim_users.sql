select user_id
from (
    select user_id from {{ ref('stg_ratings') }}
    union
    select user_id from {{ ref('stg_tags') }}
) users
