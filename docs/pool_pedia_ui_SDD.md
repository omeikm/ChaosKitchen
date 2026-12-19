# SDD Addendum — Card Grid & Locked Pedia Entries

## 1. Objective

Improve the visual presentation of Player Pool and Pedia.

Replace plain list-style layouts with a card grid layout that feels like an in-game ingredient collection and encyclopedia.

Pedia must also display undiscovered ingredient slots as locked cards containing a prominent `?` symbol.

Preserve all existing backend logic and API behavior.

## 2. Card Grid Layout

Both Pool and Pedia should use a responsive Card Grid.

### Layout Requirements

- Use CSS Grid or the existing project's equivalent.
- Desktop: display multiple columns (approximately 4–5 when space permits).
- Tablet: reduce to approximately 3 columns.
- Mobile or narrow layouts: reduce to 2 columns or fewer when necessary.
- Maintain consistent card dimensions and spacing.
- Avoid excessively tall cards caused by inconsistent descriptions.
- Use the existing Dark Fantasy / Witch's Culinary Lab visual identity.

Cards should have:

- Dark background.
- Subtle purple or muted gold borders.
- Consistent padding and rounded corners.
- Clear hierarchy between ingredient name and description.
- Appropriate hover and focus states.

## 3. Player Pool Grid

Display all currently owned ingredients as cards.

Each card should contain:

- Ingredient name.
- Short description.
- Rarity indicator when applicable.
- Remove action.

### Capacity Display

Keep the current Pool capacity visible above the grid.

Example:

`食材收藏  8 / 20`

The capacity indicator should remain visually secondary to the ingredient cards.

### Empty State

If Pool is empty, display a themed empty state rather than an empty grid.

## 4. Pedia Grid

Pedia should display both discovered and undiscovered ingredient slots.

### Discovered Cards

Display:

- Ingredient name.
- Description.
- Rarity styling when applicable.

Use the same shared ingredient card visual language as Player Pool.

### Undiscovered Cards

Undiscovered entries must appear as locked cards.

Visual requirements:

- Very dark, muted background.
- Desaturated or low-contrast border.
- Large centered `?` symbol.
- Optional subtle lock icon.
- No ingredient name.
- No ingredient description.
- No ingredient tags.
- No rarity indicator.
- No hidden ingredient details exposed through tooltips or DOM content.

The locked card should visually communicate that the ingredient has not yet been discovered.

Suggested visual concept:

```text
┌──────────────────┐
│                  │
│        ?         │
│                  │
│     未解鎖       │
│                  │
└──────────────────┘
```

Do not display the real ingredient ID or any identifying information on locked cards.

### Important: Locked Slot Count

Inspect the existing Pedia API and data model to determine whether the total number of ingredients in the Global Ingredient Database is available.

If available:

- Render one card for each ingredient in the Global Ingredient Database.
- Discovered ingredients show their actual details.
- Undiscovered ingredients show only locked `?` cards.

If the API only returns discovered ingredients:

- Do not guess the total catalog size.
- Do not fabricate locked slots.
- Explain the missing information before implementing an additional backend endpoint.

The frontend must not download all undiscovered ingredient details merely to render locked cards.

## 5. Rare Styling

Keep the previously specified Rare styling.

### Common

- Normal dark card.
- Muted border.
- No special glow.

### Rare

- Gold or amber border.
- Subtle glow.
- Visible 「稀有」 label.
- Optional star or gem ornament.

Rarity must come exclusively from `is_rare`.

Undiscovered cards must never reveal rarity.

## 6. Interaction

- Pool cards retain their remove action.
- Pedia cards are primarily for browsing.
- Switching between Pool and Pedia must preserve the current game session.
- Card hover effects must not interfere with buttons or keyboard navigation.
- Add accessible labels for icon-only actions.

## 7. Implementation Constraints

1. Reuse the existing frontend structure and API client.
2. Do not redesign unrelated game screens.
3. Do not change gameplay mechanics.
4. Do not introduce unnecessary dependencies.
5. Do not expose undiscovered ingredient information.
6. Do not infer the total catalog size if the backend does not provide it.
7. Maintain Traditional Chinese player-facing text.
8. Ensure the grid is responsive.

## 8. Definition of Done

- [ ] Pool uses a responsive Card Grid.
- [ ] Pedia uses a responsive Card Grid.
- [ ] Discovered ingredients display their details.
- [ ] Undiscovered slots display only `?` and locked styling.
- [ ] Locked entries reveal no identifying information.
- [ ] Rare discovered ingredients have distinct styling.
- [ ] Common ingredients use normal styling.
- [ ] Pool removal still works.
- [ ] Existing navigation and game state remain functional.
- [ ] Layout works at desktop and narrow screen widths.