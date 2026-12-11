# Content Strategist pull

Run `/workspace/pipeline/content-pull/run.sh [--out DIR] [--no-bookings] [--dry-run]`.
Reads Instagram posts, latest metrics, tags, topics, followers, attribution and sync state from D1. Makes 0 Composio calls. Optional Twenty GraphQL reads refresh anonymized booking attribution in one D1 batch; no email or raw UTM values are stored. Canceled bookings remain in storage and are excluded from scoring.

Writes ig-reels.json, ig-reels.csv, performance.md, insights.json and insights.md to the shared KB performance directory by default. JSON insights contain 90- and 30-day windows. --out selects a writable destination. --dry-run still writes files and reads Twenty, but never writes D1. --no-bookings skips Twenty and uses existing D1 attribution. Missing Twenty credentials also skips Twenty.

The wrapper loads credentials from ~/.secrets without printing them. D1 is refreshed by the separate Instagram sync every 30 minutes. performance.md warns if the last successful Instagram sync is missing or older than three hours, displaying its PT timestamp. This does not change the existing perf-log scripts or scheduled routines.
