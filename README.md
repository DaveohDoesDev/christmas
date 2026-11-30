# Christmas List

A Christmas-themed gift-idea checklist for the family. Each person gets a gift tag where you add ideas and mark them **idea → bought → wrapped**.

## Run it

```sh
cd ~/repos/personal/christmas
python3 server.py
```

Open http://localhost:1225 on the Mac mini, or http://Davids-Mac-mini.local:1225 from any phone or laptop on the home Wi-Fi. Press Ctrl+C to stop it.

## How to use it

- Type an idea in a tag and press **Add**.
- Click the box next to an idea to cycle it: idea → bought (green ✓) → wrapped (red 🎀) → back to idea.
- Double-click an idea to edit it. Click × to delete it (you get a few seconds to undo).
- The red **Stocking stuffers** band above the tags is one shared list for small things that aren't for a specific person. It works the same way as the tags.
- The **Gift ideas** tab has three starter ideas per person, each with a rough price, a search link, and a button that adds it to that person's tag. They live in `public/suggestions.json`, which is kept out of git like `data.json`.
- The **Stocking ideas** tab has a handful of small ideas per person. Tap one to add it to the Stocking stuffers list, labeled with the person's name. They live in `public/stocking-ideas.json`, also kept out of git.
- Each idea shows an estimated price. Click it to change or clear it.
- The **Dashboard** tab shows the total if you bought every idea, how much you've spent so far (bought or wrapped), and a bar per person. There's also a table view.
- The filters at the top show everyone, only people with no ideas yet, or only people who still have things to buy.

## Share a view-only copy

There's a read-only copy on GitHub Pages that you can send to anyone: https://daveohdoesdev.github.io/christmas/

It doesn't update by itself. After changing the list on the Mac mini, run:

```sh
cd ~/repos/personal/christmas
python3 publish.py
```

The new copy shows up a minute or two later. Anyone with the link can see every name, gift idea, and price. The Gift ideas and Stocking ideas tabs are left off. Each publish replaces the last copy, so old versions of the list don't build up on GitHub.

## Where the data lives

Everything is saved in `data.json` next to `server.py`. It is **not** committed to the code on GitHub. The only copy of the list on GitHub is the view-only page, and only after you run `publish.py`. Back it up by copying the file. If it's missing, the server creates a fresh one with all 15 names.

## Rebuild from scratch

Only needs the Python 3 that ships with macOS. No packages to install.
