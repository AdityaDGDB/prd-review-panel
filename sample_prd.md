# Smart Shuffle for Cadence

## Problem
Listeners on Cadence skip a lot when shuffle plays songs that don't fit their mood. Shuffle feels random in a bad way, and our users tell us they keep switching playlists.

## Users
Free and premium listeners who use shuffle on their own playlists, mostly on mobile.

## Solution
Use an LLM to reorder the shuffle queue so songs flow better: similar energy and BPM next to each other, and a short "why this song" note under each track. Users can turn it on with a toggle on the playlist screen.

## Requirements
- Toggle on every playlist
- Reorder the next 20 songs in under 2 seconds
- Show a one-line reason for each song
- Works offline with the last generated order

## Timeline
Build in Q1, ship to everyone in Q2.
