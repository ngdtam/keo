# Concepts

> Shared domain vocabulary for this project — entities, named processes, and status concepts with project-specific meaning. Seeded with core domain vocabulary, then accretes as ce-compound captures and refreshes learnings; direct edits are fine. Glossary only, not a spec or catch-all.

## Library & Catalog

### On-Disk Track
A library song backed by a verified local audio file in the music folder.

Only an On-Disk Track counts as fulfilled when verifying a completed download or suppressing re-download requests. Deleting an On-Disk Track's file without removing its library entry turns it into a **Missing Track**.

### Bookmarked Track
A library song tracked for album organization or future downloading that has no local audio file yet.

A Bookmarked Track counts as tracked for history deduplication and release organization, but it is not an **On-Disk Track**; download flows that target missing items must treat it as eligible to queue rather than already fulfilled.

### Missing Track
A previously downloaded library song whose local audio file is no longer in the music folder.

Deleting a file to the **Recycle Bin** transitions an **On-Disk Track** into a Missing Track while preserving its metadata and **Release Group** membership. Unlike a **Bookmarked Track**, a Missing Track does not block new download submissions so the user can re-download it cleanly.

### Release Group
A logical album, EP, or single grouping shared across all tracks belonging to the same release.

Release Group membership anchors library grouping and protects a release's canonical title and track numbering from being overwritten by inconsistent per-track audio tags or upstream catalog edits. Depending on release type and track count, a Release Group is presented under Albums or **Non-Albums**.

### Non-Albums
The library section holding standalone singles and short multi-track singles rather than full albums.

A **Release Group** tagged upstream as a single stays in Non-Albums only while it looks like a true single or maxi-single; full multi-track albums mistagged as singles by upstream catalogs are promoted out of Non-Albums into Albums.

### Synthetic ID
A non-YouTube track identifier assigned to songs imported from external metadata catalogs (such as MusicBrainz or Deezer) rather than YouTube Music.

A Synthetic ID uniquely identifies a library entry (including a **Bookmarked Track**) but does not resolve directly to a YouTube Music stream, so downloaders resolve it via YouTube Music search + title/artist matching (falling back to `ytsearch1:`) while keeping the original Synthetic ID on the library record.

## Discovery & Downloads

### Review Queue
The triage queue of recently played YouTube Music history items that are not yet **On-Disk Tracks**.
*Avoid:* Needs review

Items enter the Review Queue during history pulls and remain until the user queues a download, picks a catalog match, or dismisses them. If a queued item turns out to already be an **On-Disk Track**, the triage action clears it from the Review Queue instead of leaving a stale entry behind.

### Cookie Gate
The pre-download eligibility check that verifies valid, fresh YouTube Music Premium cookies are available before allowing high-bitrate or lossless-configured downloads to run.

The Cookie Gate guards every premium-configured download path, including direct YouTube downloads, so missing, free-tier, or expired cookies fail fast instead of silently downgrading audio quality.

### Recycle Bin
The retention trash area inside the music folder where deleted audio files and their lyric sidecars are moved before permanent removal.

Moving a file to the Recycle Bin preserves the song's library record as a **Missing Track** and keeps lyric sidecars paired with their audio file during both deletion and restoration.
