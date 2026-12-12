**Read Hacker News front pages, items, users and full-text search from your AI agent**

A Model Context Protocol (MCP) server that exposes Hacker News' public APIs for browsing stories, reading comment threads, looking up user profiles and searching the full archive.


## Overview

The Hacker News MCP Server provides read-only access to Hacker News data through two public sources, the official Hacker News API and the Algolia-hosted HN Search API. No credentials are required:

- Browse the top, new, best, Ask HN, Show HN and job story lists
- Fetch any item (story, comment, job, poll, pollopt) or user profile, and watch recent changes
- Full-text search sorted by relevance or date, and fetch a whole comment tree in one call

Perfect for:

- Tracking what is trending on Hacker News and summarizing front-page discussions
- Researching a topic, company or author across stories and comments
- Reading and analysing entire comment threads for sentiment or key arguments


## Tools


<details>
<summary><code>get_item</code> — Get one item by id</summary>

Returns one Hacker News item by id (story, comment, job, Ask HN, poll or pollopt). Fields vary by item type, and deleted or dead items keep only a few of them. `kids` are comment ids to fetch with get_item, and `by` is a username for get_user. An unknown id returns a 404 error. To get a story's whole comment tree in one call, use get_item_thread instead.

**Inputs:**
```
- `id` (integer, required) — The item's unique id, as in `/v0/item/<id>.json`. Must be a non-negative integer.
```

**Output `data` schema:**

```typescript
{
  id: number;
  deleted: boolean | null;
  type: string | null;        // "job", "story", "comment", "poll" or "pollopt"
  by: string | null;          // Username of the item's author
  time: number | null;        // Creation date, in Unix time
  text: string | null;        // HTML
  dead: boolean | null;
  parent: number | null;
  poll: number | null;
  kids: number[] | null;
  url: string | null;
  score: number | null;
  title: string | null;       // HTML
  parts: number[] | null;
  descendants: number | null;
}
```

</details>


<details>
<summary><code>get_max_item_id</code> — Get the current largest item id</summary>

Returns the current largest Hacker News item id as `max_id`. Walk backward from it with get_item to discover items.

**Inputs:**
```
(none)
```

**Output `data` schema:**

```typescript
{
  max_id: number;
}
```

</details>


<details>
<summary><code>get_updates</code> — Get recently changed items and profiles</summary>

Returns the ids of recently changed items (`items`, for get_item) and the usernames of recently changed profiles (`profiles`, for get_user).

**Inputs:**
```
(none)
```

**Output `data` schema:**

```typescript
{
  items: number[];
  profiles: string[];
}
```

</details>


<details>
<summary><code>get_user</code> — Get a public user profile</summary>

Returns a public Hacker News user profile by case-sensitive username: id, created time (Unix), karma, about text (HTML) and submitted item ids, which can be a long list and are fetched with get_item. Only users with public activity (comments or story submissions) are available, and about and submitted may be absent.

**Inputs:**
```
- `id` (string, required) — The user's unique username. Case-sensitive: `jl` finds the profile, `JL` does not.
```

**Output `data` schema:**

```typescript
{
  id: string;
  created: number | null;
  karma: number | null;
  about: string | null;
  submitted: number[] | null;
}
```

</details>


<details>
<summary><code>list_top_stories</code> — List top story ids</summary>

Returns up to 500 top story ids in the order the Hacker News front page ranks them; the list also contains jobs. Returns ids only in one response with no pagination, so fetch each with get_item for details.

**Inputs:**
```
(none)
```

**Output `data` schema:**

```typescript
{
  ids: number[];
}
```

</details>


<details>
<summary><code>list_new_stories</code> — List newest story ids</summary>

Returns up to 500 of the newest story ids. Returns ids only in one response with no pagination, so fetch each with get_item for details.

**Inputs:**
```
(none)
```

**Output `data` schema:**

```typescript
{
  ids: number[];
}
```

</details>


<details>
<summary><code>list_best_stories</code> — List best story ids</summary>

Returns the ids of the best stories; the provider states no maximum count. Returns ids only in one response with no pagination, so fetch each with get_item for details.

**Inputs:**
```
(none)
```

**Output `data` schema:**

```typescript
{
  ids: number[];
}
```

</details>


<details>
<summary><code>list_ask_stories</code> — List latest Ask HN story ids</summary>

Returns up to 200 of the latest Ask HN story ids; the list can be shorter. Returns ids only in one response with no pagination, so fetch each with get_item for details.

**Inputs:**
```
(none)
```

**Output `data` schema:**

```typescript
{
  ids: number[];
}
```

</details>


<details>
<summary><code>list_show_stories</code> — List latest Show HN story ids</summary>

Returns up to 200 of the latest Show HN story ids; the list can be shorter. Returns ids only in one response with no pagination, so fetch each with get_item for details.

**Inputs:**
```
(none)
```

**Output `data` schema:**

```typescript
{
  ids: number[];
}
```

</details>


<details>
<summary><code>list_job_stories</code> — List latest job story ids</summary>

Returns up to 200 of the latest job story ids; the list can be shorter. Returns ids only in one response with no pagination, so fetch each with get_item for details.

**Inputs:**
```
(none)
```

**Output `data` schema:**

```typescript
{
  ids: number[];
}
```

</details>


<details>
<summary><code>search_items</code> — Full-text search sorted by relevance</summary>

Searches Hacker News stories and comments by full text, sorted by relevance, then points, then number of comments. Returns hits plus pagination info (`page`, `nbPages`, `nbHits`); page through with `page` until `nbPages` is reached. Hits mix stories and comments and the fields present depend on the hit type; use tags=story or tags=comment to get one kind. Only the first 1000 results of a query are reachable, so narrow with `numeric_filters` on `created_at_i` windows to go further. A hit's `objectID` is the item id for get_item or get_item_thread. For newest-first results use search_by_date.

**Inputs:**
```
- `query` (string, optional) — Full-text query. Omit or leave empty to match everything. Advanced syntax is on: a quoted phrase such as `"new york"` narrows to exact phrase matches, and `-word` excludes a word.
- `tags` (string, optional) — Filter on a specific tag. Available tags: `story`, `comment`, `poll`, `pollopt`, `job`, `show_hn`, `ask_hn`, `front_page`, `author_<USERNAME>` (e.g. `author_pg`), `story_<ID>` (e.g. `story_8863`; matches that story and all its comments). Write `author_pg`, not `author_:pg` (the latter returns 0 hits). Tags are ANDed by default and can be ORed inside parentheses: `author_pg,(story,poll)` means `author=pg AND (type=story OR type=poll)`. An unknown tag returns zero hits, not an error.
- `numeric_filters` (string, optional) — Filter on a numerical condition using `<`, `<=`, `=`, `>` or `>=`. Available numerical fields: `created_at_i`, `points`, `num_comments`. Several conditions are comma-separated and ANDed, e.g. `created_at_i>X,created_at_i<Y` (X, Y in Unix seconds). Invalid syntax returns HTTP 400.
- `page` (integer, optional) — Page number, starting at 0. Negative values are rejected. A page past the last returns no hits. Only the first 1000 results of a query can be paged through.
- `hits_per_page` (integer, optional) — Number of results per page. Defaults to 20 when omitted. Values above 1000 are clamped to 1000. 0 returns no hits; negative values are rejected.
- `restrict_searchable_attributes` (string, optional) — Restrict which attribute is searched, e.g. `url` to match URLs only. An attribute that is not searchable returns HTTP 400.
```

**Output `data` schema:**

```typescript
{
  hits: {
    objectID: string;           // The item id, as a string
    author: string;
    created_at: string;
    created_at_i: number;
    updated_at: string;
    title: string | null;
    url: string | null;
    points: number | null;
    num_comments: number | null;
    story_text: string | null;
    comment_text: string | null;
    story_id: number | null;
    story_title: string | null;
    story_url: string | null;
    parent_id: number | null;
    children: number[] | null;
    job_text: string | null;
    parts: number[] | null;
    _tags: string[];
    _highlightResult: { [key: string]: any } | null;
  }[];
  page: number;
  nbHits: number;
  nbPages: number;
  hitsPerPage: number;
  processingTimeMS: number;
  query: string;
  params: string;
  exhaustiveNbHits: boolean | null;
  exhaustiveTypo: boolean | null;
  exhaustive: { [key: string]: any } | null;
  processingTimingsMS: { [key: string]: any } | null;
  serverTimeMS: number | null;
}
```

</details>


<details>
<summary><code>search_by_date</code> — Full-text search sorted by date</summary>

Searches Hacker News stories and comments by full text, sorted by date with the most recent first. Returns hits plus pagination info (`page`, `nbPages`, `nbHits`); page through with `page` until `nbPages` is reached. Hits mix stories and comments and the fields present depend on the hit type; use tags=story or tags=comment to get one kind. Only the first 1000 results of a query are reachable, so narrow with `numeric_filters` on `created_at_i` windows to go further. A hit's `objectID` is the item id for get_item or get_item_thread. For relevance ranking use search_items.

**Inputs:**
```
- `query` (string, optional) — Full-text query. Omit or leave empty to match everything. Advanced syntax is on: a quoted phrase such as `"new york"` narrows to exact phrase matches, and `-word` excludes a word.
- `tags` (string, optional) — Filter on a specific tag. Available tags: `story`, `comment`, `poll`, `pollopt`, `job`, `show_hn`, `ask_hn`, `front_page`, `author_<USERNAME>` (e.g. `author_pg`), `story_<ID>` (e.g. `story_8863`; matches that story and all its comments). Write `author_pg`, not `author_:pg` (the latter returns 0 hits). Tags are ANDed by default and can be ORed inside parentheses: `author_pg,(story,poll)` means `author=pg AND (type=story OR type=poll)`. An unknown tag returns zero hits, not an error.
- `numeric_filters` (string, optional) — Filter on a numerical condition using `<`, `<=`, `=`, `>` or `>=`. Available numerical fields: `created_at_i`, `points`, `num_comments`. Several conditions are comma-separated and ANDed, e.g. `created_at_i>X,created_at_i<Y` (X, Y in Unix seconds). Invalid syntax returns HTTP 400.
- `page` (integer, optional) — Page number, starting at 0. Negative values are rejected. A page past the last returns no hits. Only the first 1000 results of a query can be paged through.
- `hits_per_page` (integer, optional) — Number of results per page. Defaults to 20 when omitted. Values above 1000 are clamped to 1000. 0 returns no hits; negative values are rejected.
- `restrict_searchable_attributes` (string, optional) — Restrict which attribute is searched, e.g. `url` to match URLs only. An attribute that is not searchable returns HTTP 400.
```

**Output `data` schema:**

```typescript
{
  hits: {
    objectID: string;           // The item id, as a string
    author: string;
    created_at: string;
    created_at_i: number;
    updated_at: string;
    title: string | null;
    url: string | null;
    points: number | null;
    num_comments: number | null;
    story_text: string | null;
    comment_text: string | null;
    story_id: number | null;
    story_title: string | null;
    story_url: string | null;
    parent_id: number | null;
    children: number[] | null;
    job_text: string | null;
    parts: number[] | null;
    _tags: string[];
    _highlightResult: { [key: string]: any } | null;
  }[];
  page: number;
  nbHits: number;
  nbPages: number;
  hitsPerPage: number;
  processingTimeMS: number;
  query: string;
  params: string;
  exhaustiveNbHits: boolean | null;
  exhaustiveTypo: boolean | null;
  exhaustive: { [key: string]: any } | null;
  processingTimingsMS: { [key: string]: any } | null;
  serverTimeMS: number | null;
}
```

</details>


<details>
<summary><code>get_item_thread</code> — Get an item with its full comment tree</summary>

Returns one Hacker News item with its entire nested comment tree in a single call, instead of one get_item call per comment. The tree for a popular story can be very large. Returns 404 for an unknown or deleted id; ids from search hits (`objectID`) can be passed here.

**Inputs:**
```
- `id` (integer, required) — The item id (story, comment, poll, pollopt or job). Must be a non-negative integer.
```

**Output `data` schema:**

```typescript
{
  id: number;
  created_at: string;
  created_at_i: number;
  author: string | null;
  title: string | null;
  url: string | null;
  text: string | null;
  points: number | null;
  parent_id: number | null;
  story_id: number | null;
  type: string;               // "story", "comment", "poll", "pollopt" or "job"
  options: number[];          // Poll option ids; empty for everything else
  children: ThreadNode[];     // Same fields as this object, each with its own children
}
```

</details>


## API Parameters Reference

<details>
<summary><strong>Response Envelope</strong></summary>

Every tool returns the same top-level envelope. Only `data` varies per tool.

```json
// Success
{
  "success": true,
  "statusCode": 200,
  "retriable": false,
  "retry_after_seconds": null,
  "error": null,
  "data": { ... }
}

// Error
{
  "success": false,
  "statusCode": 400,
  "retriable": false,
  "retry_after_seconds": null,
  "error": { "code": "{ERROR_CODE}", "message": "{description}", "details": {} },
  "data": null
}
```

- `retriable` — `true` when it is safe to retry (rate limit, network error, 503). `false` for validation errors.
- `retry_after_seconds` — seconds to wait before retrying; present only when `retriable` is `true` and the upstream specifies a delay.
- `error.code` — machine-readable string: `VALIDATION_ERROR`, `UPSTREAM_ERROR`, `SERVER_ERROR`.

</details>

<details>
<summary><strong>Common Parameters</strong></summary>

- `id` — Numeric item id for `get_item` and `get_item_thread`; case-sensitive username for `get_user`.
- `query` — Full-text query for `search_items` and `search_by_date`. Supports quoted phrases and `-word` exclusion.
- `tags` — Tag filter for the search tools, ANDed by default, ORed inside parentheses.
- `numeric_filters` — Comma-separated numeric conditions on `created_at_i`, `points` and `num_comments`.
- `page` / `hits_per_page` — Pagination for the search tools. `page` starts at 0; only the first 1000 results of a query are reachable.

</details>

<details>
<summary><strong>Resource Formats</strong></summary>

**Item id:**

```
Non-negative integer
Example: 8863
```

**Username:**

```
Case-sensitive string
Example: pg
```

**Tag filter:**

```
story | comment | poll | pollopt | job | show_hn | ask_hn | front_page | author_<USERNAME> | story_<ID>
Example: author_pg,(story,poll)
```

**Numeric filter:**

```
<field><operator><value>, comma-separated; fields: created_at_i, points, num_comments
Example: created_at_i>1700000000,points>=100
```

</details>


## Authentication

None. This server needs no credentials. It reads two public data sources: the official [Hacker News API](https://github.com/HackerNews/API) and the Algolia-hosted [HN Search API](https://hn.algolia.com/api).


## Troubleshooting

<details>
<summary><strong>Insufficient Credits</strong></summary>

- **Cause:** API calls have exceeded your request limits
- **Solution:**
  1. Check credit usage in your Curious Layer dashboard
  2. Upgrade to a paid plan or add credits for higher limits
  3. Contact support for credit adjustments

</details>

<details>
<summary><strong>Malformed Request Payload</strong></summary>

- **Cause:** JSON payload is invalid or missing required fields
- **Solution:**
  1. Validate JSON syntax before sending
  2. Ensure all required tool parameters are included
  3. Check parameter types match expected values (for example `id` is a non-negative integer for `get_item` and a string for `get_user`)

</details>

<details>
<summary><strong>Server Not Found</strong></summary>

- **Cause:** Incorrect server name in the API endpoint
- **Solution:**
  1. Verify endpoint format: `{server-name}/mcp/{tool-name}`
  2. Use correct server name from documentation
  3. Check available servers in your Curious Layer account

</details>

<details>
<summary><strong>Item or User Not Found</strong></summary>

- **Cause:** The id does not exist, the item was deleted, or the username has the wrong case or no public activity
- **Solution:**
  1. Check the item id, for example against a search hit's `objectID`
  2. Usernames are case-sensitive: `jl` finds the profile, `JL` does not
  3. Only users with public comments or story submissions are available

</details>

<details>
<summary><strong>Search Returns No Hits or HTTP 400</strong></summary>

- **Cause:** An unknown tag returns zero hits, and invalid `numeric_filters` syntax or a non-searchable `restrict_searchable_attributes` value returns HTTP 400
- **Solution:**
  1. Write tags as `author_pg`, not `author_:pg`
  2. Use `<`, `<=`, `=`, `>` or `>=` in `numeric_filters`, comma-separated, on `created_at_i`, `points` or `num_comments`
  3. Only the first 1000 results of a query can be paged through; narrow with `created_at_i` windows

</details>

<details>
<summary><strong>Hacker News API Error</strong></summary>

- **Cause:** An upstream Hacker News API or HN Search API returned an error or timed out
- **Solution:**
  1. Retry after a short delay if `retriable` is `true`
  2. Review the error message for specific details
  3. For very large threads, prefer `get_item` on individual comments over `get_item_thread`

</details>

---

<details>
<summary><strong>Resources</strong></summary>

- **[Hacker News API Documentation](https://github.com/HackerNews/API)** — Official API reference
- **[HN Search API Reference](https://hn.algolia.com/api)** — Algolia-hosted search endpoint reference
- **[FastMCP Docs](https://gofastmcp.com/v2/getting-started/welcome)** — FastMCP specification
- **[FastMCP Credentials](https://pypi.org/project/fastmcp-credentials/)** — FastMCP Credentials package for credential handling


</details>
