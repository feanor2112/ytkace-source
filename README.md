# YTKACE SideStore source

Personal, self-updating SideStore/AltStore source for [YTKACE](https://github.com/itzzace/ytkace).

Add this URL in SideStore → Sources:

```
https://raw.githubusercontent.com/feanor2112/ytkace-source/main/source.json
```

- Downloads point directly at the official `itzzace/ytkace` release IPAs (the iOS 17+ build). Nothing is re-hosted.
- A GitHub Action checks upstream every 4 hours and updates `source.json`.
- `version` is the **YouTube** version inside the IPA (that's what SideStore checks). Caveat: a YTKACE release that keeps the same YouTube base won't show as an update.
