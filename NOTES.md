Filtered freshers before deduping so eligible posts are not hidden by older duplicates; fixed range parsing and case-insensitive city/duplicate matching.
Added `search()` plus a standard-library `/jobs` JSON endpoint, sorted newest first.
Added a responsive fresher-job page with city and text filters.
Dropped separate server/entry-point modules to keep it small; no hosting target was provided for live deployment.
