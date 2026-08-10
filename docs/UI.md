# UI Specification

**UI languages:** English (`en`) and Russian (`ru`). Specs and API docs remain English.

Framework: Quasar layout + Tailwind utility spacing. Composition API + Pinia + **vue-i18n**.

## Internationalization (i18n)

- Supported locales: **`en`**, **`ru`**
- Language switcher in the header/toolbar (EN | RU)
- Persist chosen locale in **`localStorage`**
- Default locale: browser language if it starts with `ru`, otherwise **`en`**; fall back to `en` for unknown locales
- Quasar component locale (dialogs, dates, etc.) follows the selected language (`en-US` / `ru`)
- All user-facing UI strings (nav, titles, buttons, empty states, dialogs, confirms, labels, placeholders, toasts, static validation text) **must** use i18n keys — no hardcoded copy in components

## Global layout

- Top navigation: **Artists** | **Albums** | **Songs** (labels via i18n)
- App title: **Music Catalog** (i18n)
- Language switcher next to nav (or near the title on small screens)
- Responsive: works on desktop and mobile (drawer or horizontal tabs on small screens)
- Loading: Quasar spinners on list fetches and mutations
- Errors: notify/toast on API failures; inline field errors on forms

## Screen: Artists

**Route:** `/artists`

- Search input bound to `q` (debounced ~300ms)
- Table/list: name, actions (Edit, Delete)
- Primary button: **Add artist**
- Empty state: “No artists yet. Add your first artist.”
- Dialog: name field; Create / Save

**Delete:** confirm dialog; warn that albums of this artist will be removed.

## Screen: Albums

**Route:** `/albums`

- Search: album title (`q`)
- Filters: artist select (all artists), year (number or clearable input)
- List: title, artist name, year, track count; row click → album detail
- **Add album** dialog: title, artist select, year

**Empty state:** “No albums match your filters.” / “No albums yet.”

## Screen: Album detail

**Route:** `/albums/:id`

- Header: title, artist, year; Edit / Delete album
- Tracks table ordered by track number: `#`, song title, actions (Edit number, Remove)
- **Add track**: select existing song (or create song inline/link) + track number
- Empty tracks: “This album has no tracks yet.”

## Screen: Songs

**Route:** `/songs`

- Search by title (`q`)
- List: title, album count; Edit / Delete
- **Add song** dialog: title
- Empty state: “No songs yet.”

**Delete:** confirm; removes song from all albums.

## Interactions

| Action | Feedback |
|--------|----------|
| Successful create/update | Toast success; close dialog; refresh list |
| Validation error | Inline or toast with server message |
| Delete | Confirm → toast → refresh |

## Non-UI

- No login screen
- No dark-mode requirement (use Quasar default light theme)
