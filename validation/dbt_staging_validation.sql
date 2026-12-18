select
    count(*) as total_records,
    count(distinct user_id) as unique_users,
    count(*) - count(distinct user_id) as duplicate_records
from CDEBITE_DB.STAGING.STG_POSTGRES__USERS;